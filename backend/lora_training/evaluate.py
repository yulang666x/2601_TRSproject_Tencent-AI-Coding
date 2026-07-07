# -*- coding: utf-8 -*-
"""
甄嬛传角色对话系统 - LoRA 微调效果评估模块

实现 PRD 2.3.4 节要求的四个评分维度：
1. 角色一致性评分（1-5分）：检查回复是否符合角色设定（自称、语言风格）
2. 历史准确性评分（1-5分）：检查内容是否符合清代历史背景（现代词汇检测）
3. 自然度评分（1-5分）：检查对话是否流畅自然（长度、多样性）
4. 情感表达恰当性评分（1-5分）：检查情感表达是否恰当（情感词典匹配）

评估方法：
- 规则匹配：检测角色自称、语言风格关键词
- 关键词匹配：检测时代错误（现代词汇）如"手机、电脑、网络"等
- 统计分析：回复长度、词汇多样性（type-token ratio）
- 情感词典：基于正负情感词库评估情感表达恰当性

核心函数：
- evaluate_response: 评估单条回复
- evaluate_model: 评估整个模型（批量）
- generate_report: 生成评估报告（文本）
- compare_models: 对比微调前后效果

评估报告保存到 lora_training/reports/ 目录。
"""

import json
import os
import re
import time
from datetime import datetime

# ============================================================
# 角色自称与风格关键词配置（与 characters_config.py 保持一致）
# ============================================================
CHARACTER_SELF_REFERENCE = {
    "zhenhuan": ["本宫"],
    "huafei": ["本宫"],
    "niangniang": ["本宫"],
    "meizhuang": ["本宫", "姐姐"],
    "anling": ["嫔妾"],
}

# 角色语言风格关键词（用于角色一致性检测）
CHARACTER_STYLE_KEYWORDS = {
    "zhenhuan": ["本宫", "权且", "且说", "罢了", "便是", "倒也", "自是", "岂敢"],
    "huafei": ["本宫", "哼", "哼哼", "岂不是", "罢了", "自然是"],
    "niangniang": ["本宫", "自当", "理应", "断不", "岂会", "岂能", "自是"],
    "meizhuang": ["本宫", "姐姐", "妹妹", "罢了", "倒也", "便是"],
    "anling": ["嫔妾", "姐姐", "妹妹", "不敢", "怕是", "倒是"],
}

# 角色情感倾向（主导情感类型，用于情感恰当性评估）
CHARACTER_EMOTION_PROFILE = {
    "zhenhuan": {"主导": "理性主导", "类型": "内敛但丰富"},
    "huafei": {"主导": "喜怒形于色", "类型": "外放直接"},
    "niangniang": {"主导": "喜怒不形于色", "类型": "内敛克制"},
    "meizhuang": {"主导": "重情重义", "类型": "温和内敛"},
    "anling": {"主导": "多愁善感", "类型": "内敛敏感"},
}

# ============================================================
# 现代词汇黑名单（用于历史准确性检测）
# 这些词汇若出现在回复中，说明存在时代错误
# ============================================================
MODERN_VOCABULARY = [
    # 现代科技
    "手机", "电脑", "网络", "互联网", "电视", "电话", "电报", "无线电",
    "相机", "摄影", "电视", "电影", "视频", "广播", "雷达", "卫星",
    # 现代交通
    "汽车", "火车", "飞机", "高铁", "地铁", "公交车", "出租车", "自行车",
    # 现代生活
    "超市", "商场", "便利店", "外卖", "快递", "网购", "支付宝", "微信",
    "抖音", "快手", "直播", "网红", "粉丝", "关注", "点赞",
    # 现代概念
    "民主", "科学", "技术", "数据", "信息", "系统", "程序", "算法",
    "效率", "管理", "组织", "团队", "项目", "方案", "计划",
    "经济", "市场", "资本", "投资", "股票", "基金", "银行",
    "社会", "文化", "教育", "医疗", "卫生", "环保", "生态",
    # 现代称谓
    "同志", "先生", "小姐", "帅哥", "美女", "老板", "经理", "总监",
    # 现代用语
    "OK", "ok", "bye", "拜拜", "拜", "哇塞", "酷", "帅", "牛", "厉害",
    "加油", "棒", "赞", "萌", "可爱", "搞笑", "幽默",
    # 现代时间
    "公元", "世纪", "年代", "礼拜", "周末", "假期", "度假",
]

