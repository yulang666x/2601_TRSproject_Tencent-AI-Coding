# -*- coding: utf-8 -*-
"""
甄嬛传角色对话系统 - 角色属性养成系统模块

实现 PRD 2.1 节要求的角色属性养成功能：
- 五维属性系统（忠诚度、智慧值、好感度、亲密度、信任度）
- 基于对话评分的属性动态增长机制
- 基于属性阈值的成就解锁系统
- 每日/每周任务系统
- 角色等级与称号系统

属性维度（每个角色都有，取值范围 0-100）：
    - loyalty      忠诚度：角色对用户的忠诚程度
    - wisdom       智慧值：角色展现的智慧水平
    - favorability 好感度：角色对用户的好感程度
    - intimacy     亲密度：角色与用户的亲密程度
    - trust        信任度：角色对用户的信任程度

数据存储：使用 JSON 文件（backend/data/attributes.json），不需要数据库
"""

import os
import json
import random
import logging
from datetime import datetime, date

# ============================================================
# 日志配置
# ============================================================
logger = logging.getLogger("zhenhuan-attributes")

# ============================================================
# 常量定义
# ============================================================

# 数据存储目录与文件路径（位于 backend/data 下）
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
DATA_FILE = os.path.join(DATA_DIR, "attributes.json")

# 五维属性键名列表
ATTRIBUTE_KEYS = ["loyalty", "wisdom", "favorability", "intimacy", "trust"]

# 属性中文映射（便于前端展示）
ATTRIBUTE_NAMES = {
    "loyalty": "忠诚度",
    "wisdom": "智慧值",
    "favorability": "好感度",
    "intimacy": "亲密度",
    "trust": "信任度",
}

# 属性取值范围
ATTRIBUTE_MIN = 0
ATTRIBUTE_MAX = 100

# 属性初始值（新角色默认起始值）
ATTRIBUTE_INIT_VALUE = 50

# ============================================================
# 评分维度与属性的映射关系
# 对应 PRD 2.1 节：不同评分维度影响不同属性
# ============================================================
# 评分维度 key → 影响的属性 key
# - consistency  一致性（角色表现是否符合设定）→ loyalty 忠诚度
# - naturalness  自然度（对话是否自然流畅）→ intimacy 亲密度
# - depth         深度（对话内容是否有深度）→ wisdom 智慧值
# - emotion       情感（情感表达是否到位）→ favorability 好感度
# - credibility   可信度（回复是否真实可信）→ trust 信任度
RATING_DIMENSION_MAP = {
    "consistency": "loyalty",
    "naturalness": "intimacy",
    "depth": "wisdom",
    "emotion": "favorability",
    "credibility": "trust",
}

# 评分星级（1-5）对应的属性变化范围
# 对应 PRD 2.1 节属性增长逻辑
RATING_EFFECT = {
    5: {"delta_range": (3, 5), "desc": "大幅增长"},   # 5星：属性大幅增长（+3-5）
    4: {"delta_range": (1, 2), "desc": "小幅增长"},   # 4星：属性小幅增长（+1-2）
    3: {"delta_range": (0, 0), "desc": "保持不变"},    # 3星：属性不变
    2: {"delta_range": (-2, -1), "desc": "小幅下降"},  # 2星：属性小幅下降（-1-2）
    1: {"delta_range": (-5, -3), "desc": "大幅下降"},   # 1星：属性大幅下降（-3-5）
}

# 评分星级有效范围
RATING_MIN = 1
RATING_MAX = 5

# 默认角色 ID（与 config.py 保持一致）
DEFAULT_CHARACTER_ID = "zhenhuan"

# ============================================================
# 等级与称号系统
# ============================================================
# 等级范围 1-10，根据五维属性平均值计算
LEVEL_MIN = 1
LEVEL_MAX = 10

