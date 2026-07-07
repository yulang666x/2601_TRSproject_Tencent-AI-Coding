# -*- coding: utf-8 -*-
"""
甄嬛传角色对话系统 - 规则引擎模块单元测试

测试范围：
- 规则匹配（match_rules）
- 冲突解决（resolve_conflicts）
- 回复检查（check_response）
- 规则应用（apply_rules）
- 角色规则查询（get_rules_by_character）

运行方式：
    cd backend
    python -m pytest tests/test_rules_engine.py -v
"""

import os
import sys

# 将 backend 目录加入 sys.path,使测试可以导入被测模块
BACKEND_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)

import pytest

# 导入被测模块
import rules_engine as re_mod
import config


# ============================================================
# 测试夹具
# ============================================================
@pytest.fixture
def sample_context():
    """构造测试用上下文"""
    return {"history": []}


# ============================================================
# 规则匹配测试
# ============================================================
class TestMatchRules:
    """测试 match_rules 函数"""

    def test_应匹配当前角色的语言风格规则(self, sample_context):
        """验证匹配结果包含当前角色的语言风格规则"""
        matched = re_mod.match_rules("你好", "zhenhuan", sample_context)
        # 应包含甄嬛的语言风格规则 R001-01
        rule_ids = [r["rule_id"] for r in matched]
        assert "R001-01" in rule_ids

    def test_华妃应匹配华妃的语言风格规则(self, sample_context):
        """验证华妃匹配到华妃的语言风格规则"""
        matched = re_mod.match_rules("你好", "huafei", sample_context)
        rule_ids = [r["rule_id"] for r in matched]
        assert "R001-02" in rule_ids
        # 不应包含甄嬛的语言风格规则
        assert "R001-01" not in rule_ids

    def test_包含现代科技关键词应触发知识边界规则(self, sample_context):
        """验证消息包含手机等关键词时触发 R002-01 规则"""
        matched = re_mod.match_rules("请用手机发短信", "zhenhuan", sample_context)
        rule_ids = [r["rule_id"] for r in matched]
        assert "R002-01" in rule_ids

    def test_包含未来预测关键词应触发知识边界规则(self, sample_context):
        """验证消息包含未来预测关键词时触发 R002-02 规则"""
        matched = re_mod.match_rules("预测明天会发生什么", "zhenhuan", sample_context)
        rule_ids = [r["rule_id"] for r in matched]
        assert "R002-02" in rule_ids

    def test_包含允许关键词应触发信息级规则(self, sample_context):
        """验证消息包含诗词等允许关键词时触发信息级规则 R002-03"""
        matched = re_mod.match_rules("我们聊聊诗词吧", "zhenhuan", sample_context)
        rule_ids = [r["rule_id"] for r in matched]
        assert "R002-03" in rule_ids

    def test_提及华妃应触发甄嬛的人物关系规则(self, sample_context):
        """验证甄嬛对话中提及华妃触发 R003-01 规则"""
        matched = re_mod.match_rules("华妃又在生事了", "zhenhuan", sample_context)
        rule_ids = [r["rule_id"] for r in matched]
        assert "R003-01" in rule_ids

    def test_提及皇后应触发甄嬛的人物关系规则(self, sample_context):
        """验证甄嬛对话中提及皇后触发 R003-02 规则"""
        matched = re_mod.match_rules("皇后娘娘有何打算", "zhenhuan", sample_context)
        rule_ids = [r["rule_id"] for r in matched]
        assert "R003-02" in rule_ids

    def test_华妃提及皇后应触发华妃的人物关系规则(self, sample_context):
        """验证华妃对话中提及皇后触发 R003-03 规则"""
        matched = re_mod.match_rules("皇后又来管本宫的事", "huafei", sample_context)
        rule_ids = [r["rule_id"] for r in matched]
        assert "R003-03" in rule_ids

    def test_未提及目标角色不应触发人物关系规则(self, sample_context):
        """验证未提及目标角色时不触发人物关系规则"""
        matched = re_mod.match_rules("今天天气真好", "zhenhuan", sample_context)
        rule_ids = [r["rule_id"] for r in matched]
        # 不应包含任何人物关系规则 R003 系列
        for rid in rule_ids:
            assert not rid.startswith("R003")

    def test_空角色 ID 应回退到默认角色(self, sample_context):
        """验证角色 ID 为空时回退到默认角色(甄嬛)"""
        matched = re_mod.match_rules("你好", "", sample_context)
        rule_ids = [r["rule_id"] for r in matched]
        # 应匹配甄嬛的语言风格规则
        assert "R001-01" in rule_ids

    def test_空消息应仍匹配语言风格规则(self, sample_context):
        """验证空消息仍匹配语言风格规则(语言风格规则不依赖消息内容)"""
        matched = re_mod.match_rules("", "zhenhuan", sample_context)
        rule_ids = [r["rule_id"] for r in matched]
        assert "R001-01" in rule_ids

    def test_应返回列表类型(self, sample_context):
        """验证返回值是列表"""
        matched = re_mod.match_rules("你好", "zhenhuan", sample_context)
        assert isinstance(matched, list)


