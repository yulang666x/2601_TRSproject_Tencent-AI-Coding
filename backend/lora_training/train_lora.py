# -*- coding: utf-8 -*-
"""
甄嬛传角色对话系统 - LoRA 微调训练脚本

本脚本使用 transformers + peft 库对 Qwen2.5-7B 基座模型进行 LoRA 微调，
使模型能够更好地扮演《甄嬛传》中的角色进行对话。

功能说明：
- 加载 Qwen2.5-7B 基座模型（支持 Ollama 模型或本地权重路径）
- 应用 LoRA（Low-Rank Adaptation）参数高效微调
- 将 instruction-output 对话数据格式化为模型可训练的形式
- 训练过程记录日志与损失曲线
- 保存 LoRA 权重到 lora_training/output/ 目录

LoRA 参数配置（对应任务要求）：
- rank (r): 8
- lora_alpha: 16
- lora_dropout: 0.05
- target_modules: ["q_proj", "v_proj", "k_proj", "o_proj"]

训练参数配置（对应任务要求）：
- num_train_epochs: 3
- per_device_train_batch_size: 4
- gradient_accumulation_steps: 4
- learning_rate: 2e-4
- save_steps: 100

使用方法：
    python train_lora.py --model_path /path/to/Qwen2.5-7B --data_path data/train.jsonl --output_dir output
"""

import argparse
import json
import logging
import os
import sys

import torch
from datasets import Dataset
from peft import LoraConfig, get_peft_model, TaskType
from transformers import (
    AutoModelForCausalLM,
    AutoTokenizer,
    TrainingArguments,
    Trainer,
    DataCollatorForSeq2Seq,
)

# ============================================================
# 日志配置
# ============================================================
logger = logging.getLogger("lora-train")
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    handlers=[
        logging.StreamHandler(sys.stdout),
        # 训练日志同时写入文件，便于事后回溯
        logging.FileHandler(
            os.path.join(os.path.dirname(os.path.abspath(__file__)), "training.log"),
            encoding="utf-8",
        ),
    ],
)

# ============================================================
# 默认配置（可通过命令行参数覆盖）
# ============================================================
DEFAULT_MODEL_PATH = "Qwen/Qwen2.5-7B-Instruct"
DEFAULT_DATA_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "train.jsonl")
DEFAULT_OUTPUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "output")

# LoRA 超参数（对应任务要求）
LORA_RANK = 8
LORA_ALPHA = 16
LORA_DROPOUT = 0.05
LORA_TARGET_MODULES = ["q_proj", "v_proj", "k_proj", "o_proj"]

# 训练超参数（对应任务要求）
TRAIN_EPOCHS = 3
TRAIN_BATCH_SIZE = 4
GRADIENT_ACCUMULATION_STEPS = 4
LEARNING_RATE = 2e-4
SAVE_STEPS = 100
LOGGING_STEPS = 10
MAX_SEQ_LENGTH = 512


def parse_args():
    """解析命令行参数。

    Returns:
        argparse.Namespace: 包含所有配置参数的命名空间
    """
    parser = argparse.ArgumentParser(
        description="甄嬛传角色对话 LoRA 微调训练脚本"
    )
    parser.add_argument(
        "--model_path",
        type=str,
        default=DEFAULT_MODEL_PATH,
        help="基座模型路径或 HuggingFace 模型 ID（默认 Qwen/Qwen2.5-7B-Instruct）",
    )
    parser.add_argument(
        "--data_path",
        type=str,
        default=DEFAULT_DATA_PATH,
        help="训练数据 JSONL 文件路径（默认 data/train.jsonl）",
    )
    parser.add_argument(
        "--output_dir",
        type=str,
        default=DEFAULT_OUTPUT_DIR,
        help="LoRA 权重输出目录（默认 output/）",
    )
    parser.add_argument(
        "--max_seq_length",
        type=int,
        default=MAX_SEQ_LENGTH,
        help=f"最大序列长度（默认 {MAX_SEQ_LENGTH}）",
    )
    parser.add_argument(
        "--use_4bit",
        action="store_true",
        help="是否使用 4bit 量化加载（QLoRA），降低显存占用",
    )
    return parser.parse_args()