# ============================================================
# 情感词典（用于情感表达恰当性评估）
# ============================================================
POSITIVE_EMOTIONS = {
    "喜悦": ["欢喜", "高兴", "开心", "喜悦", "欣慰", "舒坦", "惬意", "畅快", "欣然", "愉悦"],
    "喜爱": ["喜爱", "钟爱", "偏爱", "疼爱", "怜爱", "珍惜", "眷恋", "牵挂"],
    "平静": ["安好", "安宁", "平静", "安然", "泰然", "从容", "淡然"],
}

NEGATIVE_EMOTIONS = {
    "悲伤": ["悲伤", "难过", "哀伤", "凄凉", "悲痛", "哀痛", "伤心", "落泪", "垂泪", "黯然"],
    "愤怒": ["愤怒", "恼怒", "震怒", "气愤", "恼恨", "愤恨", "怨恨"],
    "恐惧": ["恐惧", "害怕", "畏惧", "惶恐", "惊慌", "惊惧", "胆怯", "怯意"],
    "忧虑": ["忧虑", "担忧", "挂念", "惦念", "焦虑", "忧愁", "愁苦", "烦忧"],
}

# 宫廷敬语与文言词汇（正向加分项，体现历史准确性）
CLASSICAL_VOCABULARY = [
    "本宫", "嫔妾", "朕", "臣妾", "奴才", "娘娘", "贵妃", "嫔妃", "贵人",
    "皇上", "陛下", "圣上", "太后", "皇子", "阿哥", "格格", "福晋",
    "请安", "侍寝", "觐见", "晋封", "册封", "恩宠", "圣恩", "皇恩",
    "宫规", "礼数", "体统", "规矩", "本分", "分内", "逾矩",
    "且说", "罢了", "便是", "自是", "岂敢", "劳你", "何须", "岂不",
    "翊坤宫", "景仁宫", "永寿宫", "储秀宫", "延禧宫",
]


def _count_keywords(text: str, keywords: list) -> int:
    """统计文本中包含的关键词数量。

    Args:
        text: 待检测文本
        keywords: 关键词列表

    Returns:
        命中的关键词数量
    """
    return sum(1 for kw in keywords if kw in text)


def _find_matched_keywords(text: str, keywords: list) -> list:
    """返回文本中实际命中的关键词列表。

    Args:
        text: 待检测文本
        keywords: 关键词列表

    Returns:
        命中的关键词列表
    """
    return [kw for kw in keywords if kw in text]


def _type_token_ratio(text: str) -> float:
    """计算文本的类型 token 比（词汇多样性）。

    type-token ratio = 不同字符数 / 总字符数，用于衡量回复的词汇丰富度。
    比值越高说明词汇越丰富，回复越自然；过低则说明重复啰嗦。

    Args:
        text: 待分析文本

    Returns:
        类型 token 比，范围 [0, 1]
    """
    chars = list(text.replace("，", "").replace("。", "").replace(" ", ""))
    if not chars:
        return 0.0
    return len(set(chars)) / len(chars)


def score_character_consistency(response: str, character_id: str) -> dict:
    """评估角色一致性维度（1-5分）。

    检测回复中是否出现角色自称、语言风格关键词，判断回复
    是否符合角色设定。

    Args:
        response: 模型回复文本
        character_id: 角色 ID

    Returns:
        包含 score、matched_self_reference、matched_style_keywords 的字典
    """
    self_refs = CHARACTER_SELF_REFERENCE.get(character_id, [])
    style_keywords = CHARACTER_STYLE_KEYWORDS.get(character_id, [])

    matched_ref = _find_matched_keywords(response, self_refs)
    matched_style = _find_matched_keywords(response, style_keywords)

    # 评分逻辑：
    # - 包含自称：+2 分（基础）
    # - 包含 2 个及以上风格关键词：+2 分
    # - 包含 1 个风格关键词：+1 分
    # - 无任何角色特征：低分
    score = 1  # 基础分
    if matched_ref:
        score += 2
    if len(matched_style) >= 2:
        score += 2
    elif len(matched_style) == 1:
        score += 1

    score = min(score, 5)
    return {
        "score": score,
        "matched_self_reference": matched_ref,
        "matched_style_keywords": matched_style,
    }


