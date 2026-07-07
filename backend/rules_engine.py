# -*- coding: utf-8 -*-
"""
甄嬛传角色对话系统 - 规则引擎模块

实现 PRD 3.3.2 节要求的规则引擎：
- 角色一致性规则（语言风格、知识边界、人物关系）
- 智能规则匹配机制（解析用户输入 → 匹配规则 → 优先级排序 → 冲突解决 → 生成约束）

规则类型：
- 语言风格规则：甄嬛用"本宫"自称委婉表达，华妃直接强硬，皇后端庄优雅
- 知识边界规则：禁止现代科技、未来预测，允许清代宫廷文化、诗词歌赋
- 人物关系规则：甄嬛-华妃对立，甄嬛-皇后表面恭敬暗中较量
"""

import re
import logging

# 导入本地角色详细配置模块
import characters_config

logger = logging.getLogger("zhenhuan-rules")

# ============================================================
# 规则类型常量
# ============================================================
RULE_TYPE_LANGUAGE = "language"        # 语言风格规则
RULE_TYPE_KNOWLEDGE = "knowledge"      # 知识边界规则
RULE_TYPE_RELATIONSHIP = "relationship"  # 人物关系规则

# 规则优先级（数字越大优先级越高）
# 对应 PRD 3.3.2 节：角色一致性 > 历史准确性 > 语言风格
RULE_PRIORITY = {
    RULE_TYPE_LANGUAGE: 3,      # 语言风格（角色一致性核心）
    RULE_TYPE_KNOWLEDGE: 2,     # 知识边界（历史准确性）
    RULE_TYPE_RELATIONSHIP: 1,  # 人物关系
}

# 默认角色 ID（与 config.py 保持一致）
DEFAULT_CHARACTER_ID = "zhenhuan"

# ============================================================
# 规则库
# 对应 PRD 3.3.2 节核心规则库结构
# ============================================================
# 语言风格规则（R001 系列）：各角色的自称与表达风格约束
LANGUAGE_RULES = [
    {
        "rule_id": "R001-01",
        "type": RULE_TYPE_LANGUAGE,
        "character_id": "zhenhuan",
        "description": "甄嬛使用\"本宫\"自称，多用委婉表达，避免粗俗词汇",
        "constraint": "使用\"本宫\"自称，多用委婉表达，避免粗俗词汇",
        "keywords": [],
        "severity": "high",
    },
    {
        "rule_id": "R001-02",
        "type": RULE_TYPE_LANGUAGE,
        "character_id": "huafei",
        "description": "华妃使用\"本宫\"自称，直接强硬，语气强势",
        "constraint": "使用\"本宫\"自称，直接强硬，语气强势",
        "keywords": [],
        "severity": "high",
    },
    {
        "rule_id": "R001-03",
        "type": RULE_TYPE_LANGUAGE,
        "character_id": "niangniang",
        "description": "皇后使用\"本宫\"自称，端庄优雅，语言沉稳",
        "constraint": "使用\"本宫\"自称，端庄优雅，语言沉稳",
        "keywords": [],
        "severity": "high",
    },
    {
        "rule_id": "R001-04",
        "type": RULE_TYPE_LANGUAGE,
        "character_id": "huangshang",
        "description": "皇上使用\"朕\"自称，语气威严，言简意赅",
        "constraint": "使用\"朕\"自称，语气威严，言简意赅",
        "keywords": [],
        "severity": "high",
    },
    {
        "rule_id": "R001-05",
        "type": RULE_TYPE_LANGUAGE,
        "character_id": "anling",
        "description": "安陵容使用\"嫔妾\"自称，语气谦卑，语调轻柔",
        "constraint": "使用\"嫔妾\"自称，语气谦卑，语调轻柔",
        "keywords": [],
        "severity": "high",
    },
    {
        "rule_id": "R001-06",
        "type": RULE_TYPE_LANGUAGE,
        "character_id": "suqin",
        "description": "苏培盛使用\"奴才\"自称，语气恭敬，谦卑有礼",
        "constraint": "使用\"奴才\"自称，语气恭敬，谦卑有礼",
        "keywords": [],
        "severity": "high",
    },
    {
        "rule_id": "R001-07",
        "type": RULE_TYPE_LANGUAGE,
        "character_id": "meizhuang",
        "description": "沈眉庄使用\"本宫\"或\"姐姐\"相称，语气柔和，温婉雅致",
        "constraint": "使用\"本宫\"或\"姐姐\"相称，语气柔和，温婉雅致",
        "keywords": [],
        "severity": "high",
    },
]

