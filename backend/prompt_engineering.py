# -*- coding: utf-8 -*-
"""
甄嬛传角色对话系统 - 提示词工程核心模块

实现 PRD 3.3.1 节要求的三级提示词体系：
- 系统级提示（不可变）：角色设定约束、历史背景约束、语言风格约束
- 场景级提示（可配置）：场景类型、情感状态、话题范围、互动深度
- 用户级提示（动态生成）：用户画像（技术熟练度、对话风格偏好等）
- 规则约束提示：从规则引擎匹配的规则约束

实现 PRD 3.3.3 节要求的提示词组装流程：
系统级 → 角色属性注入 → 场景级 → 用户级 → 规则约束 → 完整提示词
"""

import logging

# 导入本地配置与规则引擎模块
import config
import characters_config
import rules_engine

logger = logging.getLogger("zhenhuan-prompt")

# ============================================================
# 场景与情感常量（对应 PRD 3.3.1 节场景级提示模板）
# ============================================================
# 场景类型
SCENE_TYPES = ["日常", "宫廷争斗", "情感交流", "权谋商讨"]
# 情感状态
EMOTION_TYPES = ["平静", "喜悦", "愤怒", "悲伤", "焦虑"]
# 互动深度
INTERACTION_DEPTHS = ["浅层", "中等", "深度"]

# 默认场景与情感
DEFAULT_SCENE_TYPE = "日常"
DEFAULT_EMOTION = "平静"
DEFAULT_DEPTH = "中等"

# ============================================================
# 场景检测关键词表（用于 detect_scene 函数）
# ============================================================
SCENE_KEYWORDS = {
    "日常": ["你好", "今日", "近来", "可好", "吃了吗", "闲聊", "天气", "早安", "晚安", "近来可好"],
    "宫廷争斗": ["争宠", "皇上", "妃子", "宫斗", "位分", "晋封", "恩宠", "宠妃", "争斗", "算计", "陷害"],
    "情感交流": ["想念", "喜欢", "伤心", "难过", "思念", "牵挂", "心疼", "思念", "想念", "孤独", "寂寞"],
    "权谋商讨": ["计策", "谋划", "对付", "筹谋", "布局", "筹算", "权谋", "策略", "计谋", "谋划"],
}

# 情感检测关键词表
EMOTION_KEYWORDS = {
    "喜悦": ["开心", "高兴", "喜欢", "欣喜", "愉快", "欢喜", "快乐", "高兴", "欣慰", "喜悦"],
    "愤怒": ["生气", "讨厌", "可恶", "气愤", "怒", "愤恨", "恼怒", "怒火", "气愤", "憎恶"],
    "悲伤": ["伤心", "难过", "想念", "思念", "悲", "哀伤", "痛心", "落泪", "哭泣", "悲切"],
    "焦虑": ["担心", "害怕", "忧虑", "焦虑", "忧心", "不安", "惶恐", "忧惧", "忐忑", "忧心"],
}


def build_system_prompt(character_id: str) -> str:
    """构建系统级提示词。

    对应 PRD 3.3.1 节系统级提示（不可变）：
    - 角色设定约束（性格特征、语言风格）
    - 历史背景约束（清代宫廷）
    - 语言风格约束（自称、表达方式）

    组合 config.py 中的基础角色提示词与 characters_config.py 中的详细设定，
    形成完整的系统级提示词。

    Args:
        character_id: 角色 ID（如 zhenhuan、huafei 等）

    Returns:
        系统级提示词字符串
    """
    # 获取基础角色配置（含 system_prompt）
    character = config.get_character(character_id)
    base_prompt = character.get("system_prompt", "")
    char_name = character.get("name", "")

    # 获取角色详细设定
    detail = characters_config.get_character_detail(character_id)
    personality_scores = detail.get("personality_scores", {})
    language_style = detail.get("language_style", {})
    knowledge_domains = detail.get("knowledge_domains", [])
    emotion_expression = detail.get("emotion_expression", {})
    verbal_habits = detail.get("verbal_habits", [])

    # 角色属性注入：将详细设定拼接为属性段落
    attr_lines = []

    # 性格特征评分
    if personality_scores:
        scores_text = "、".join([f"{k}({v}分)" for k, v in personality_scores.items()])
        attr_lines.append(f"- 性格特征：{scores_text}")

    # 语言风格
    if language_style:
        style_parts = [f"{k}：{v}" for k, v in language_style.items()]
        attr_lines.append(f"- 语言风格：{'，'.join(style_parts)}")

    # 知识领域
    if knowledge_domains:
        attr_lines.append(f"- 知识领域：精通{'、'.join(knowledge_domains)}")

    # 情感表达
    if emotion_expression:
        emotion_parts = [f"{k}：{v}" for k, v in emotion_expression.items()]
        attr_lines.append(f"- 情感表达：{'，'.join(emotion_parts)}")

    # 口头习惯
    if verbal_habits:
        attr_lines.append(f"- 口头习惯：{'，'.join(verbal_habits)}")

    attr_block = "\n".join(attr_lines)

    # 组装系统级提示词：基础提示 + 角色属性注入
    system_prompt = (
        f"{base_prompt}\n\n"
        f"【角色详细属性】\n{attr_block}\n\n"
        f"【不可变约束】\n"
        f"1. 严格遵守角色设定的性格特征和语言风格\n"
        f"2. 对话内容需符合清代宫廷历史背景\n"
        f"3. 不提及时代不符的内容和现代词汇\n"
        f"4. 保持角色间的历史关系和立场\n"
        f"5. 回复长度控制在{config.DEFAULT_MIN_LENGTH}-{config.DEFAULT_MAX_LENGTH}字之间"
    )

    logger.debug("构建角色 %s(%s) 系统级提示词，长度: %d", character_id, char_name, len(system_prompt))
    return system_prompt