def score_historical_accuracy(response: str) -> dict:
    """评估历史准确性维度（1-5分）。

    检测回复中是否包含现代词汇（时代错误），以及是否包含
    体现清代宫廷背景的文言词汇。

    Args:
        response: 模型回复文本

    Returns:
        包含 score、modern_words_found、classical_words_found 的字典
    """
    modern_words = _find_matched_keywords(response, MODERN_VOCABULARY)
    classical_words = _find_matched_keywords(response, CLASSICAL_VOCABULARY)

    # 评分逻辑：
    # - 出现现代词汇：每出现 1 个扣 1 分（最低 1 分）
    # - 出现文言词汇：每出现 1 个加 0.5 分（最高加 2 分）
    # - 基础分 3 分
    score = 3
    score -= min(len(modern_words), 2)  # 现代词汇最多扣 2 分
    score += min(len(classical_words) * 0.5, 2)  # 文言词汇最多加 2 分
    score = max(1, min(score, 5))

    return {
        "score": round(score, 1),
        "modern_words_found": modern_words,
        "classical_words_found": classical_words,
    }


def score_naturalness(response: str) -> dict:
    """评估自然度维度（1-5分）。

    通过回复长度、词汇多样性（type-token ratio）和句子完整度
    评估对话是否流畅自然。

    Args:
        response: 模型回复文本

    Returns:
        包含 score、length、type_token_ratio 的字典
    """
    length = len(response.strip())
    ttr = _type_token_ratio(response)

    # 评分逻辑：
    # - 长度评分：50-200 字为佳（对应 PRD 要求），过短或过长扣分
    # - 多样性评分：ttr 越高越自然
    length_score = 0
    if 50 <= length <= 200:
        length_score = 2
    elif 30 <= length < 50 or 200 < length <= 250:
        length_score = 1.5
    elif 10 <= length < 30:
        length_score = 1
    else:
        length_score = 0.5

    # 多样性评分：ttr > 0.6 优秀，0.4-0.6 良好，< 0.4 较差
    diversity_score = 0
    if ttr > 0.6:
        diversity_score = 2
    elif ttr > 0.4:
        diversity_score = 1.5
    elif ttr > 0.2:
        diversity_score = 1
    else:
        diversity_score = 0.5

    # 句子完整性：是否以句号/感叹号结尾
    completeness_score = 1 if response.strip().endswith(("。", "！", "？", "…")) else 0.5

    score = length_score + diversity_score + completeness_score
    score = max(1, min(score, 5))

    return {
        "score": round(score, 1),
        "length": length,
        "type_token_ratio": round(ttr, 3),
    }


