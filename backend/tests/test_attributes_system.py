# -*- coding: utf-8 -*-
"""
甄嬛传角色对话系统 - 角色属性养成系统单元测试

测试范围：
- 属性初始化（init_attributes）
- 属性更新（update_attributes）
- 成就解锁（check_achievements）
- 等级计算（get_level、get_title）
- 属性查询（get_attributes）

测试策略：
- 使用 monkeypatch 将 DATA_DIR 与 DATA_FILE 重定向到临时目录,
  避免污染真实数据文件
- 每个测试用例使用独立的数据目录,保证测试隔离性

运行方式：
    cd backend
    python -m pytest tests/test_attributes_system.py -v
"""

import os
import sys
import json
import shutil
import tempfile

# 将 backend 目录加入 sys.path,使测试可以导入被测模块
BACKEND_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)

import pytest

# 导入被测模块
import attributes_system as attrs


# ============================================================
# 测试夹具：重定向数据目录到临时目录
# ============================================================
@pytest.fixture
def temp_data_dir(monkeypatch, tmp_path):
    """将 attributes_system 的数据目录重定向到临时目录

    通过 monkeypatch 替换模块级常量 DATA_DIR 与 DATA_FILE,
    使每个测试用例都在独立的临时目录中读写,互不干扰。
    """
    # 临时数据目录
    data_dir = tmp_path / "data"
    data_dir.mkdir()
    data_file = data_dir / "attributes.json"
    # 写入空 JSON 文件作为初始数据
    data_file.write_text("{}", encoding="utf-8")

    # 替换模块级常量
    monkeypatch.setattr(attrs, "DATA_DIR", str(data_dir))
    monkeypatch.setattr(attrs, "DATA_FILE", str(data_file))

    yield str(data_dir)


# ============================================================
# 属性初始化测试
# ============================================================
class TestInitAttributes:
    """测试 init_attributes 函数"""

    def test_应返回包含所有必要字段的字典(self):
        """验证初始化的数据结构完整"""
        char_data = attrs.init_attributes("zhenhuan")
        # 验证关键字段存在
        assert "attributes" in char_data
        assert "message_count" in char_data
        assert "daily_stats" in char_data
        assert "weekly_stats" in char_data
        assert "achievements" in char_data
        assert "history" in char_data

    def test_五维属性应初始化为默认值(self):
        """验证五维属性均初始化为 ATTRIBUTE_INIT_VALUE"""
        char_data = attrs.init_attributes("zhenhuan")
        attributes = char_data["attributes"]
        for key in attrs.ATTRIBUTE_KEYS:
            assert attributes[key] == attrs.ATTRIBUTE_INIT_VALUE

    def test_消息计数应初始化为零(self):
        """验证 message_count 初始为 0"""
        char_data = attrs.init_attributes("zhenhuan")
        assert char_data["message_count"] == 0

    def test_成就列表应初始化为空(self):
        """验证 achievements 初始为空列表"""
        char_data = attrs.init_attributes("zhenhuan")
        assert char_data["achievements"] == []

    def test_历史记录应初始化为空(self):
        """验证 history 初始为空列表"""
        char_data = attrs.init_attributes("zhenhuan")
        assert char_data["history"] == []

    def test_每日统计应初始化为零(self):
        """验证 daily_stats 中消息计数为 0"""
        char_data = attrs.init_attributes("zhenhuan")
        assert char_data["daily_stats"]["message_count"] == 0
        assert char_data["daily_stats"]["five_star_count"] == 0
        assert char_data["daily_stats"]["tasks_completed"] == []

    def test_每周统计应初始化为零(self):
        """验证 weekly_stats 中消息计数为 0"""
        char_data = attrs.init_attributes("zhenhuan")
        assert char_data["weekly_stats"]["message_count"] == 0
        assert char_data["weekly_stats"]["five_star_count"] == 0

    def test_空角色 ID 应回退到默认角色(self):
        """验证角色 ID 为空时回退到默认角色(甄嬛)"""
        char_data = attrs.init_attributes("")
        # 仍能正常初始化
        assert "attributes" in char_data
        assert len(char_data["attributes"]) == 5