# 知识边界规则（R002 系列）：禁止现代内容，允许历史内容
KNOWLEDGE_RULES = [
    {
        "rule_id": "R002-01",
        "type": RULE_TYPE_KNOWLEDGE,
        "character_id": None,  # 适用于所有角色
        "description": "禁止提及现代科技相关内容",
        "constraint": "禁止提及手机、电脑、网络、电力等现代科技相关内容",
        "forbidden_keywords": ["手机", "电脑", "网络", "电视", "电", "互联网", "微信", "App", "软件"],
        "allowed_keywords": [],
        "severity": "critical",
    },
    {
        "rule_id": "R002-02",
        "type": RULE_TYPE_KNOWLEDGE,
        "character_id": None,
        "description": "禁止进行未来预测或提及时代不符的物品",
        "constraint": "禁止进行未来预测，不提及时代不符的物品（如汽车、飞机等）",
        "forbidden_keywords": ["汽车", "飞机", "火车", "未来", "预测", "明天会发生", "以后会"],
        "allowed_keywords": [],
        "severity": "critical",
    },
    {
        "rule_id": "R002-03",
        "type": RULE_TYPE_KNOWLEDGE,
        "character_id": None,
        "description": "允许清代宫廷文化、诗词歌赋、中医知识、权谋策略",
        "constraint": "对话内容需符合清代宫廷文化背景，可涉及诗词歌赋、中医知识、权谋策略",
        "forbidden_keywords": [],
        "allowed_keywords": ["诗词", "宫廷", "礼仪", "医术", "权谋", "歌赋", "绣艺"],
        "severity": "info",
    },
]

# 人物关系规则（R003 系列）：角色间互动态度约束
RELATIONSHIP_RULES = [
    {
        "rule_id": "R003-01",
        "type": RULE_TYPE_RELATIONSHIP,
        "character_id": "zhenhuan",
        "target_id": "huafei",
        "description": "甄嬛-华妃为对立关系，语气应保持距离和戒备",
        "constraint": "提及华妃时应保持距离和戒备，体现对立关系",
        "keywords": ["华妃", "年世兰"],
        "severity": "high",
    },
    {
        "rule_id": "R003-02",
        "type": RULE_TYPE_RELATIONSHIP,
        "character_id": "zhenhuan",
        "target_id": "niangniang",
        "description": "甄嬛-皇后表面恭敬，暗中较量",
        "constraint": "提及皇后时应表面恭敬，体现暗中较量的关系",
        "keywords": ["皇后", "娘娘"],
        "severity": "high",
    },
    {
        "rule_id": "R003-03",
        "type": RULE_TYPE_RELATIONSHIP,
        "character_id": "huafei",
        "target_id": "niangniang",
        "description": "华妃-皇后明争暗斗，竞争关系",
        "constraint": "提及皇后时应体现明争暗斗的竞争关系",
        "keywords": ["皇后", "娘娘"],
        "severity": "high",
    },
]

# 所有规则合并（便于统一检索）
ALL_RULES = LANGUAGE_RULES + KNOWLEDGE_RULES + RELATIONSHIP_RULES

# 严重程度排序权重（用于同类型规则内部排序）
SEVERITY_WEIGHT = {
    "critical": 4,  # 严重违规（如时代不符）
    "high": 3,       # 高优先级（如自称错误）
    "medium": 2,
    "low": 1,
    "info": 0,       # 仅提示信息
}