# 等级对应的称号（index 0 对应等级 1）
LEVEL_TITLES = [
    "初识之人",    # 等级 1
    "泛泛之交",    # 等级 2
    "相识之友",    # 等级 3
    "相知之友",    # 等级 4
    "莫逆之交",    # 等级 5
    "知心之友",    # 等级 6
    "挚友",        # 等级 7
    "至交",        # 等级 8
    "知己",        # 等级 9
    "至交知己",    # 等级 10
]

# ============================================================
# 成就定义
# 对应 PRD 2.1 节：基于属性阈值解锁成就
# ============================================================
# 成就定义列表
# - id            成就唯一标识
# - name          成就名称
# - description   成就描述
# - type          成就类型：attribute（属性型）/ message（消息数型）/ composite（复合型）
# - condition     解锁条件字典
ACHIEVEMENTS = [
    # ---------------- 单项属性成就 ----------------
    {
        "id": "loyal_subject",
        "name": "忠心耿耿",
        "description": "忠诚度达到 80 以上",
        "type": "attribute",
        "condition": {"attribute": "loyalty", "op": ">=", "value": 80},
    },
    {
        "id": "wise_scholar",
        "name": "智慧过人",
        "description": "智慧值达到 80 以上",
        "type": "attribute",
        "condition": {"attribute": "wisdom", "op": ">=", "value": 80},
    },
    {
        "id": "knowing_friend",
        "name": "知心好友",
        "description": "好感度达到 80 以上",
        "type": "attribute",
        "condition": {"attribute": "favorability", "op": ">=", "value": 80},
    },
    {
        "id": "intimate_companion",
        "name": "亲密无间",
        "description": "亲密度达到 80 以上",
        "type": "attribute",
        "condition": {"attribute": "intimacy", "op": ">=", "value": 80},
    },
    {
        "id": "deeply_trusted",
        "name": "深得信任",
        "description": "信任度达到 80 以上",
        "type": "attribute",
        "condition": {"attribute": "trust", "op": ">=", "value": 80},
    },
    # ---------------- 复合属性成就 ----------------
    {
        "id": "all_rounder",
        "name": "全才之友",
        "description": "所有属性均达到 60 以上",
        "type": "composite",
        "condition": {"all_attributes": ">=", "value": 60},
    },
    {
        "id": "soulmate",
        "name": "莫逆之交",
        "description": "所有属性均达到 80 以上",
        "type": "composite",
        "condition": {"all_attributes": ">=", "value": 80},
    },
    {
        "id": "ultimate_soulmate",
        "name": "至交知己",
        "description": "所有属性均达到 90 以上",
        "type": "composite",
        "condition": {"all_attributes": ">=", "value": 90},
    },
    # ---------------- 消息数成就 ----------------
    {
        "id": "first_conversation",
        "name": "初次相遇",
        "description": "完成首次对话",
        "type": "message",
        "condition": {"message_count": ">=", "value": 1},
    },
    {
        "id": "chatterbox",
        "name": "话匣子",
        "description": "累计对话达到 50 次",
        "type": "message",
        "condition": {"message_count": ">=", "value": 50},
    },
    {
        "id": "loyal_companion",
        "name": "不离不弃",
        "description": "累计对话达到 200 次",
        "type": "message",
        "condition": {"message_count": ">=", "value": 200},
    },
]

# ============================================================
# 每日/每周任务定义
# 对应 PRD 2.1 节：每日/每周任务系统
# ============================================================
# 每日任务
DAILY_TASKS = [
    {
        "id": "daily_chat_5",
        "name": "每日闲谈",
        "description": "今日与角色对话 5 次",
        "type": "daily",
        "target": 5,
        "reward": {"exp": 5, "desc": "全属性小幅提升"},
    },
    {
        "id": "daily_chat_10",
        "name": "健谈之人",
        "description": "今日与角色对话 10 次",
        "type": "daily",
        "target": 10,
        "reward": {"exp": 10, "desc": "全属性提升"},
    },
]