# ============================================================
# 冲突解决测试
# ============================================================
class TestResolveConflicts:
    """测试 resolve_conflicts 函数"""

    def test_空列表应返回空列表(self):
        """验证传入空列表返回空列表"""
        assert re_mod.resolve_conflicts([]) == []

    def test_应去重相同 rule_id 的规则(self):
        """验证相同 rule_id 的规则被去重"""
        rules = [
            {"rule_id": "R001-01", "type": "language", "severity": "high"},
            {"rule_id": "R001-01", "type": "language", "severity": "high"},
            {"rule_id": "R002-01", "type": "knowledge", "severity": "critical"},
        ]
        result = re_mod.resolve_conflicts(rules)
        # 应只剩 2 条
        assert len(result) == 2
        rule_ids = [r["rule_id"] for r in result]
        assert "R001-01" in rule_ids
        assert "R002-01" in rule_ids

    def test_应按规则类型优先级降序排序(self):
        """验证按规则类型优先级降序:language(3) > knowledge(2) > relationship(1)"""
        rules = [
            {"rule_id": "R003-01", "type": "relationship", "severity": "high"},
            {"rule_id": "R001-01", "type": "language", "severity": "high"},
            {"rule_id": "R002-01", "type": "knowledge", "severity": "high"},
        ]
        result = re_mod.resolve_conflicts(rules)
        # 应按优先级降序:language > knowledge > relationship
        assert result[0]["rule_id"] == "R001-01"
        assert result[1]["rule_id"] == "R002-01"
        assert result[2]["rule_id"] == "R003-01"

    def test_同类型规则应按严重程度排序(self):
        """验证同类型规则按严重程度降序排序"""
        rules = [
            {"rule_id": "R-1", "type": "knowledge", "severity": "info"},
            {"rule_id": "R-2", "type": "knowledge", "severity": "critical"},
            {"rule_id": "R-3", "type": "knowledge", "severity": "medium"},
        ]
        result = re_mod.resolve_conflicts(rules)
        # critical > medium > info
        assert result[0]["severity"] == "critical"
        assert result[1]["severity"] == "medium"
        assert result[2]["severity"] == "info"

    def test_None 值规则应被安全处理(self):
        """验证 None 规则列表不会崩溃(传入 None 时返回空)"""
        # 实际业务中不会传入 None,但函数对 None 做了保护
        assert re_mod.resolve_conflicts(None) == []  # type: ignore


# ============================================================
# 规则应用测试
# ============================================================
class TestApplyRules:
    """测试 apply_rules 函数"""

    def test_无规则时应原样返回提示词(self):
        """验证传入空规则列表时,原样返回提示词"""
        prompt = "原始提示词内容"
        result = re_mod.apply_rules(prompt, [])
        assert result == prompt

    def test_应将规则约束追加到提示词末尾(self):
        """验证规则约束被追加到提示词末尾"""
        prompt = "原始提示词"
        rules = [
            {"rule_id": "R001-01", "constraint": "使用本宫自称"},
            {"rule_id": "R002-01", "constraint": "禁止现代科技"},
        ]
        result = re_mod.apply_rules(prompt, rules)
        # 应包含原始提示词
        assert prompt in result
        # 应包含规则约束区块
        assert "【规则约束】" in result
        assert "使用本宫自称" in result
        assert "禁止现代科技" in result

    def test_无 constraint 字段的规则应被跳过(self):
        """验证缺省 constraint 字段的规则被跳过"""
        prompt = "原始提示词"
        rules = [
            {"rule_id": "R-1"},  # 缺省 constraint
            {"rule_id": "R-2", "constraint": "有效约束"},
        ]
        result = re_mod.apply_rules(prompt, rules)
        # 应只包含有效约束
        assert "有效约束" in result