def load_training_data(data_path: str) -> list:
    """加载 JSONL 格式的训练数据。

    数据格式要求：每行一个 JSON 对象，包含 instruction、input、output 字段。
    input 字段可为空字符串。

    Args:
        data_path: JSONL 文件路径

    Returns:
        训练样本列表，每项为字典
    """
    if not os.path.exists(data_path):
        raise FileNotFoundError(f"训练数据文件不存在: {data_path}")

    samples = []
    with open(data_path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            sample = json.loads(line)
            # 校验必要字段
            if "instruction" not in sample or "output" not in sample:
                logger.warning("跳过格式不完整的样本: %s", sample)
                continue
            # input 字段缺失时默认为空
            sample.setdefault("input", "")
            samples.append(sample)

    logger.info("已加载 %d 条训练样本（来源: %s）", len(samples), data_path)
    return samples


def build_prompt(sample: dict) -> str:
    """将单条训练样本格式化为模型输入提示词。

    采用 Qwen2.5 指令模型的对话模板，将 instruction 与 output
    组装为带特殊标记的序列，便于模型学习指令遵循与角色风格。

    Args:
        sample: 训练样本字典，包含 instruction、input、output

    Returns:
        格式化后的完整提示词字符串
    """
    instruction = sample["instruction"]
    input_text = sample.get("input", "")
    output = sample["output"]

    # 若 input 非空，则拼接到 instruction 之后
    if input_text:
        instruction = f"{instruction}\n{input_text}"

    # Qwen2.5 指令模型对话模板
    prompt = (
        "<|im_start|>system\n"
        "你是《甄嬛传》中的角色，请严格遵循角色设定进行对话，"
        "使用文言与宫廷用语，符合清代历史背景。<|im_end|>\n"
        f"<|im_start|>user\n{instruction}<|im_end|>\n"
        f"<|im_start|>assistant\n{output}<|im_end|>"
    )
    return prompt


def preprocess_dataset(
    samples: list,
    tokenizer,
    max_seq_length: int,
) -> Dataset:
    """对训练数据进行分词与标签构建。

    将 instruction 部分标记为不参与损失计算（label=-100），
    仅对 output 部分计算损失，使模型专注于学习角色回复风格。

    Args:
        samples: 原始训练样本列表
        tokenizer: 分词器实例
        max_seq_length: 最大序列长度

    Returns:
        处理后的 datasets.Dataset 对象
    """
    # 构建仅含 instruction（user 部分）与完整文本的列表
    prompts = []
    completions = []
    for sample in samples:
        instruction = sample["instruction"]
        input_text = sample.get("input", "")
        if input_text:
            instruction = f"{instruction}\n{input_text}"
        # user 部分（不计算损失）
        user_part = (
            "<|im_start|>system\n"
            "你是《甄嬛传》中的角色，请严格遵循角色设定进行对话，"
            "使用文言与宫廷用语，符合清代历史背景。<|im_end|>\n"
            f"<|im_start|>user\n{instruction}<|im_end|>\n"
            "<|im_start|>assistant\n"
        )
        # assistant 回复部分（计算损失）
        assistant_part = f"{sample['output']}<|im_end|>"
        prompts.append(user_part)
        completions.append(assistant_part)

    # 分别对 user 与 assistant 部分进行分词，便于构建标签掩码
    user_token_ids = tokenizer(
        prompts,
        truncation=True,
        max_length=max_seq_length,
        padding=False,
        add_special_tokens=False,
    )
    full_token_ids = tokenizer(
        [p + c for p, c in zip(prompts, completions)],
        truncation=True,
        max_length=max_seq_length,
        padding=False,
        add_special_tokens=False,
    )

    # 构建 labels：user 部分置为 -100（不参与损失），assistant 部分保留 token id
    labels = []
    for i in range(len(prompts)):
        user_len = len(user_token_ids["input_ids"][i])
        full_ids = full_token_ids["input_ids"][i]
        label = [-100] * user_len + full_ids[user_len:]
        # 对齐到 full_ids 长度（截断后 label 可能更长，此处截断）
        label = label[: len(full_ids)]
        labels.append(label)

    dataset_dict = {
        "input_ids": full_token_ids["input_ids"],
        "attention_mask": full_token_ids["attention_mask"],
        "labels": labels,
    }
    dataset = Dataset.from_dict(dataset_dict)
    logger.info("数据预处理完成，共 %d 条样本", len(dataset))
    return dataset


def load_model_and_tokenizer(model_path: str, use_4bit: bool = False):
    """加载基座模型与分词器。

    Args:
        model_path: 模型路径或 HuggingFace 模型 ID
        use_4bit: 是否使用 4bit 量化加载（QLoRA）

    Returns:
        (model, tokenizer) 元组
    """
    logger.info("开始加载基座模型: %s", model_path)

    # 分词器加载
    tokenizer = AutoTokenizer.from_pretrained(
        model_path,
        trust_remote_code=True,
        padding_side="right",
    )
    # 若无 pad_token，则使用 eos_token 充当
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token

    # 模型加载配置
    model_kwargs = {
        "trust_remote_code": True,
        "device_map": "auto",
    }
    if use_4bit:
        # 4bit 量化配置，降低显存占用（需 bitsandbytes 库）
        from transformers import BitsAndBytesConfig

        bnb_config = BitsAndBytesConfig(
            load_in_4bit=True,
            bnb_4bit_quant_type="nf4",
            bnb_4bit_compute_dtype=torch.bfloat16,
            bnb_4bit_use_double_quant=True,
        )
        model_kwargs["quantization_config"] = bnb_config
    else:
        # 半精度加载，平衡显存与精度
        model_kwargs["torch_dtype"] = torch.bfloat16

    model = AutoModelForCausalLM.from_pretrained(model_path, **model_kwargs)
    model.config.use_cache = False  # 训练时关闭 KV cache，避免与梯度检查点冲突

    logger.info("基座模型加载完成")
    return model, tokenizer


def apply_lora(model) -> None:
    """为基座模型应用 LoRA 适配器。

    使用任务要求的 LoRA 超参数配置，将低秩适配器注入到
    q_proj、v_proj、k_proj、o_proj 四个注意力投影层。

    Args:
        model: 基座模型实例（会被原地修改）

    Returns:
        None（直接修改传入的 model）
    """
    lora_config = LoraConfig(
        task_type=TaskType.CAUSAL_LM,
        r=LORA_RANK,
        lora_alpha=LORA_ALPHA,
        lora_dropout=LORA_DROPOUT,
        target_modules=LORA_TARGET_MODULES,
        bias="none",
    )
    model = get_peft_model(model, lora_config)
    # 打印可训练参数统计，便于确认 LoRA 注入成功
    model.print_trainable_parameters()
    logger.info(
        "已应用 LoRA 配置: r=%d, alpha=%d, dropout=%.2f, target_modules=%s",
        LORA_RANK, LORA_ALPHA, LORA_DROPOUT, LORA_TARGET_MODULES,
    )
    return model


class LossLoggingTrainer(Trainer):
    """继承 transformers.Trainer，额外将每步损失记录到文件。

    便于训练完成后绘制损失曲线、分析收敛情况。
    """

    def __init__(self, *args, loss_log_path: str = None, **kwargs):
        super().__init__(*args, **kwargs)
        self.loss_log_path = loss_log_path
        # 若日志文件已存在则先清空
        if loss_log_path:
            os.makedirs(os.path.dirname(loss_log_path), exist_ok=True)
            with open(loss_log_path, "w", encoding="utf-8") as f:
                f.write("step,loss,learning_rate\n")

    def log(self, logs: dict):
        super().log(logs)
        # 记录损失到文件
        if self.loss_log_path and "loss" in logs:
            step = self.state.global_step
            loss = logs["loss"]
            lr = logs.get("learning_rate", "")
            with open(self.loss_log_path, "a", encoding="utf-8") as f:
                f.write(f"{step},{loss},{lr}\n")


def train(args):
    """执行完整的 LoRA 微调训练流程。

    流程步骤：
    1. 加载训练数据
    2. 加载基座模型与分词器
    3. 应用 LoRA 适配器
    4. 预处理数据集
    5. 配置训练参数并启动训练
    6. 保存 LoRA 权重

    Args:
        args: 命令行参数命名空间
    """
    # 1. 加载训练数据
    samples = load_training_data(args.data_path)

    # 2. 加载基座模型与分词器
    model, tokenizer = load_model_and_tokenizer(args.model_path, use_4bit=args.use_4bit)

    # 3. 应用 LoRA 适配器
    model = apply_lora(model)

    # 4. 预处理数据集
    dataset = preprocess_dataset(samples, tokenizer, args.max_seq_length)

    # 5. 配置训练参数
    training_args = TrainingArguments(
        output_dir=args.output_dir,
        num_train_epochs=TRAIN_EPOCHS,
        per_device_train_batch_size=TRAIN_BATCH_SIZE,
        gradient_accumulation_steps=GRADIENT_ACCUMULATION_STEPS,
        learning_rate=LEARNING_RATE,
        save_steps=SAVE_STEPS,
        logging_steps=LOGGING_STEPS,
        save_total_limit=3,
        bf16=True,  # 使用 bfloat16 混合精度训练
        gradient_checkpointing=True,  # 梯度检查点，降低显存占用
        report_to="none",  # 不上传到 wandb 等平台
        remove_unused_columns=False,  # 保留 input_ids/attention_mask/labels
        dataloader_num_workers=0,
    )

    # 数据收集器：动态 padding
    data_collator = DataCollatorForSeq2Seq(
        tokenizer=tokenizer,
        padding=True,
        label_pad_token_id=-100,
    )

    # 损失日志文件路径
    loss_log_path = os.path.join(args.output_dir, "loss_log.csv")

    # 6. 初始化 Trainer 并启动训练
    trainer = LossLoggingTrainer(
        model=model,
        args=training_args,
        train_dataset=dataset,
        data_collator=data_collator,
        loss_log_path=loss_log_path,
    )

    logger.info("=" * 60)
    logger.info("开始 LoRA 微调训练")
    logger.info("  基座模型: %s", args.model_path)
    logger.info("  训练数据: %s", args.data_path)
    logger.info("  输出目录: %s", args.output_dir)
    logger.info("  LoRA r=%d, alpha=%d, dropout=%.2f", LORA_RANK, LORA_ALPHA, LORA_DROPOUT)
    logger.info("  epochs=%d, batch=%d, grad_accum=%d, lr=%s",
                TRAIN_EPOCHS, TRAIN_BATCH_SIZE, GRADIENT_ACCUMULATION_STEPS, LEARNING_RATE)
    logger.info("=" * 60)

    train_result = trainer.train()

    # 7. 保存 LoRA 权重与训练指标
    logger.info("训练完成，正在保存 LoRA 权重...")
    trainer.save_model(args.output_dir)
    tokenizer.save_pretrained(args.output_dir)

    # 保存训练指标
    metrics = train_result.metrics
    metrics_path = os.path.join(args.output_dir, "train_metrics.json")
    with open(metrics_path, "w", encoding="utf-8") as f:
        json.dump(metrics, f, ensure_ascii=False, indent=2)

    logger.info("LoRA 权重已保存到: %s", args.output_dir)
    logger.info("训练指标已保存到: %s", metrics_path)
    logger.info("损失日志已保存到: %s", loss_log_path)
    logger.info("训练摘要: %s", json.dumps(metrics, ensure_ascii=False))


def main():
    """主函数：解析参数并启动训练。"""
    args = parse_args()
    # 确保输出目录存在
    os.makedirs(args.output_dir, exist_ok=True)
    train(args)


if __name__ == "__main__":
    main()