# 每周任务
WEEKLY_TASKS = [
    {
        "id": "weekly_chat_30",
        "name": "周度知己",
        "description": "本周与角色对话 30 次",
        "type": "weekly",
        "target": 30,
        "reward": {"exp": 20, "desc": "全属性较大提升"},
    },
    {
        "id": "weekly_rating_high",
        "name": "周度佳作",
        "description": "本周获得 5 星评价 5 次",
        "type": "weekly",
        "target": 5,
        "reward": {"exp": 15, "desc": "随机属性大幅提升"},
    },
]


# ============================================================
# 数据存储层
# ============================================================
def _ensure_data_dir() -> None:
    """确保数据存储目录存在。

    若目录不存在则自动创建。仅负责目录创建，不涉及文件操作，
    避免与 _save_data 产生递归调用。
    """
    if not os.path.exists(DATA_DIR):
        os.makedirs(DATA_DIR)
        logger.info("创建数据存储目录: %s", DATA_DIR)


def _ensure_data_file() -> None:
    """确保数据文件存在。

    若文件不存在则创建并写入空的初始结构。依赖 _ensure_data_dir 创建目录。
    """
    _ensure_data_dir()
    if not os.path.exists(DATA_FILE):
        # 直接写入空数据，避免调用 _save_data 产生递归
        try:
            with open(DATA_FILE, "w", encoding="utf-8") as f:
                json.dump({}, f, ensure_ascii=False, indent=2)
            logger.info("初始化属性数据文件: %s", DATA_FILE)
        except IOError as e:
            logger.error("初始化属性数据文件失败: %s", e)


def _load_data() -> dict:
    """从 JSON 文件加载全部角色属性数据。

    Returns:
        包含所有角色属性数据的字典，key 为角色 ID
    """
    _ensure_data_file()
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, IOError) as e:
        logger.error("加载属性数据失败: %s", e)
        return {}


def _save_data(data: dict) -> None:
    """将全部角色属性数据写入 JSON 文件。

    Args:
        data: 包含所有角色属性数据的字典
    """
    _ensure_data_dir()
    try:
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    except IOError as e:
        logger.error("保存属性数据失败: %s", e)


def _get_character_data(character_id: str) -> dict:
    """获取指定角色的完整数据（含属性、成就、任务进度等）。

    若角色数据不存在，则自动初始化。

    Args:
        character_id: 角色 ID

    Returns:
        角色完整数据字典
    """
    if not character_id:
        character_id = DEFAULT_CHARACTER_ID

    data = _load_data()
    if character_id not in data:
        # 角色数据不存在，自动初始化
        data[character_id] = init_attributes(character_id)
        _save_data(data)
    return data[character_id]


def _save_character_data(character_id: str, char_data: dict) -> None:
    """保存单个角色数据。

    Args:
        character_id: 角色 ID
        char_data: 角色完整数据字典
    """
    data = _load_data()
    data[character_id] = char_data
    _save_data(data)


# ============================================================
# 核心函数
# ============================================================
def init_attributes(character_id: str) -> dict:
    """初始化角色属性。

    为指定角色创建初始属性数据结构，所有属性初始值为 50（中性起点），
    并初始化成就列表、任务进度等。

    Args:
        character_id: 角色 ID

    Returns:
        初始化后的角色完整数据字典，结构如下：
        {
            "attributes": {五维属性字典},
            "message_count": 0,
            "daily_stats": {每日任务进度},
            "weekly_stats": {每周任务进度},
            "achievements": [],
            "history": []
        }
    """
    if not character_id:
        character_id = DEFAULT_CHARACTER_ID

    today = date.today().isoformat()
    # 获取当前 ISO 周号（如 "2026-W28"）
    iso_calendar = date.today().isocalendar()
    week_id = f"{iso_calendar[0]}-W{iso_calendar[1]:02d}"

    char_data = {
        # 五维属性，初始均为中性值 50
        "attributes": {key: ATTRIBUTE_INIT_VALUE for key in ATTRIBUTE_KEYS},
        # 累计对话消息数
        "message_count": 0,
        # 每日任务进度统计
        "daily_stats": {
            "date": today,            # 当日日期，用于判断是否需要重置
            "message_count": 0,        # 当日对话数
            "five_star_count": 0,      # 当日 5 星评价数
            "tasks_completed": [],     # 已完成的每日任务 ID
        },
        # 每周任务进度统计
        "weekly_stats": {
            "week": week_id,          # 当前 ISO 周号，用于判断是否需要重置
            "message_count": 0,        # 本周对话数
            "five_star_count": 0,      # 本周 5 星评价数
            "tasks_completed": [],     # 已完成的每周任务 ID
        },
        # 已解锁成就 ID 列表
        "achievements": [],
        # 属性变化历史记录（最近的变化记录）
        "history": [],
    }

    logger.info("初始化角色 %s 属性完成，初始属性值: %d", character_id, ATTRIBUTE_INIT_VALUE)
    return char_data