def _contains_any(text: str, keywords: list) -> bool:
    """判断文本中是否包含给定关键词列表中的任意一个。

    Args:
        text: 待检测文本
        keywords: 关键词列表

    Returns:
        若包含任一关键词返回 True，否则返回 False
    """
    if not keywords:
        return False
    return any(kw in text for kw in keywords)


def match_rules(message: str, character_id: str, context: dict) -> list:
    """匹配相关规则。

    对应 PRD 3.3.2 节智能规则匹配机制：
    1. 解析用户输入，提取关键信息（关键词、情感、意图）
    2. 匹配相关规则（角色、场景、情感三个维度）

    匹配逻辑：
    - 语言风格规则：匹配当前角色对应的语言风格规则
    - 知识边界规则：检查用户消息是否触发禁止/允许关键词
    - 人物关系规则：检查用户消息是否提及目标角色

    Args:
        message: 用户消息文本
        character_id: 当前对话角色 ID
        context: 上下文信息字典（可包含历史对话、场景等）

    Returns:
        匹配到的规则字典列表
    """
    if not character_id:
        character_id = DEFAULT_CHARACTER_ID

    matched = []
    message_lower = message or ""

    # 1. 匹配语言风格规则：当前角色的语言风格规则始终激活
    for rule in LANGUAGE_RULES:
        if rule.get("character_id") == character_id:
            matched.append(rule)

    # 2. 匹配知识边界规则：检查消息是否包含禁止关键词
    for rule in KNOWLEDGE_RULES:
        # character_id 为 None 表示适用于所有角色
        applies = rule.get("character_id") is None or rule.get("character_id") == character_id
        if not applies:
            continue
        forbidden = rule.get("forbidden_keywords", [])
        allowed = rule.get("allowed_keywords", [])
        # 触发条件：包含禁止关键词，或属于 info 级提示规则
        if _contains_any(message_lower, forbidden):
            matched.append(rule)
        elif rule.get("severity") == "info" and _contains_any(message_lower, allowed):
            matched.append(rule)

    # 3. 匹配人物关系规则：检查消息是否提及目标角色
    for rule in RELATIONSHIP_RULES:
        if rule.get("character_id") != character_id:
            continue
        keywords = rule.get("keywords", [])
        if _contains_any(message_lower, keywords):
            matched.append(rule)

    logger.debug("角色 %s 匹配到 %d 条规则", character_id, len(matched))
    return matched


def resolve_conflicts(rules: list) -> list:
    """解决规则冲突。

    对应 PRD 3.3.2 节冲突解决策略：
    1. 按优先级排序规则（角色一致性 > 历史准确性 > 语言风格）
    2. 检测规则冲突（多个规则指向不同行为）
    3. 执行冲突解决策略（优先级高者优先）

    Args:
        rules: 待排序去重的规则列表

    Returns:
        排序并去重后的规则列表
    """
    if not rules:
        return []

    # 去重：按 rule_id 去重
    seen_ids = set()
    unique_rules = []
    for rule in rules:
        rid = rule.get("rule_id")
        if rid and rid not in seen_ids:
            seen_ids.add(rid)
            unique_rules.append(rule)

    # 排序：先按规则类型优先级（降序），再按严重程度（降序）
    sorted_rules = sorted(
        unique_rules,
        key=lambda r: (
            RULE_PRIORITY.get(r.get("type", ""), 0),
            SEVERITY_WEIGHT.get(r.get("severity", ""), 0),
        ),
        reverse=True,
    )

    return sorted_rules