# ============================================================
# 属性更新测试
# ============================================================
class TestUpdateAttributes:
    """测试 update_attributes 函数"""

    def test_五星评分应使属性增长(self, temp_data_dir):
        """验证 5 星评分使属性增加"""
        rating = {
            "consistency": 5,
            "naturalness": 5,
            "depth": 5,
            "emotion": 5,
            "credibility": 5,
        }
        result = attrs.update_attributes("zhenhuan", rating, 1)
        changes = result["changes"]
        # 至少有一个属性增加
        positive_deltas = [c["delta"] for c in changes.values() if c["delta"] > 0]
        assert len(positive_deltas) > 0

    def test_一星评分应使属性下降(self, temp_data_dir):
        """验证 1 星评分使属性减少"""
        rating = {
            "consistency": 1,
            "naturalness": 1,
            "depth": 1,
            "emotion": 1,
            "credibility": 1,
        }
        result = attrs.update_attributes("zhenhuan", rating, 1)
        changes = result["changes"]
        # 至少有一个属性下降
        negative_deltas = [c["delta"] for c in changes.values() if c["delta"] < 0]
        assert len(negative_deltas) > 0

    def test_三星评分应使属性不变或微变(self, temp_data_dir):
        """验证 3 星评分使属性变化量为 0"""
        rating = {
            "consistency": 3,
            "naturalness": 3,
            "depth": 3,
            "emotion": 3,
            "credibility": 3,
        }
        result = attrs.update_attributes("zhenhuan", rating, 1)
        changes = result["changes"]
        # 3 星评分变化量应为 0
        for attr_key, change in changes.items():
            assert change["delta"] == 0

    def test_更新后消息计数应累加(self, temp_data_dir):
        """验证 message_count 在每次更新后累加"""
        rating = {"consistency": 4, "naturalness": 4, "depth": 4, "emotion": 4, "credibility": 4}
        # 第一次更新
        result1 = attrs.update_attributes("zhenhuan", rating, 1)
        assert result1["message_count"] == 1
        # 第二次更新
        result2 = attrs.update_attributes("zhenhuan", rating, 1)
        assert result2["message_count"] == 2

    def test_更新后应返回等级与称号(self, temp_data_dir):
        """验证返回结果包含 level 与 title"""
        rating = {"consistency": 4, "naturalness": 4, "depth": 4, "emotion": 4, "credibility": 4}
        result = attrs.update_attributes("zhenhuan", rating, 1)
        assert "level" in result
        assert "title" in result
        assert isinstance(result["level"], int)
        assert isinstance(result["title"], str)

    def test_部分维度缺失应按三星处理(self, temp_data_dir):
        """验证缺失维度按 3 星处理(不变化)"""
        rating = {"consistency": 5}  # 仅一致性维度
        result = attrs.update_attributes("zhenhuan", rating, 1)
        # loyalty(consistency 对应)应增加
        assert result["changes"]["loyalty"]["delta"] > 0
        # 其他维度变化量应为 0
        assert result["changes"]["intimacy"]["delta"] == 0
        assert result["changes"]["wisdom"]["delta"] == 0

    def test_五星评分应累计五星次数(self, temp_data_dir):
        """验证任一维度 5 星都会使 daily/weekly five_star_count 累加"""
        rating = {"consistency": 5, "naturalness": 3, "depth": 3, "emotion": 3, "credibility": 3}
        attrs.update_attributes("zhenhuan", rating, 1)
        # 加载角色数据验证统计
        char_data = attrs._get_character_data("zhenhuan")
        assert char_data["daily_stats"]["five_star_count"] == 1
        assert char_data["weekly_stats"]["five_star_count"] == 1

    def test_应将变化记录到历史(self, temp_data_dir):
        """验证属性变化被记录到 history 列表"""
        rating = {"consistency": 5}
        attrs.update_attributes("zhenhuan", rating, 1)
        char_data = attrs._get_character_data("zhenhuan")
        # 应有 1 条历史记录
        assert len(char_data["history"]) == 1
        # 历史记录应包含必要字段
        entry = char_data["history"][0]
        assert "timestamp" in entry
        assert "changes" in entry

    def test_空角色 ID 应回退到默认角色(self, temp_data_dir):
        """验证角色 ID 为空时回退到默认角色"""
        rating = {"consistency": 5}
        result = attrs.update_attributes("", rating, 1)
        assert result["message_count"] == 1