def _clamp(value: int) -> int:
    """将属性值限制在合法范围 [ATTRIBUTE_MIN, ATTRIBUTE_MAX] 内。

    Args:
        value: 原始属性值

    Returns:
        限制后的属性值
    """
    return max(ATTRIBUTE_MIN, min(ATTRIBUTE_MAX, value))


def _compute_rating_delta(stars: int) -> int:
    """根据评分星级计算属性变化量。

    对应 PRD 2.1 节属性增长逻辑，在对应星级的范围内随机取值，
    增加养成系统的随机性与趣味性。

    Args:
        stars: 评分星级（1-5）

    Returns:
        属性变化量（正数表示增长，负数表示下降，0 表示不变）
    """
    if stars not in RATING_EFFECT:
        logger.warning("无效的评分星级: %s，按 3 星处理", stars)
        stars = 3

    delta_range = RATING_EFFECT[stars]["delta_range"]
    # 在范围内随机取值，random.randint 包含两端
    return random.randint(delta_range[0], delta_range[1])


def _check_condition(actual_value: int, op: str, target_value: int) -> bool:
    """通用条件判断：根据运算符比较实际值与目标值。

    Args:
        actual_value: 实际值
        op: 运算符（>=、>、<=、<、==）
        target_value: 目标值

    Returns:
        是否满足条件
    """
    if op == ">=":
        return actual_value >= target_value
    elif op == ">":
        return actual_value > target_value
    elif op == "<=":
        return actual_value <= target_value
    elif op == "<":
        return actual_value < target_value
    elif op == "==":
        return actual_value == target_value
    return False


def _reset_daily_stats_if_needed(char_data: dict) -> None:
    """若日期已变更，重置每日任务进度。

    Args:
        char_data: 角色完整数据字典（会被原地修改）
    """
    today = date.today().isoformat()
    daily = char_data.get("daily_stats", {})
    if daily.get("date") != today:
        # 日期已变更，重置每日统计
        char_data["daily_stats"] = {
            "date": today,
            "message_count": 0,
            "five_star_count": 0,
            "tasks_completed": [],
        }
        logger.info("每日任务进度已重置（日期变更: %s → %s）", daily.get("date"), today)


def _reset_weekly_stats_if_needed(char_data: dict) -> None:
    """若 ISO 周号已变更，重置每周任务进度。

    Args:
        char_data: 角色完整数据字典（会被原地修改）
    """
    iso_calendar = date.today().isocalendar()
    week_id = f"{iso_calendar[0]}-W{iso_calendar[1]:02d}"
    weekly = char_data.get("weekly_stats", {})
    if weekly.get("week") != week_id:
        # 周号已变更，重置每周统计
        char_data["weekly_stats"] = {
            "week": week_id,
            "message_count": 0,
            "five_star_count": 0,
            "tasks_completed": [],
        }
        logger.info("每周任务进度已重置（周号变更: %s → %s）", weekly.get("week"), week_id)


