# 甄嬛传角色对话系统 - LoRA 微调训练模块

本模块用于对 Qwen2.5-7B 基座模型进行 LoRA（Low-Rank Adaptation）微调，
使模型能够更好地扮演《甄嬛传》中的角色（甄嬛、华妃、皇后、沈眉庄、安陵容）
进行符合角色设定与清代宫廷背景的对话。

## 目录结构

```
lora_training/
├── prepare_dataset.py    # 训练数据集准备脚本
├── train_lora.py         # LoRA 微调训练脚本
├── evaluate.py           # 效果评估脚本
├── requirements.txt      # LoRA 训练依赖
├── README.md             # 本说明文档
├── data/                 # 训练数据目录（脚本自动生成）
│   ├── train.jsonl       # 训练集
│   ├── test.jsonl        # 测试集
│   └── dataset_stats.json # 数据集统计信息
├── output/               # LoRA 权重输出目录（训练后生成）
└── reports/              # 评估报告目录（评估后生成）
```

## 一、环境准备

### 1.1 硬件要求

- **GPU 显存**：建议 16GB 以上（使用 QLoRA 4bit 量化可降至 8GB）
- **系统**：Linux / Windows（需 CUDA 支持）
- **Python**：3.9 及以上

### 1.2 安装依赖

在 `backend/` 目录下执行：

```bash
# 进入 lora_training 目录
cd lora_training

# 安装训练依赖
pip install -r requirements.txt
```

### 1.3 准备基座模型

支持两种方式获取 Qwen2.5-7B 基座模型：

**方式一：HuggingFace 自动下载（推荐）**

直接使用模型 ID `Qwen/Qwen2.5-7B-Instruct`，训练脚本会自动下载。

**方式二：本地路径或 Ollama**

若已通过 Ollama 拉取模型：
```bash
ollama pull qwen2.5:7b
```
或下载模型权重到本地目录，训练时通过 `--model_path` 指定路径。

## 二、数据集准备

### 2.1 生成训练数据

```bash
cd backend/lora_training
python prepare_dataset.py
```

执行后将生成以下文件：
- `data/train.jsonl`：训练集（约 224 条）
- `data/test.jsonl`：测试集（约 25 条）
- `data/dataset_stats.json`：数据集统计信息

### 2.2 数据格式说明

每条数据为 JSONL 格式，单行一个 JSON 对象：

```json
{"instruction": "今日天气如何？", "input": "", "output": "今日天朗气清，惠风和畅，本宫正欲往御花园中走走...", "character": "zhenhuan", "character_name": "甄嬛", "scene": "日常"}
```

| 字段 | 说明 |
|------|------|
| `instruction` | 用户输入（对话指令） |
| `input` | 附加输入（本数据集为空） |
| `output` | 角色回复（训练目标） |
| `character` | 角色英文 ID（元数据，不参与训练） |
| `character_name` | 角色中文名（元数据） |
| `scene` | 场景类型（元数据） |

### 2.3 数据特点

- 五个角色各 50 条，共计 250 条训练数据
- 覆盖四种场景：日常、宫廷争斗、情感交流、权谋商讨
- 严格遵循角色自称（本宫/嫔妾）与语言风格
- 符合清代宫廷历史背景，无现代词汇

## 三、模型训练

### 3.1 启动训练

```bash
cd backend/lora_training

# 方式一：使用默认配置（Qwen2.5-7B-Instruct）
python train_lora.py

# 方式二：指定模型路径与数据路径
python train_lora.py \
    --model_path /path/to/Qwen2.5-7B-Instruct \
    --data_path data/train.jsonl \
    --output_dir output

# 方式三：使用 4bit 量化（QLoRA，降低显存占用）
python train_lora.py --use_4bit
```

### 3.2 命令行参数

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `--model_path` | `Qwen/Qwen2.5-7B-Instruct` | 基座模型路径或 ID |
| `--data_path` | `data/train.jsonl` | 训练数据 JSONL 路径 |
| `--output_dir` | `output` | LoRA 权重输出目录 |
| `--max_seq_length` | `512` | 最大序列长度 |
| `--use_4bit` | `False` | 是否使用 4bit 量化加载 |

### 3.3 LoRA 与训练参数

**LoRA 配置：**

| 参数 | 值 | 说明 |
|------|-----|------|
| `rank (r)` | 8 | LoRA 秩 |
| `lora_alpha` | 16 | LoRA 缩放系数 |
| `lora_dropout` | 0.05 | LoRA dropout |
| `target_modules` | `["q_proj", "v_proj", "k_proj", "o_proj"]` | 注入目标层 |

**训练配置：**