def build_scene_prompt(scene_type: str, emotion: str, topic: str, depth: str) -> str:
    """构建场景级提示词。

    对应 PRD 3.3.1 节场景级提示（可配置）：
    - 场景类型（日常/宫廷争斗/情感交流/权谋商讨）
    - 情感状态（平静/喜悦/愤怒/悲伤/焦虑）
    - 话题范围
    - 互动深度（浅层/中等/深度）

    Args:
        scene_type: 场景类型
        emotion: 情感状态
        topic: 话题范围
        depth: 互动深度

    Returns:
        场景级提示词字符串
    """
    # 参数校验与默认值回退
    if scene_type not in SCENE_TYPES:
        scene_type = DEFAULT_SCENE_TYPE
    if emotion not in EMOTION_TYPES:
        emotion = DEFAULT_EMOTION
    if depth not in INTERACTION_DEPTHS:
        depth = DEFAULT_DEPTH
    if not topic:
        topic = "宫廷日常"

    scene_prompt = (
        "【当前对话情境】\n"
        f"- 场景类型：{scene_type}（日常/宫廷争斗/情感交流/权谋商讨）\n"
        f"- 情感状态：{emotion}（平静/喜悦/愤怒/悲伤/焦虑）\n"
        f"- 话题范围：{topic}\n"
        f"- 互动深度：{depth}（浅层/中等/深度）\n\n"
        "请根据以上情境调整你的回复风格和内容。"
    )

    return scene_prompt


def build_user_prompt(user_profile: dict) -> str:
    """构建用户级提示词。

    对应 PRD 3.3.1 节用户级提示（动态生成）：
    - 技术熟练度（新手/熟练/专家）
    - 对话风格偏好（简洁/详细/诗意）
    - 历史对话主题（高频话题列表）
    - 用户情感倾向

    Args:
        user_profile: 用户画像字典，包含以下可选字段：
            - proficiency: 技术熟练度
            - style_preference: 对话风格偏好
            - history_topics: 历史对话主题列表
            - emotion_tendency: 用户情感倾向

    Returns:
        用户级提示词字符串
    """
    if not user_profile:
        return ""

    proficiency = user_profile.get("proficiency", "熟练")
    style_preference = user_profile.get("style_preference", "标准")
    history_topics = user_profile.get("history_topics", [])
    emotion_tendency = user_profile.get("emotion_tendency", "平和")

    # 历史对话主题格式化
    if history_topics:
        topics_text = "、".join(history_topics) if isinstance(history_topics, list) else str(history_topics)
    else:
        topics_text = "暂无记录"

    user_prompt = (
        "【用户画像】\n"
        f"- 技术熟练度：{proficiency}（新手/熟练/专家）\n"
        f"- 对话风格偏好：{style_preference}（简洁/详细/诗意）\n"
        f"- 历史对话主题：{topics_text}\n"
        f"- 用户情感倾向：{emotion_tendency}\n\n"
        "请根据用户特点调整互动方式。"
    )

    return user_prompt


# 占位：detect_scene 与 assemble_prompt 将通过 Edit 追加