def update_attributes(character_id: str, rating: dict, message_count: int) -> dict:
    """根据评分更新角色属性。

    对应 PRD 2.1 节属性增长逻辑：
    - 根据各评分维度的星级（1-5）调整对应属性
    - 评分维度与属性的映射关系见 RATING_DIMENSION_MAP
    - 星级越高属性增长越多，星级越低属性下降越多

    同时更新消息计数、每日/每周任务进度，并自动检测任务完成情况。

    Args:
        character_id: 角色 ID
        rating: 评分字典，key 为评分维度（consistency/naturalness/depth/emotion/credibility），
                value 为星级（1-5）。允许部分维度缺失，缺失维度按 3 星处理（属性不变）。
        message_count: 本次对话的消息数（用于累计统计，通常传 1 表示单次对话）

    Returns:
        更新后的角色数据摘要字典，包含：
        - attributes: 更新后的五维属性
        - message_count: 累计消息总数
        - changes: 本次各属性变化量字典
        - level: 当前等级
        - title: 当前称号
        - new_achievements: 本次新解锁的成就列表
    """
    if not character_id:
        character_id = DEFAULT_CHARACTER_ID

    if not isinstance(rating, dict):
        rating = {}

    # 加载角色数据
    char_data = _get_character_data(character_id)
    attributes = char_data["attributes"]

    # 重置过期的每日/每周任务进度
    _reset_daily_stats_if_needed(char_data)
    _reset_weekly_stats_if_needed(char_data)

    # 计算各属性变化量
    changes = {}
    for dimension, attr_key in RATING_DIMENSION_MAP.items():
        # 获取该维度的评分星级，缺失则按 3 星处理（不变化）
        stars = rating.get(dimension, 3)
        # 规范化星级到有效范围
        stars = max(RATING_MIN, min(RATING_MAX, int(stars)))
        # 计算变化量
        delta = _compute_rating_delta(stars)
        # 应用变化并限制范围
        old_value = attributes.get(attr_key, ATTRIBUTE_INIT_VALUE)
        new_value = _clamp(old_value + delta)
        attributes[attr_key] = new_value
        changes[attr_key] = {
            "old": old_value,
            "new": new_value,
            "delta": new_value - old_value,
            "stars": stars,
        }

    # 更新累计消息数
    char_data["message_count"] = char_data.get("message_count", 0) + max(0, int(message_count))

    # 更新每日/每周对话统计
    daily = char_data["daily_stats"]
    weekly = char_data["weekly_stats"]
    daily["message_count"] = daily.get("message_count", 0) + max(0, int(message_count))
    weekly["message_count"] = weekly.get("message_count", 0) + max(0, int(message_count))

    # 统计 5 星评价次数（任一维度获得 5 星即计数一次）
    if any(rating.get(dim, 3) == 5 for dim in RATING_DIMENSION_MAP):
        daily["five_star_count"] = daily.get("five_star_count", 0) + 1
        weekly["five_star_count"] = weekly.get("five_star_count", 0) + 1

    # 记录属性变化历史（保留最近 50 条）
    history_entry = {
        "timestamp": datetime.now().isoformat(),
        "message_count": message_count,
        "rating": rating,
        "changes": {k: v["delta"] for k, v in changes.items()},
    }
    history = char_data.setdefault("history", [])
    history.append(history_entry)
    if len(history) > 50:
        char_data["history"] = history[-50:]

    # 保存数据
    _save_character_data(character_id, char_data)

    # 检查并解锁成就
    new_achievements = check_achievements(character_id)

    # 检查任务完成情况
    _check_tasks_completion(character_id, char_data)

    # 计算等级与称号
    level = get_level(attributes)
    title = get_title(level)

    logger.info(
        "角色 %s 属性已更新，累计对话 %d 次，等级 %d（%s），新解锁成就 %d 个",
        character_id, char_data["message_count"], level, title, len(new_achievements),
    )

    return {
        "attributes": attributes,
        "message_count": char_data["message_count"],
        "changes": changes,
        "level": level,
        "title": title,
        "new_achievements": new_achievements,
    }