# ============================================================
# 成就解锁测试
# ============================================================
class TestCheckAchievements:
    """测试 check_achievements 函数"""

    def test_新角色不应有已解锁成就(self, temp_data_dir):
        """验证新角色无任何已解锁成就"""
        attrs.init_attributes("zhenhuan")
        new_achievements = attrs.check_achievements("zhenhuan")
        # 新角色所有属性为 50,不满足 80 阈值成就,但满足消息数成就可能未达
        # 由于 message_count 为 0,first_conversation 不会解锁
        for ach in new_achievements:
            assert ach["id"] != "first_conversation"

    def test_达到属性阈值应解锁对应成就(self, temp_data_dir):
        """验证属性达到 80 时解锁单项属性成就"""
        # 先初始化角色
        attrs.init_attributes("zhenhuan")
        # 手动将 loyalty 提升到 80 以上
        char_data = attrs._get_character_data("zhenhuan")
        char_data["attributes"]["loyalty"] = 85
        attrs._save_character_data("zhenhuan", char_data)

        # 检查成就
        new_achievements = attrs.check_achievements("zhenhuan")
        # 应解锁 loyal_subject(忠诚度 80+)
        unlocked_ids = [a["id"] for a in new_achievements]
        assert "loyal_subject" in unlocked_ids

    def test_已完成首次对话应解锁初次相遇成就(self, temp_data_dir):
        """验证消息数达到 1 时解锁 first_conversation 成就"""
        attrs.init_attributes("zhenhuan")
        # 手动设置 message_count 为 1
        char_data = attrs._get_character_data("zhenhuan")
        char_data["message_count"] = 1
        attrs._save_character_data("zhenhuan", char_data)

        new_achievements = attrs.check_achievements("zhenhuan")
        unlocked_ids = [a["id"] for a in new_achievements]
        assert "first_conversation" in unlocked_ids

    def test_已解锁成就不应重复解锁(self, temp_data_dir):
        """验证已解锁成就不会被重复解锁"""
        attrs.init_attributes("zhenhuan")
        # 首次解锁
        char_data = attrs._get_character_data("zhenhuan")
        char_data["attributes"]["loyalty"] = 85
        attrs._save_character_data("zhenhuan", char_data)
        first_unlocked = attrs.check_achievements("zhenhuan")
        assert len(first_unlocked) > 0

        # 再次检查,不应有新的解锁
        second_unlocked = attrs.check_achievements("zhenhuan")
        assert len(second_unlocked) == 0

    def test_所有属性达 80 应解锁莫逆之交成就(self, temp_data_dir):
        """验证所有属性均达 80 时解锁 soulmate 成就"""
        attrs.init_attributes("zhenhuan")
        char_data = attrs._get_character_data("zhenhuan")
        for key in attrs.ATTRIBUTE_KEYS:
            char_data["attributes"][key] = 85
        attrs._save_character_data("zhenhuan", char_data)

        new_achievements = attrs.check_achievements("zhenhuan")
        unlocked_ids = [a["id"] for a in new_achievements]
        # 应解锁 soulmate(全属性 80+)
        assert "soulmate" in unlocked_ids

    def test_应返回列表类型(self, temp_data_dir):
        """验证返回值为列表"""
        attrs.init_attributes("zhenhuan")
        result = attrs.check_achievements("zhenhuan")
        assert isinstance(result, list)