# ============================================================
# 回复检查测试
# ============================================================
class TestCheckResponse:
    """测试 check_response 函数"""

    def test_正确自称的回复应通过检查(self):
        """验证使用正确自称的回复通过检查"""
        # 甄嬛应使用"本宫"
        response = "本宫近来安好,谢皇上挂念。今日天气晴朗。"
        result = re_mod.check_response(response, "zhenhuan")
        assert result["passed"] is True
        assert len(result["violations"]) == 0

    def test_错误自称的回复应未通过检查(self):
        """验证使用错误自称的回复未通过检查"""
        # 甄嬛应使用"本宫",但回复中用了"朕"
        response = "朕近来安好,谢皇上挂念。今日天气晴朗。"
        result = re_mod.check_response(response, "zhenhuan")
        assert result["passed"] is False
        # 应有语言风格违规
        lang_violations = [v for v in result["violations"] if v["type"] == "language"]
        assert len(lang_violations) > 0

    def test_包含现代科技关键词的回复应未通过检查(self):
        """验证回复包含手机等关键词时未通过知识边界检查"""
        response = "本宫近日用手机查阅了不少典籍。"
        result = re_mod.check_response(response, "zhenhuan")
        assert result["passed"] is False
        # 应有知识边界违规
        knowledge_violations = [v for v in result["violations"] if v["type"] == "knowledge"]
        assert len(knowledge_violations) > 0
        # 应给出修正建议
        assert len(result["suggestions"]) > 0

    def test_包含未来预测关键词的回复应未通过检查(self):
        """验证回复包含未来预测关键词时未通过检查"""
        response = "本宫预测明日会下雨,你以后会更好的。"
        result = re_mod.check_response(response, "zhenhuan")
        assert result["passed"] is False

    def test_短回复不应检查自称(self):
        """验证长度小于 10 的回复不检查自称(避免误判)"""
        # 短回复"好"虽然不含"本宫",但不应被判定违规
        result = re_mod.check_response("好", "zhenhuan")
        assert result["passed"] is True

    def test_空角色 ID 应回退到默认角色(self):
        """验证角色 ID 为空时回退到默认角色(甄嬛)"""
        response = "本宫近来安好,谢皇上挂念。今日天气晴朗。"
        result = re_mod.check_response(response, "")
        # 应使用甄嬛的检查规则,返回通过
        assert result["passed"] is True

    def test_空回复应通过检查(self):
        """验证空回复通过检查(不触发任何违规)"""
        result = re_mod.check_response("", "zhenhuan")
        assert result["passed"] is True
        assert len(result["violations"]) == 0

    def test_应返回 violations 与 suggestions 字段(self):
        """验证返回结果包含必要字段"""
        result = re_mod.check_response("本宫近来安好。", "zhenhuan")
        assert "passed" in result
        assert "violations" in result
        assert "suggestions" in result

    def test_皇上自称应为朕(self):
        """验证皇上应使用'朕'自称"""
        # 使用"本宫"应被判违规
        response = "本宫今日心情不错,准备去御花园走走。"
        result = re_mod.check_response(response, "huangshang")
        assert result["passed"] is False

    def test_正确自称的皇上回复应通过(self):
        """验证皇上使用'朕'自称通过检查"""
        response = "朕今日心情不错,准备去御花园走走看看风景。"
        result = re_mod.check_response(response, "huangshang")
        assert result["passed"] is True


# ============================================================
# 角色规则查询测试
# ============================================================
class TestGetRulesByCharacter:
    """测试 get_rules_by_character 函数"""

    def test_应返回指定角色的语言风格规则(self):
        """验证返回结果包含角色对应的语言风格规则"""
        rules = re_mod.get_rules_by_character("zhenhuan")
        rule_ids = [r["rule_id"] for r in rules]
        assert "R001-01" in rule_ids

    def test_应包含所有知识边界规则(self):
        """验证返回结果包含所有知识边界规则(适用所有角色)"""
        rules = re_mod.get_rules_by_character("zhenhuan")
        rule_ids = [r["rule_id"] for r in rules]
        # 知识边界规则应全部存在
        assert "R002-01" in rule_ids
        assert "R002-02" in rule_ids
        assert "R002-03" in rule_ids

    def test_不应包含其他角色的语言风格规则(self):
        """验证返回结果不包含其他角色的语言风格规则"""
        rules = re_mod.get_rules_by_character("zhenhuan")
        rule_ids = [r["rule_id"] for r in rules]
        # 不应包含华妃的语言风格规则
        assert "R001-02" not in rule_ids

    def test_空角色 ID 应回退到默认角色(self):
        """验证角色 ID 为空时回退到默认角色(甄嬛)"""
        rules = re_mod.get_rules_by_character("")
        rule_ids = [r["rule_id"] for r in rules]
        assert "R001-01" in rule_ids


# ============================================================
# 辅助函数测试
# ============================================================
class TestContainsAny:
    """测试 _contains_any 辅助函数"""

    def test_包含关键词应返回 True(self):
        """验证文本包含任一关键词时返回 True"""
        assert re_mod._contains_any("你好世界", ["你好", "再见"]) is True

    def test_不包含关键词应返回 False(self):
        """验证文本不包含任何关键词时返回 False"""
        assert re_mod._contains_any("你好世界", ["再见", "晚安"]) is False

    def test_空关键词列表应返回 False(self):
        """验证空关键词列表返回 False"""
        assert re_mod._contains_any("你好", []) is False