def get_attributes(character_id: str) -> dict:
    """获取角色当前属性。

    Args:
        character_id: 角色 ID

    Returns:
        角色属性摘要字典，包含：
        - character_id: 角色 ID
        - attributes: 五维属性字典
        - attribute_names: 属性中文名映射
        - message_count: 累计消息数
        - level: 当前等级
        - title: 当前称号
        - achievements: 已解锁成就列表
        - daily_stats: 每日任务进度
        - weekly_stats: 每周任务进度
    """
    if not character_id:
        character_id = DEFAULT_CHARACTER_ID

    char_data = _get_character_data(character_id)

    # 重置过期任务进度（保证返回的是最新状态）
    _reset_daily_stats_if_needed(char_data)
    _reset_weekly_stats_if_needed(char_data)
    _save_character_data(character_id, char_data)

    attributes = char_data["attributes"]
    level = get_level(attributes)
    title = get_title(level)

    # 构建已解锁成就的详细信息列表
    unlocked_ids = char_data.get("achievements", [])
    unlocked_achievements = [
        ach for ach in ACHIEVEMENTS if ach["id"] in unlocked_ids
    ]

    return {
        "character_id": character_id,
        "attributes": attributes,
        "attribute_names": ATTRIBUTE_NAMES,
        "message_count": char_data.get("message_count", 0),
        "level": level,
        "title": title,
        "achievements": unlocked_achievements,
        "daily_stats": char_data.get("daily_stats", {}),
        "weekly_stats": char_data.get("weekly_stats", {}),
    }


def check_achievements(character_id: str) -> list:
    """检查并解锁角色成就。

    遍历所有成就定义，根据角色当前属性与消息数判断是否满足解锁条件，
    满足且尚未解锁的成就会被自动解锁。

    对应 PRD 2.1 节：基于属性阈值解锁成就（如好感度>80解锁"知心好友"）

    Args:
        character_id: 角色 ID

    Returns:
        本次新解锁的成就列表，每项为成就定义字典
    """
    if not character_id:
        character_id = DEFAULT_CHARACTER_ID

    char_data = _get_character_data(character_id)
    attributes = char_data["attributes"]
    message_count = char_data.get("message_count", 0)
    unlocked_ids = set(char_data.get("achievements", []))
    new_unlocked = []

    for ach in ACHIEVEMENTS:
        # 已解锁的跳过
        if ach["id"] in unlocked_ids:
            continue

        condition = ach.get("condition", {})
        ach_type = ach.get("type")
        satisfied = False

        if ach_type == "attribute":
            # 单项属性成就
            attr_key = condition.get("attribute")
            op = condition.get("op", ">=")
            target = condition.get("value", 0)
            actual = attributes.get(attr_key, 0)
            satisfied = _check_condition(actual, op, target)

        elif ach_type == "composite":
            # 复合属性成就：所有属性均满足条件
            op = condition.get("all_attributes", ">=")
            target = condition.get("value", 0)
            satisfied = all(
                _check_condition(attributes.get(k, 0), op, target)
                for k in ATTRIBUTE_KEYS
            )

        elif ach_type == "message":
            # 消息数成就
            op = condition.get("message_count", ">=")
            target = condition.get("value", 0)
            satisfied = _check_condition(message_count, op, target)

        if satisfied:
            # 解锁成就
            unlocked_ids.add(ach["id"])
            new_unlocked.append(ach)
            logger.info("角色 %s 解锁成就: %s（%s）", character_id, ach["name"], ach["id"])

    if new_unlocked:
        char_data["achievements"] = list(unlocked_ids)
        _save_character_data(character_id, char_data)

    return new_unlocked