| 参数 | 值 | 说明 |
|------|-----|------|
| `num_train_epochs` | 3 | 训练轮数 |
| `per_device_train_batch_size` | 4 | 单卡 batch size |
| `gradient_accumulation_steps` | 4 | 梯度累积步数 |
| `learning_rate` | 2e-4 | 学习率 |
| `save_steps` | 100 | 每 100 步保存检查点 |

### 3.4 训练输出

训练完成后，`output/` 目录包含：
- `adapter_config.json`：LoRA 适配器配置
- `adapter_model.bin` / `adapter_model.safetensors`：LoRA 权重
- `loss_log.csv`：损失日志（step, loss, learning_rate）
- `train_metrics.json`：训练指标
- `training.log`：完整训练日志（位于 lora_training 根目录）

## 四、效果评估

### 4.1 运行评估

```bash
cd backend/lora_training

# 评估模型（使用测试集）
python evaluate.py --model_path output

# 指定测试数据与报告目录
python evaluate.py \
    --model_path output \
    --test_data data/test.jsonl \
    --report_dir reports
```

### 4.2 评估维度

依据 PRD 2.3.4 节要求，评估包含四个维度（各 1-5 分）：

| 维度 | 评估方法 |
|------|---------|
| 角色一致性 | 规则匹配检测角色自称与语言风格关键词 |
| 历史准确性 | 关键词匹配检测现代词汇（时代错误）与文言词汇 |
| 自然度 | 回复长度、词汇多样性（type-token ratio）、句子完整度 |
| 情感表达恰当性 | 情感词典匹配，结合角色主导情感倾向 |

### 4.3 评估报告

执行评估后，`reports/` 目录包含：
- `eval_report_<时间戳>.md`：Markdown 评估报告
- `eval_results_<时间戳>.json`：评估结果 JSON（含每条样本详情）

### 4.4 微调前后对比

```bash
# 先评估基线模型，生成基线结果
python evaluate.py --model_path "Qwen/Qwen2.5-7B-Instruct" --report_dir reports/baseline

# 再评估微调模型，并指定基线结果进行对比
python evaluate.py \
    --model_path output \
    --compare_baseline reports/baseline/eval_results_<时间戳>.json
```

对比报告包含各维度提升幅度与各角色改善情况，便于判断 LoRA 微调效果。

## 五、模型导出与部署

### 5.1 合并 LoRA 权重（导出完整模型）

若需将 LoRA 权重合并回基座模型，导出为完整模型：

```python
from peft import PeftModel
from transformers import AutoModelForCausalLM, AutoTokenizer

# 加载基座模型
base_model = AutoModelForCausalLM.from_pretrained(
    "Qwen/Qwen2.5-7B-Instruct",
    torch_dtype="auto",
    trust_remote_code=True,
)
# 加载 LoRA 权重
model = PeftModel.from_pretrained(base_model, "output")
# 合并权重
merged_model = model.merge_and_unload()
# 保存完整模型
merged_model.save_pretrained("merged_model")

tokenizer = AutoTokenizer.from_pretrained("Qwen/Qwen2.5-7B-Instruct", trust_remote_code=True)
tokenizer.save_pretrained("merged_model")
```

### 5.2 转换为 Ollama 模型

合并后的完整模型可转换为 GGUF 格式，供 Ollama 加载：

```bash
# 1. 下载 llama.cpp 并转换
git clone https://github.com/ggerganov/llama.cpp
cd llama.cpp
python convert.py ../merged_model --outtype f16 --outfile ../qwen-zhenhuan.gguf

# 2. 量化（可选，减小体积）
./quantize ../qwen-zhenhuan.gguf ../qwen-zhenhuan-q4.gguf q4_k_m

# 3. 创建 Ollama Modelfile
echo 'FROM ./qwen-zhenhuan-q4.gguf' > Modelfile

# 4. 加载到 Ollama
ollama create qwen-zhenhuan:latest -f Modelfile
```

### 5.3 部署到后端服务

将导出的模型名称更新到 `backend/config.py`：

```python
# config.py
DEFAULT_MODEL = "qwen-zhenhuan:latest"
```

然后启动后端服务即可使用微调后的模型进行角色对话。

## 六、常见问题

### Q1：显存不足怎么办？

使用 4bit 量化加载，添加 `--use_4bit` 参数：
```bash
python train_lora.py --use_4bit
```

### Q2：训练速度太慢？

- 确认已启用 GPU（`nvidia-smi` 查看）
- 降低 `--max_seq_length`（如设为 256）
- 增大 `gradient_accumulation_steps` 以减少通信开销

### Q3：评估情感表达得分偏低？

情感表达维度依赖情感词典匹配。若角色回复中缺少显式情感词汇，
得分会偏低。可在 `evaluate.py` 的 `POSITIVE_EMOTIONS` 与
`NEGATIVE_EMOTIONS` 词典中扩充情感词。