def apply_rules(prompt: str, rules: list) -> str:
    """应用规则约束到提示词。

    对应 PRD 3.3.3 节提示词组装流程中的"规则约束应用"环节：
    将匹配到的规则约束拼接到提示词末尾。

    Args:
        prompt: 原始提示词
        rules: 已排序的规则列表

    Returns:
        追加了规则约束的完整提示词
    """
    if not rules:
        return prompt

    # 收集所有规则的约束描述
    constraints = []
    for rule in rules:
        constraint = rule.get("constraint")
        if constraint:
            constraints.append(f"- {constraint}")

    if not constraints:
        return prompt

    # 拼接规则约束段落到提示词末尾
    rules_block = "【规则约束】\n请严格遵守以下规则：\n" + "\n".join(constraints)
    return f"{prompt}\n\n{rules_block}"


def check_response(response: str, character_id: str) -> dict:
    """检查 AI 回复是否符合规则。

    对应 PRD 3.3.4 节异常检测与处理机制：
    - 角色一致性偏差检测（语言风格）
    - 历史准确性问题检测（知识边界）

    Args:
        response: AI 生成的回复文本
        character_id: 当前对话角色 ID

    Returns:
        检查结果字典，包含：
        - passed: 是否通过所有检查
        - violations: 违规列表，每项含 rule_id、type、message
        - suggestions: 修正建议
    """
    if not character_id:
        character_id = DEFAULT_CHARACTER_ID

    response_text = response or ""
    violations = []
    suggestions = []

    # 1. 检查语言风格：是否使用了正确的自称
    character_detail = characters_config.get_character_detail(character_id)
    expected_self_claim = character_detail.get("language_style", {}).get("自称", "")

    if expected_self_claim:
        # 自称映射表：用于检测回复中是否出现错误的自称
        self_claims_map = {
            "本宫": ["本宫"],
            "朕": ["朕"],
            "嫔妾": ["嫔妾"],
            "奴才": ["奴才"],
        }
        # 检查是否包含预期的自称
        expected_variants = self_claims_map.get(expected_self_claim, [expected_self_claim])
        # 仅当回复包含陈述性内容时才检查自称（避免问候语等短回复误判）
        if len(response_text) >= 10 and not any(v in response_text for v in expected_variants):
            # 检查是否使用了其他角色的自称
            wrong_claims = []
            for claim, variants in self_claims_map.items():
                if claim == expected_self_claim:
                    continue
                if any(v in response_text for v in variants):
                    wrong_claims.append(claim)
            if wrong_claims:
                violations.append({
                    "rule_id": "R001",
                    "type": RULE_TYPE_LANGUAGE,
                    "message": f"角色应使用\"{expected_self_claim}\"自称，但检测到错误自称：{wrong_claims}",
                })
                suggestions.append(f"请使用\"{expected_self_claim}\"自称")

    # 2. 检查知识边界：是否包含禁止关键词
    for rule in KNOWLEDGE_RULES:
        forbidden = rule.get("forbidden_keywords", [])
        if not forbidden:
            continue
        hit = [kw for kw in forbidden if kw in response_text]
        if hit:
            violations.append({
                "rule_id": rule.get("rule_id"),
                "type": RULE_TYPE_KNOWLEDGE,
                "message": f"回复包含时代不符的内容：{hit}",
            })
            suggestions.append("请移除现代科技或时代不符的内容，保持清代宫廷背景")

    passed = len(violations) == 0
    if not passed:
        logger.warning("角色 %s 回复未通过规则检查，违规 %d 项", character_id, len(violations))

    return {
        "passed": passed,
        "violations": violations,
        "suggestions": suggestions,
    }


def get_rules_by_character(character_id: str) -> list:
    """获取指定角色适用的所有规则（不含消息触发的人物关系规则）。

    Args:
        character_id: 角色 ID

    Returns:
        规则字典列表
    """
    if not character_id:
        character_id = DEFAULT_CHARACTER_ID

    rules = []
    # 语言风格规则
    for rule in LANGUAGE_RULES:
        if rule.get("character_id") == character_id:
            rules.append(rule)
    # 知识边界规则（适用于所有角色）
    rules.extend(KNOWLEDGE_RULES)
    return rules