# ============================================================
# 等级计算测试
# ============================================================
class TestLevelAndTitle:
    """测试 get_level 与 get_title 函数"""

    def test_零属性应返回等级一(self):
        """验证所有属性为 0 时,等级为 1"""
        attributes = {key: 0 for key in attrs.ATTRIBUTE_KEYS}
        level = attrs.get_level(attributes)
        assert level == 1

    def test_满属性应返回最高等级(self):
        """验证所有属性为 100 时,等级为 10"""
        attributes = {key: 100 for key in attrs.ATTRIBUTE_KEYS}
        level = attrs.get_level(attributes)
        assert level == attrs.LEVEL_MAX

    def test_默认属性应返回等级六(self):
        """验证默认属性 50 时,等级为 6(50/10+1)"""
        attributes = {key: 50 for key in attrs.ATTRIBUTE_KEYS}
        level = attrs.get_level(attributes)
        assert level == 6

    def test_等级应在 1 到 10 之间(self):
        """验证等级始终在 [1, 10] 范围内"""
        # 测试多种属性组合
        for value in [0, 10, 30, 50, 70, 90, 100]:
            attributes = {key: value for key in attrs.ATTRIBUTE_KEYS}
            level = attrs.get_level(attributes)
            assert attrs.LEVEL_MIN <= level <= attrs.LEVEL_MAX

    def test_空属性字典应返回最低等级(self):
        """验证空属性字典返回等级 1"""
        level = attrs.get_level({})
        assert level == attrs.LEVEL_MIN

    def test_应返回对应称号字符串(self):
        """验证 get_title 返回称号字符串"""
        title = attrs.get_title(1)
        assert isinstance(title, str)
        assert title == "初识之人"

    def test_最高等级应返回至交知己称号(self):
        """验证等级 10 返回'至交知己'称号"""
        title = attrs.get_title(10)
        assert title == "至交知己"

    def test_越界等级应被钳制到边界(self):
        """验证超出范围的等级被钳制到边界"""
        # 等级 0 应被钳制为 1
        assert attrs.get_title(0) == attrs.LEVEL_TITLES[0]
        # 等级 11 应被钳制为 10
        assert attrs.get_title(11) == attrs.LEVEL_TITLES[-1]

    def test_非整数等级应回退到最低等级(self):
        """验证非整数等级回退到等级 1"""
        title = attrs.get_title("invalid")  # type: ignore
        assert title == attrs.LEVEL_TITLES[0]


# ============================================================
# 属性查询测试
# ============================================================
class TestGetAttributes:
    """测试 get_attributes 函数"""

    def test_应返回包含必要字段的字典(self, temp_data_dir):
        """验证返回结果包含所有必要字段"""
        result = attrs.get_attributes("zhenhuan")
        assert "character_id" in result
        assert "attributes" in result
        assert "attribute_names" in result
        assert "message_count" in result
        assert "level" in result
        assert "title" in result
        assert "achievements" in result
        assert "daily_stats" in result
        assert "weekly_stats" in result

    def test_新角色应返回默认属性值(self, temp_data_dir):
        """验证新角色返回所有属性为初始值"""
        result = attrs.get_attributes("zhenhuan")
        for key in attrs.ATTRIBUTE_KEYS:
            assert result["attributes"][key] == attrs.ATTRIBUTE_INIT_VALUE

    def test_应返回正确的角色 ID(self, temp_data_dir):
        """验证返回的 character_id 与传入一致"""
        result = attrs.get_attributes("zhenhuan")
        assert result["character_id"] == "zhenhuan"

    def test_空角色 ID 应回退到默认角色(self, temp_data_dir):
        """验证角色 ID 为空时回退到默认角色"""
        result = attrs.get_attributes("")
        assert result["character_id"] == attrs.DEFAULT_CHARACTER_ID

    def test_应包含属性中文名映射(self, temp_data_dir):
        """验证返回结果包含 attribute_names 中英文映射"""
        result = attrs.get_attributes("zhenhuan")
        assert "loyalty" in result["attribute_names"]
        assert result["attribute_names"]["loyalty"] == "忠诚度"
        assert result["attribute_names"]["wisdom"] == "智慧值"
        assert result["attribute_names"]["favorability"] == "好感度"
        assert result["attribute_names"]["intimacy"] == "亲密度"
        assert result["attribute_names"]["trust"] == "信任度"