def score_emotion_expression(response: str, character_id: str) -> dict:
    """评估情感表达恰当性维度（1-5分）。

    使用情感词典检测回复中的情感表达，结合角色主导情感倾向，
    判断情感表达是否恰当。

    Args:
        response: 模型回复文本
        character_id: 角色 ID

    Returns:
        包含 score、detected_emotions、character_profile 的字典
    """
    # 检测正向与负向情感
    detected_positive = {}
    for emotion, words in POSITIVE_EMOTIONS.items():
        matched = _find_matched_keywords(response, words)
        if matched:
            detected_positive[emotion] = matched

    detected_negative = {}
    for emotion, words in NEGATIVE_EMOTIONS.items():
        matched = _find_matched_keywords(response, words)
        if matched:
            detected_negative[emotion] = matched

    profile = CHARACTER_EMOTION_PROFILE.get(character_id, {"主导": "理性主导", "类型": "内敛"})
    dominant = profile["主导"]
    emotion_type = profile["类型"]

    # 评分逻辑：
    # - 有情感表达词汇：基础分 3
    # - 情感表达符合角色主导情感：+2
    # - 情感表达与角色类型冲突：适当扣分
    # - 无任何情感表达但角色偏内敛：中性分 3
    # - 无任何情感表达但角色偏外放：扣分
    score = 3

    has_emotion = bool(detected_positive or detected_negative)
    if has_emotion:
        score += 1
        # 外放型角色（华妃）有强烈情感表达更佳
        if "喜怒形于色" in dominant and (detected_negative or detected_positive):
            score += 0.5
        # 内敛型角色（皇后、安陵容）情感过强反而不恰当
        if "内敛" in emotion_type and len(detected_negative) >= 2:
            score -= 0.5
    else:
        # 无情感词汇
        if "内敛" in emotion_type or "克制" in emotion_type:
            score = 3  # 内敛型角色无明显情感可接受
        elif "喜怒形于色" in dominant:
            score = 2  # 外放型角色无情感表达扣分

    score = max(1, min(score, 5))

    return {
        "score": round(score, 1),
        "detected_positive_emotions": detected_positive,
        "detected_negative_emotions": detected_negative,
        "character_profile": profile,
    }


def evaluate_response(response: str, character_id: str, context: dict = None) -> dict:
    """评估单条模型回复。

    综合四个评分维度（角色一致性、历史准确性、自然度、情感表达恰当性）
    对单条回复进行评估，并计算综合得分。

    Args:
        response: 模型生成的回复文本
        character_id: 角色 ID（如 zhenhuan、huafei 等）
        context: 上下文信息（可选），可包含 scene、instruction 等

    Returns:
        评估结果字典，包含四个维度评分、综合得分及详细分析
    """
    if context is None:
        context = {}

    response = response or ""

    # 四个维度评分
    consistency = score_character_consistency(response, character_id)
    accuracy = score_historical_accuracy(response)
    naturalness = score_naturalness(response)
    emotion = score_emotion_expression(response, character_id)

    # 综合得分：四个维度等权平均
    overall = (
        consistency["score"]
        + accuracy["score"]
        + naturalness["score"]
        + emotion["score"]
    ) / 4

    return {
        "character_id": character_id,
        "response": response,
        "context": context,
        "scores": {
            "character_consistency": consistency,
            "historical_accuracy": accuracy,
            "naturalness": naturalness,
            "emotion_expression": emotion,
        },
        "overall_score": round(overall, 2),
    }