def detect_scene(message: str) -> dict:
    """从用户消息中检测场景和情感。

    对应 PRD 3.3.2 节智能规则匹配机制中的"解析用户输入，提取关键信息"环节：
    基于关键词匹配识别场景类型与情感状态。

    Args:
        message: 用户消息文本

    Returns:
        检测结果字典，包含：
        - scene_type: 场景类型（日常/宫廷争斗/情感交流/权谋商讨）
        - emotion: 情感状态（平静/喜悦/愤怒/悲伤/焦虑）
        - topic: 话题范围（基于消息提取）
        - depth: 互动深度（基于消息长度推断）
    """
    message_text = message or ""

    # 1. 场景类型检测：统计各场景关键词命中数，取命中最多的场景
    scene_type = DEFAULT_SCENE_TYPE
    max_hits = 0
    for scene, keywords in SCENE_KEYWORDS.items():
        hits = sum(1 for kw in keywords if kw in message_text)
        if hits > max_hits:
            max_hits = hits
            scene_type = scene

    # 2. 情感状态检测：统计各情感关键词命中数，取命中最多的情感
    emotion = DEFAULT_EMOTION
    max_emotion_hits = 0
    for emo, keywords in EMOTION_KEYWORDS.items():
        hits = sum(1 for kw in keywords if kw in message_text)
        if hits > max_emotion_hits:
            max_emotion_hits = hits
            emotion = emo

    # 3. 话题范围：基于消息内容简化提取（取消息前 20 字作为话题摘要）
    topic = message_text[:20] + "..." if len(message_text) > 20 else message_text
    if not topic:
        topic = "宫廷日常"

    # 4. 互动深度：基于消息长度推断
    msg_len = len(message_text)
    if msg_len < 10:
        depth = "浅层"
    elif msg_len < 50:
        depth = "中等"
    else:
        depth = "深度"

    result = {
        "scene_type": scene_type,
        "emotion": emotion,
        "topic": topic,
        "depth": depth,
    }
    logger.debug("消息场景检测: %s", result)
    return result


def assemble_prompt(character_id: str, message: str, context: dict) -> str:
    """组装完整提示词。

    对应 PRD 3.3.3 节提示词组装流程：
    1. 系统级提示（固定模板）
    2. 角色属性注入（角色档案数据）
    3. 场景级提示（动态生成）
    4. 用户级提示（个性化分析）
    5. 规则约束应用（匹配规则库）
    → 输出：完整提示词 → AI 模型

    Args:
        character_id: 角色 ID
        message: 用户消息文本
        context: 上下文信息字典，可包含：
            - user_profile: 用户画像（用于构建用户级提示）
            - scene: 预设场景信息（scene_type/emotion/topic/depth），
                     若不提供则自动检测
            - history: 历史对话列表

    Returns:
        完整的提示词字符串
    """
    if not character_id:
        character_id = config.DEFAULT_ROLE
    if not context:
        context = {}

    logger.info("开始组装提示词 - 角色: %s, 消息长度: %d", character_id, len(message or ""))

    # 步骤 1 + 2：系统级提示 + 角色属性注入
    system_prompt = build_system_prompt(character_id)

    # 步骤 3：场景级提示（若 context 中提供预设场景则使用，否则自动检测）
    preset_scene = context.get("scene")
    if preset_scene and isinstance(preset_scene, dict):
        scene_type = preset_scene.get("scene_type", DEFAULT_SCENE_TYPE)
        emotion = preset_scene.get("emotion", DEFAULT_EMOTION)
        topic = preset_scene.get("topic", "")
        depth = preset_scene.get("depth", DEFAULT_DEPTH)
    else:
        detected = detect_scene(message)
        scene_type = detected["scene_type"]
        emotion = detected["emotion"]
        topic = detected["topic"]
        depth = detected["depth"]
    scene_prompt = build_scene_prompt(scene_type, emotion, topic, depth)

    # 步骤 4：用户级提示（从 context 中提取用户画像）
    user_profile = context.get("user_profile", {})
    user_prompt = build_user_prompt(user_profile)

    # 步骤 5：规则约束应用（匹配规则库 → 优先级排序 → 冲突解决 → 生成约束）
    matched_rules = rules_engine.match_rules(message, character_id, context)
    resolved_rules = rules_engine.resolve_conflicts(matched_rules)

    # 组装：系统级 → 场景级 → 用户级 → 用户消息
    parts = [system_prompt, scene_prompt]
    if user_prompt:
        parts.append(user_prompt)

    # 拼接用户消息（作为最后一条 user 消息的参考）
    parts.append(f"【用户消息】\n{message}")
    base_prompt = "\n\n".join(parts)

    # 应用规则约束
    full_prompt = rules_engine.apply_rules(base_prompt, resolved_rules)

    logger.info(
        "提示词组装完成 - 角色: %s, 场景: %s, 情感: %s, 规则数: %d, 总长度: %d",
        character_id, scene_type, emotion, len(resolved_rules), len(full_prompt),
    )
    return full_prompt