# ============================================================
# 数据存储层测试
# ============================================================
class TestDataPersistence:
    """测试数据存储层函数"""

    def test_保存后应能加载(self, temp_data_dir):
        """验证保存的数据能被正确加载"""
        # 初始化并修改属性
        attrs.init_attributes("zhenhuan")
        char_data = attrs._get_character_data("zhenhuan")
        char_data["attributes"]["loyalty"] = 75
        attrs._save_character_data("zhenhuan", char_data)

        # 重新加载并验证
        loaded = attrs._get_character_data("zhenhuan")
        assert loaded["attributes"]["loyalty"] == 75

    def test_钳制函数应限制属性范围(self):
        """验证 _clamp 函数将属性限制在 [0, 100]"""
        assert attrs._clamp(-10) == 0
        assert attrs._clamp(0) == 0
        assert attrs._clamp(50) == 50
        assert attrs._clamp(100) == 100
        assert attrs._clamp(150) == 100

    def test_评分变化量计算应有效(self):
        """验证 _compute_rating_delta 返回合法范围"""
        # 5 星应在 [3, 5] 之间
        for _ in range(20):
            delta = attrs._compute_rating_delta(5)
            assert 3 <= delta <= 5

        # 1 星应在 [-5, -3] 之间
        for _ in range(20):
            delta = attrs._compute_rating_delta(1)
            assert -5 <= delta <= -3

        # 3 星应为 0
        for _ in range(20):
            delta = attrs._compute_rating_delta(3)
            assert delta == 0

    def test_无效星级应按三星处理(self):
        """验证无效星级回退到 3 星(变化量为 0)"""
        delta = attrs._compute_rating_delta(99)
        assert delta == 0

        delta = attrs._compute_rating_delta(0)
        assert delta == 0


# ============================================================
# 条件判断函数测试
# ============================================================
class TestCheckCondition:
    """测试 _check_condition 辅助函数"""

    def test_大于等于运算(self):
        """验证 >= 运算符"""
        assert attrs._check_condition(80, ">=", 80) is True
        assert attrs._check_condition(85, ">=", 80) is True
        assert attrs._check_condition(75, ">=", 80) is False

    def test_大于运算(self):
        """验证 > 运算符"""
        assert attrs._check_condition(85, ">", 80) is True
        assert attrs._check_condition(80, ">", 80) is False

    def test_小于等于运算(self):
        """验证 <= 运算符"""
        assert attrs._check_condition(80, "<=", 80) is True
        assert attrs._check_condition(75, "<=", 80) is True
        assert attrs._check_condition(85, "<=", 80) is False

    def test_小于运算(self):
        """验证 < 运算符"""
        assert attrs._check_condition(75, "<", 80) is True
        assert attrs._check_condition(80, "<", 80) is False

    def test_等于运算(self):
        """验证 == 运算符"""
        assert attrs._check_condition(80, "==", 80) is True
        assert attrs._check_condition(85, "==", 80) is False

    def test_未知运算符应返回 False(self):
        """验证未知运算符返回 False"""
        assert attrs._check_condition(80, "unknown", 80) is False


# ============================================================
# 排行榜测试
# ============================================================
class TestLeaderboard:
    """测试 get_leaderboard 函数"""

    def test_空数据应返回空列表(self, temp_data_dir):
        """验证无任何角色数据时返回空列表"""
        leaderboard = attrs.get_leaderboard()
        assert leaderboard == []

    def test_应按平均分降序排列(self, temp_data_dir):
        """验证排行榜按平均分降序排列"""
        # 创建两个角色,设置不同属性
        for char_id, loyalty_val in [("zhenhuan", 90), ("huafei", 60)]:
            attrs.init_attributes(char_id)
            char_data = attrs._get_character_data(char_id)
            char_data["attributes"]["loyalty"] = loyalty_val
            attrs._save_character_data(char_id, char_data)

        leaderboard = attrs.get_leaderboard()
        assert len(leaderboard) == 2
        # 第一个的平均分应大于等于第二个
        assert leaderboard[0]["avg_score"] >= leaderboard[1]["avg_score"]

    def test_应返回指定数量的角色(self, temp_data_dir):
        """验证 limit 参数限制返回数量"""
        # 创建 3 个角色
        for char_id in ["zhenhuan", "huafei", "niangniang"]:
            attrs.init_attributes(char_id)

        leaderboard = attrs.get_leaderboard(limit=2)
        assert len(leaderboard) == 2

    def test_应包含必要字段(self, temp_data_dir):
        """验证排行榜每项包含必要字段"""
        attrs.init_attributes("zhenhuan")
        leaderboard = attrs.get_leaderboard()
        assert len(leaderboard) > 0
        item = leaderboard[0]
        assert "character_id" in item
        assert "attributes" in item
        assert "message_count" in item
        assert "level" in item
        assert "title" in item
        assert "avg_score" in item


if __name__ == "__main__":
    # 直接运行时执行所有测试
    pytest.main([__file__, "-v", "--tb=short"])