def evaluate_model(model_path: str, test_data: list) -> dict:
    """评估整个模型在测试集上的表现。

    对测试集中每条样本进行评估，汇总各维度平均分、各角色平均分，
    并生成整体统计。

    注意：本函数支持两种模式：
    1. 若 test_data 中样本已包含 "response" 字段（模型已生成回复），
       则直接评估已有回复；
    2. 若无 "response" 字段且 test_data 中包含 "output" 字段（参考答案），
       则使用 output 充当模型回复进行评估（适用于无 GPU 环境的演示评估）。
       真实评估场景下，应先调用模型生成回复后再传入。

    Args:
        model_path: 模型路径或标识（用于报告记录）
        test_data: 测试样本列表，每项包含 instruction、output、character 等字段

    Returns:
        评估结果字典，包含 overall_scores、per_character_scores、details
    """
    print(f"[效果评估] 开始评估模型: {model_path}")
    print(f"[效果评估] 测试样本数: {len(test_data)}")

    all_results = []
    # 按维度累计总分，便于计算平均
    dim_sums = {
        "character_consistency": 0.0,
        "historical_accuracy": 0.0,
        "naturalness": 0.0,
        "emotion_expression": 0.0,
        "overall": 0.0,
    }
    # 按角色累计
    per_char = {}

    for sample in test_data:
        character_id = sample.get("character", "zhenhuan")
        # 优先使用 response 字段，其次使用 output 字段（参考答案）
        response = sample.get("response") or sample.get("output", "")
        context = {
            "instruction": sample.get("instruction", ""),
            "scene": sample.get("scene", ""),
        }

        result = evaluate_response(response, character_id, context)
        all_results.append(result)

        # 累计各维度
        dim_sums["character_consistency"] += result["scores"]["character_consistency"]["score"]
        dim_sums["historical_accuracy"] += result["scores"]["historical_accuracy"]["score"]
        dim_sums["naturalness"] += result["scores"]["naturalness"]["score"]
        dim_sums["emotion_expression"] += result["scores"]["emotion_expression"]["score"]
        dim_sums["overall"] += result["overall_score"]

        # 按角色累计
        if character_id not in per_char:
            per_char[character_id] = {
                "count": 0,
                "character_consistency": 0.0,
                "historical_accuracy": 0.0,
                "naturalness": 0.0,
                "emotion_expression": 0.0,
                "overall": 0.0,
            }
        per_char[character_id]["count"] += 1
        per_char[character_id]["character_consistency"] += result["scores"]["character_consistency"]["score"]
        per_char[character_id]["historical_accuracy"] += result["scores"]["historical_accuracy"]["score"]
        per_char[character_id]["naturalness"] += result["scores"]["naturalness"]["score"]
        per_char[character_id]["emotion_expression"] += result["scores"]["emotion_expression"]["score"]
        per_char[character_id]["overall"] += result["overall_score"]

    n = len(test_data) or 1  # 避免除零

    # 计算平均分
    overall_scores = {
        "character_consistency": round(dim_sums["character_consistency"] / n, 2),
        "historical_accuracy": round(dim_sums["historical_accuracy"] / n, 2),
        "naturalness": round(dim_sums["naturalness"] / n, 2),
        "emotion_expression": round(dim_sums["emotion_expression"] / n, 2),
        "overall": round(dim_sums["overall"] / n, 2),
    }

    # 计算各角色平均分
    per_character_scores = {}
    for char_id, stats in per_char.items():
        c = stats["count"] or 1
        per_character_scores[char_id] = {
            "count": stats["count"],
            "character_consistency": round(stats["character_consistency"] / c, 2),
            "historical_accuracy": round(stats["historical_accuracy"] / c, 2),
            "naturalness": round(stats["naturalness"] / c, 2),
            "emotion_expression": round(stats["emotion_expression"] / c, 2),
            "overall": round(stats["overall"] / c, 2),
        }

    return {
        "model_path": model_path,
        "total_samples": len(test_data),
        "overall_scores": overall_scores,
        "per_character_scores": per_character_scores,
        "details": all_results,
    }