def _check_tasks_completion(character_id: str, char_data: dict) -> list:
    """检查每日/每周任务完成情况。

    任务完成时不直接给予属性奖励（避免与评分增长逻辑冲突），
    仅记录任务完成状态，供前端展示。

    Args:
        character_id: 角色 ID
        char_data: 角色完整数据字典

    Returns:
        本次新完成的任务 ID 列表
    """
    newly_completed = []

    # 检查每日任务
    daily = char_data.get("daily_stats", {})
    daily_completed = set(daily.get("tasks_completed", []))
    for task in DAILY_TASKS:
        if task["id"] in daily_completed:
            continue
        if daily.get("message_count", 0) >= task["target"]:
            daily_completed.add(task["id"])
            newly_completed.append(task["id"])
            logger.info("角色 %s 完成每日任务: %s", character_id, task["name"])
    daily["tasks_completed"] = list(daily_completed)

    # 检查每周任务
    weekly = char_data.get("weekly_stats", {})
    weekly_completed = set(weekly.get("tasks_completed", []))
    for task in WEEKLY_TASKS:
        if task["id"] in weekly_completed:
            continue
        # weekly_chat_30 基于消息数，weekly_rating_high 基于 5 星数
        if task["id"] == "weekly_rating_high":
            current = weekly.get("five_star_count", 0)
        else:
            current = weekly.get("message_count", 0)
        if current >= task["target"]:
            weekly_completed.add(task["id"])
            newly_completed.append(task["id"])
            logger.info("角色 %s 完成每周任务: %s", character_id, task["name"])
    weekly["tasks_completed"] = list(weekly_completed)

    if newly_completed:
        _save_character_data(character_id, char_data)

    return newly_completed


def get_level(attributes: dict) -> int:
    """根据属性计算角色等级。

    等级范围为 1-10，根据五维属性平均值映射：
    - 平均值 0-9   → 等级 1
    - 平均值 10-19  → 等级 2
    - ...
    - 平均值 90-100 → 等级 10

    Args:
        attributes: 五维属性字典

    Returns:
        角色等级（1-10）
    """
    if not attributes:
        return LEVEL_MIN

    # 计算五维属性平均值
    values = [attributes.get(k, ATTRIBUTE_INIT_VALUE) for k in ATTRIBUTE_KEYS]
    avg = sum(values) / len(values)

    # 映射到等级：每 10 分一级，最高 10 级
    level = int(avg // 10) + 1
    # 限制在有效范围内
    level = max(LEVEL_MIN, min(LEVEL_MAX, level))
    return level


def get_title(level: int) -> str:
    """根据等级返回角色称号。

    Args:
        level: 角色等级（1-10）

    Returns:
        对应的称号字符串，若等级超出范围则返回边界称号
    """
    if not isinstance(level, int):
        level = LEVEL_MIN
    # 限制等级在有效范围内
    level = max(LEVEL_MIN, min(LEVEL_MAX, level))
    return LEVEL_TITLES[level - 1]


def get_leaderboard(limit: int = 10) -> list:
    """获取属性排行榜。

    按角色等级（即五维属性平均值）降序排列，返回排名列表。

    Args:
        limit: 返回的最大角色数量，默认 10

    Returns:
        排行榜列表，每项包含：
        - character_id: 角色 ID
        - attributes: 五维属性
        - message_count: 累计消息数
        - level: 等级
        - title: 称号
        - avg_score: 五维属性平均值（用于排序）
    """
    data = _load_data()
    leaderboard = []
    for character_id, char_data in data.items():
        attributes = char_data.get("attributes", {})
        if not attributes:
            continue
        values = [attributes.get(k, 0) for k in ATTRIBUTE_KEYS]
        avg_score = round(sum(values) / len(values), 2)
        level = get_level(attributes)
        leaderboard.append({
            "character_id": character_id,
            "attributes": attributes,
            "message_count": char_data.get("message_count", 0),
            "level": level,
            "title": get_title(level),
            "avg_score": avg_score,
        })

    # 按平均分降序排列
    leaderboard.sort(key=lambda x: x["avg_score"], reverse=True)

    # 限制返回数量
    if limit and limit > 0:
        leaderboard = leaderboard[:limit]
    return leaderboard