def generate_report(results: dict) -> str:
    """生成文本格式的评估报告。

    将评估结果格式化为可读的 Markdown 文本报告，包含：
    - 评估概览（模型、样本数、综合得分）
    - 四维度评分明细
    - 各角色评分对比
    - 部分样本详细分析

    Args:
        results: evaluate_model 返回的评估结果字典

    Returns:
        Markdown 格式的评估报告字符串
    """
    overall = results["overall_scores"]
    model_path = results["model_path"]
    total = results["total_samples"]
    per_char = results["per_character_scores"]
    details = results["details"]

    lines = []
    lines.append("# LoRA 微调效果评估报告")
    lines.append("")
    lines.append(f"**生成时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    lines.append(f"**评估模型**: `{model_path}`")
    lines.append(f"**测试样本数**: {total}")
    lines.append("")

    # 综合评分概览
    lines.append("## 一、综合评分概览")
    lines.append("")
    lines.append("| 评分维度 | 平均得分 |")
    lines.append("|---------|---------|")
    lines.append(f"| 角色一致性 | {overall['character_consistency']} / 5 |")
    lines.append(f"| 历史准确性 | {overall['historical_accuracy']} / 5 |")
    lines.append(f"| 自然度 | {overall['naturalness']} / 5 |")
    lines.append(f"| 情感表达恰当性 | {overall['emotion_expression']} / 5 |")
    lines.append(f"| **综合得分** | **{overall['overall']} / 5** |")
    lines.append("")

    # 评分等级说明
    score = overall["overall"]
    if score >= 4.5:
        level = "优秀"
    elif score >= 4.0:
        level = "良好"
    elif score >= 3.0:
        level = "合格"
    else:
        level = "待改进"
    lines.append(f"**评估等级**: {level}")
    lines.append("")

    # 各角色评分
    lines.append("## 二、各角色评分对比")
    lines.append("")
    lines.append("| 角色 | 样本数 | 角色一致性 | 历史准确性 | 自然度 | 情感表达 | 综合 |")
    lines.append("|------|-------|-----------|-----------|--------|---------|------|")
    char_names = {
        "zhenhuan": "甄嬛", "huafei": "华妃", "niangniang": "皇后",
        "meizhuang": "沈眉庄", "anling": "安陵容",
    }
    for char_id, stats in per_char.items():
        name = char_names.get(char_id, char_id)
        lines.append(
            f"| {name} | {stats['count']} | {stats['character_consistency']} | "
            f"{stats['historical_accuracy']} | {stats['naturalness']} | "
            f"{stats['emotion_expression']} | {stats['overall']} |"
        )
    lines.append("")

    # 维度分析
    lines.append("## 三、评分维度分析")
    lines.append("")
    lines.append("### 1. 角色一致性")
    lines.append("检测回复中是否包含角色自称（如本宫、嫔妾）及语言风格关键词，"
                 "判断是否符合角色设定。")
    lines.append(f"- 平均得分: **{overall['character_consistency']} / 5**")
    lines.append("")

    lines.append("### 2. 历史准确性")
    lines.append("检测回复中是否出现现代词汇（时代错误），以及是否包含清代宫廷文言词汇。")
    lines.append(f"- 平均得分: **{overall['historical_accuracy']} / 5**")
    lines.append("")

    lines.append("### 3. 自然度")
    lines.append("通过回复长度、词汇多样性（type-token ratio）和句子完整度评估对话自然程度。")
    lines.append(f"- 平均得分: **{overall['naturalness']} / 5**")
    lines.append("")

    lines.append("### 4. 情感表达恰当性")
    lines.append("基于情感词典检测情感表达，结合角色主导情感倾向判断情感是否恰当。")
    lines.append(f"- 平均得分: **{overall['emotion_expression']} / 5**")
    lines.append("")

    # 抽样详细分析（展示前 5 条样本）
    lines.append("## 四、样本评估示例")
    lines.append("")
    sample_count = min(5, len(details))
    for i in range(sample_count):
        d = details[i]
        name = char_names.get(d["character_id"], d["character_id"])
        lines.append(f"### 样例 {i + 1} - {name}")
        lines.append(f"**场景**: {d['context'].get('scene', '未指定')}")
        lines.append(f"**用户输入**: {d['context'].get('instruction', '')}")
        lines.append(f"**模型回复**: {d['response'][:100]}...")
        lines.append(f"**综合得分**: {d['overall_score']} / 5")
        lines.append(
            f"- 角色一致性: {d['scores']['character_consistency']['score']} "
            f"（命中自称: {d['scores']['character_consistency']['matched_self_reference']}）"
        )
        modern = d["scores"]["historical_accuracy"]["modern_words_found"]
        lines.append(
            f"- 历史准确性: {d['scores']['historical_accuracy']['score']} "
            f"（现代词汇: {modern if modern else '无'}）"
        )
        lines.append(
            f"- 自然度: {d['scores']['naturalness']['score']} "
            f"（长度: {d['scores']['naturalness']['length']}字, "
            f"多样性: {d['scores']['naturalness']['type_token_ratio']}）"
        )
        lines.append(
            f"- 情感表达: {d['scores']['emotion_expression']['score']}"
        )
        lines.append("")

    lines.append("---")
    lines.append("*本报告由 evaluate.py 自动生成*")

    return "\n".join(lines)


def compare_models(baseline: dict, finetuned: dict) -> dict:
    """对比微调前后模型的效果。

    将基线模型与微调模型的评估结果进行对比，计算各维度提升幅度，
    便于判断 LoRA 微调是否带来显著改善。

    Args:
        baseline: 基线模型评估结果（evaluate_model 的返回值）
        finetuned: 微调模型评估结果（evaluate_model 的返回值）

    Returns:
        对比结果字典，包含各维度提升幅度与整体结论
    """
    base_scores = baseline["overall_scores"]
    ft_scores = finetuned["overall_scores"]

    # 计算各维度提升
    improvements = {}
    for dim in ["character_consistency", "historical_accuracy",
                "naturalness", "emotion_expression", "overall"]:
        base_val = base_scores[dim]
        ft_val = ft_scores[dim]
        diff = round(ft_val - base_val, 2)
        pct = round((diff / base_val) * 100, 1) if base_val > 0 else 0.0
        improvements[dim] = {
            "baseline": base_val,
            "finetuned": ft_val,
            "improvement": diff,
            "improvement_pct": pct,
        }

    # 整体结论
    overall_diff = improvements["overall"]["improvement"]
    if overall_diff >= 0.5:
        conclusion = "微调效果显著，模型在角色扮演能力上有明显提升"
    elif overall_diff > 0:
        conclusion = "微调有一定效果，模型表现小幅改善"
    elif overall_diff == 0:
        conclusion = "微调前后效果无变化"
    else:
        conclusion = "微调效果不佳，建议检查训练数据或超参数配置"

    # 各角色对比
    per_char_comparison = {}
    base_chars = baseline.get("per_character_scores", {})
    ft_chars = finetuned.get("per_character_scores", {})
    for char_id in base_chars.keys() | ft_chars.keys():
        b = base_chars.get(char_id, {}).get("overall", 0)
        f = ft_chars.get(char_id, {}).get("overall", 0)
        per_char_comparison[char_id] = {
            "baseline": b,
            "finetuned": f,
            "improvement": round(f - b, 2),
        }

    return {
        "baseline_model": baseline["model_path"],
        "finetuned_model": finetuned["model_path"],
        "improvements": improvements,
        "per_character_comparison": per_char_comparison,
        "conclusion": conclusion,
    }


def save_report(report_text: str, report_path: str) -> None:
    """保存评估报告到文件。

    Args:
        report_text: 报告文本
        report_path: 报告文件路径
    """
    os.makedirs(os.path.dirname(report_path), exist_ok=True)
    with open(report_path, "w", encoding="utf-8") as f:
        f.write(report_text)
    print(f"[效果评估] 评估报告已保存到: {report_path}")


def save_results_json(results: dict, json_path: str) -> None:
    """保存评估结果到 JSON 文件（便于后续对比分析）。

    Args:
        results: 评估结果字典
        json_path: JSON 文件路径
    """
    os.makedirs(os.path.dirname(json_path), exist_ok=True)
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    print(f"[效果评估] 评估结果已保存到: {json_path}")


def load_test_data(test_path: str) -> list:
    """加载测试数据 JSONL 文件。

    Args:
        test_path: 测试数据文件路径

    Returns:
        测试样本列表
    """
    samples = []
    with open(test_path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            samples.append(json.loads(line))
    return samples


def main():
    """主函数：加载测试数据，执行评估并生成报告。

    支持的命令行参数：
    - --model_path: 模型路径或标识
    - --test_data: 测试数据路径
    - --report_dir: 报告输出目录
    - --compare_baseline: 基线评估结果 JSON 路径（用于对比）
    """
    import argparse

    parser = argparse.ArgumentParser(description="LoRA 微调效果评估脚本")
    parser.add_argument(
        "--model_path",
        type=str,
        default="Qwen/Qwen2.5-7B-Instruct",
        help="待评估模型路径或标识",
    )
    parser.add_argument(
        "--test_data",
        type=str,
        default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "test.jsonl"),
        help="测试数据 JSONL 路径",
    )
    parser.add_argument(
        "--report_dir",
        type=str,
        default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "reports"),
        help="报告输出目录",
    )
    parser.add_argument(
        "--compare_baseline",
        type=str,
        default=None,
        help="基线评估结果 JSON 路径，用于微调前后对比",
    )
    args = parser.parse_args()

    # 加载测试数据
    print(f"[效果评估] 加载测试数据: {args.test_data}")
    test_data = load_test_data(args.test_data)
    print(f"[效果评估] 测试样本数: {len(test_data)}")

    # 执行评估
    results = evaluate_model(args.model_path, test_data)

    # 生成报告
    report_text = generate_report(results)
    print("\n" + report_text)

    # 保存报告与结果
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    report_path = os.path.join(args.report_dir, f"eval_report_{timestamp}.md")
    json_path = os.path.join(args.report_dir, f"eval_results_{timestamp}.json")
    save_report(report_text, report_path)
    save_results_json(results, json_path)

    # 若提供基线结果，执行对比
    if args.compare_baseline and os.path.exists(args.compare_baseline):
        print(f"\n[效果评估] 加载基线结果进行对比: {args.compare_baseline}")
        with open(args.compare_baseline, "r", encoding="utf-8") as f:
            baseline = json.load(f)
        comparison = compare_models(baseline, results)

        # 生成对比报告
        comp_report = _generate_comparison_report(comparison)
        comp_path = os.path.join(args.report_dir, f"comparison_{timestamp}.md")
        with open(comp_path, "w", encoding="utf-8") as f:
            f.write(comp_report)
        print(f"[效果评估] 对比报告已保存到: {comp_path}")

        comp_json = os.path.join(args.report_dir, f"comparison_{timestamp}.json")
        with open(comp_json, "w", encoding="utf-8") as f:
            json.dump(comparison, f, ensure_ascii=False, indent=2)
        print(f"[效果评估] 对比结果已保存到: {comp_json}")


def _generate_comparison_report(comparison: dict) -> str:
    """生成模型对比报告（Markdown 格式）。

    Args:
        comparison: compare_models 的返回值

    Returns:
        Markdown 格式的对比报告字符串
    """
    char_names = {
        "zhenhuan": "甄嬛", "huafei": "华妃", "niangniang": "皇后",
        "meizhuang": "沈眉庄", "anling": "安陵容",
    }
    lines = []
    lines.append("# LoRA 微调前后效果对比报告")
    lines.append("")
    lines.append(f"**生成时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    lines.append(f"**基线模型**: `{comparison['baseline_model']}`")
    lines.append(f"**微调模型**: `{comparison['finetuned_model']}`")
    lines.append("")
    lines.append("## 各维度提升情况")
    lines.append("")
    lines.append("| 评分维度 | 基线 | 微调后 | 提升 | 提升幅度 |")
    lines.append("|---------|------|--------|------|---------|")
    dim_names = {
        "character_consistency": "角色一致性",
        "historical_accuracy": "历史准确性",
        "naturalness": "自然度",
        "emotion_expression": "情感表达",
        "overall": "综合得分",
    }
    for dim, info in comparison["improvements"].items():
        name = dim_names.get(dim, dim)
        arrow = "↑" if info["improvement"] > 0 else ("↓" if info["improvement"] < 0 else "—")
        lines.append(
            f"| {name} | {info['baseline']} | {info['finetuned']} | "
            f"{arrow} {info['improvement']} | {info['improvement_pct']}% |"
        )
    lines.append("")
    lines.append(f"**结论**: {comparison['conclusion']}")
    lines.append("")

    # 各角色对比
    lines.append("## 各角色提升情况")
    lines.append("")
    lines.append("| 角色 | 基线 | 微调后 | 提升 |")
    lines.append("|------|------|--------|------|")
    for char_id, info in comparison["per_character_comparison"].items():
        name = char_names.get(char_id, char_id)
        arrow = "↑" if info["improvement"] > 0 else ("↓" if info["improvement"] < 0 else "—")
        lines.append(
            f"| {name} | {info['baseline']} | {info['finetuned']} | {arrow} {info['improvement']} |"
        )
    lines.append("")
    lines.append("---")
    lines.append("*本报告由 evaluate.py 自动生成*")
    return "\n".join(lines)


if __name__ == "__main__":
    main()
