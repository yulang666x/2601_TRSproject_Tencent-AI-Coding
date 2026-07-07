# -*- coding: utf-8 -*-
"""
甄嬛传角色对话系统 - 提示词工程模块单元测试

测试范围：
- 系统级提示词生成（build_system_prompt）
- 场景检测（detect_scene）
- 提示词组装（assemble_prompt）
- 场景级提示词（build_scene_prompt）
- 用户级提示词（build_user_prompt）

运行方式：
    cd backend
    python -m pytest tests/test_prompt_engineering.py -v
"""

import os
import sys

# 将 backend 目录加入 sys.path,使测试可以导入被测模块
BACKEND_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)

import pytest

# 导入被测模块
import prompt_engineering as pe
import config
import characters_config


# ============================================================
# 测试夹具：常用测试数据
# ============================================================
@pytest.fixture
def sample_user_profile():
    """构造测试用用户画像"""
    return {
        "proficiency": "熟练",
        "style_preference": "详细",
        "history_topics": ["诗词", "宫廷礼仪"],
        "emotion_tendency": "好奇",
    }


@pytest.fixture
def sample_context(sample_user_profile):
    """构造测试用上下文(含用户画像)"""
    return {
        "user_profile": sample_user_profile,
        "history": [],
    }


# ============================================================
# 系统级提示词生成测试
# ============================================================
class TestBuildSystemPrompt:
    """测试 build_system_prompt 函数"""

    def test_应返回非空字符串(self):
        """验证系统能为默认角色生成非空提示词"""
        prompt = pe.build_system_prompt("zhenhuan")
        assert isinstance(prompt, str)
        assert len(prompt) > 0

    def test_应包含角色名称(self):
        """验证提示词中包含角色名称"""
        prompt = pe.build_system_prompt("huafei")
        # 系统提示词中应包含"华妃"
        assert "华妃" in prompt

    def test_应包含角色详细属性区块(self):
        """验证提示词包含【角色详细属性】区块"""
        prompt = pe.build_system_prompt("zhenhuan")
        assert "【角色详细属性】" in prompt

    def test_应包含性格特征评分(self):
        """验证提示词包含性格特征评分"""
        prompt = pe.build_system_prompt("zhenhuan")
        # 甄嬛的性格特征应包含"聪慧"
        assert "聪慧" in prompt

    def test_应包含不可变约束区块(self):
        """验证提示词包含【不可变约束】区块"""
        prompt = pe.build_system_prompt("zhenhuan")
        assert "【不可变约束】" in prompt
        # 应包含历史背景约束
        assert "清代宫廷" in prompt

    def test_应包含回复长度约束(self):
        """验证提示词包含回复长度约束"""
        prompt = pe.build_system_prompt("zhenhuan")
        # 应包含默认长度范围
        assert str(config.DEFAULT_MIN_LENGTH) in prompt
        assert str(config.DEFAULT_MAX_LENGTH) in prompt

    def test_不同角色应生成不同提示词(self):
        """验证不同角色生成的提示词不同"""
        zhenhuan_prompt = pe.build_system_prompt("zhenhuan")
        huafei_prompt = pe.build_system_prompt("huafei")
        assert zhenhuan_prompt != huafei_prompt

    def test_未知角色应回退到默认角色(self):
        """验证传入不存在的角色 ID 时,应回退到默认角色(甄嬛)"""
        prompt = pe.build_system_prompt("non-existent-character")
        default_prompt = pe.build_system_prompt(config.DEFAULT_ROLE)
        # 两者应相同(config.get_character 在角色不存在时返回默认角色)
        assert prompt == default_prompt

    def test_应包含语言风格信息(self):
        """验证提示词包含语言风格信息"""
        prompt = pe.build_system_prompt("zhenhuan")
        # 甄嬛的语言风格"文言为主"应出现
        assert "文言为主" in prompt

    def test_应包含知识领域信息(self):
        """验证提示词包含知识领域信息"""
        prompt = pe.build_system_prompt("zhenhuan")
        # 甄嬛的知识领域应被引用
        assert "诗词" in prompt or "医术" in prompt


# ============================================================
# 场景级提示词测试
# ============================================================
class TestBuildScenePrompt:
    """测试 build_scene_prompt 函数"""

    def test_应返回包含场景信息的字符串(self):
        """验证场景级提示词正常生成"""
        prompt = pe.build_scene_prompt("日常", "平静", "宫廷生活", "中等")
        assert isinstance(prompt, str)
        assert "【当前对话情境】" in prompt
        assert "日常" in prompt
        assert "平静" in prompt
        assert "宫廷生活" in prompt
        assert "中等" in prompt

    def test_非法场景类型应回退到默认值(self):
        """验证非法场景类型回退到 DEFAULT_SCENE_TYPE"""
        prompt = pe.build_scene_prompt("不存在的场景", "平静", "话题", "中等")
        assert pe.DEFAULT_SCENE_TYPE in prompt

    def test_非法情感状态应回退到默认值(self):
        """验证非法情感状态回退到 DEFAULT_EMOTION"""
        prompt = pe.build_scene_prompt("日常", "不存在情感", "话题", "中等")
        assert pe.DEFAULT_EMOTION in prompt

    def test_非法互动深度应回退到默认值(self):
        """验证非法互动深度回退到 DEFAULT_DEPTH"""
        prompt = pe.build_scene_prompt("日常", "平静", "话题", "不存在的深度")
        assert pe.DEFAULT_DEPTH in prompt

    def test_空话题应回退到默认宫廷日常(self):
        """验证空话题回退到'宫廷日常'"""
        prompt = pe.build_scene_prompt("日常", "平静", "", "中等")
        assert "宫廷日常" in prompt


# ============================================================
# 用户级提示词测试
# ============================================================
class TestBuildUserPrompt:
    """测试 build_user_prompt 函数"""

    def test_应返回包含用户画像的字符串(self, sample_user_profile):
        """验证用户级提示词包含用户画像信息"""
        prompt = pe.build_user_prompt(sample_user_profile)
        assert isinstance(prompt, str)
        assert "【用户画像】" in prompt
        assert "熟练" in prompt
        assert "详细" in prompt
        assert "诗词" in prompt

    def test_空用户画像应返回空字符串(self):
        """验证传入空字典应返回空字符串"""
        prompt = pe.build_user_prompt({})
        assert prompt == ""

    def test_None_用户画像应返回空字符串(self):
        """验证传入 None 应返回空字符串"""
        prompt = pe.build_user_prompt(None)  # type: ignore
        assert prompt == ""

    def test_缺失字段的用户画像应使用默认值(self):
        """验证字段缺失时使用默认值,而非抛出异常"""
        prompt = pe.build_user_prompt({"proficiency": "新手"})
        assert "新手" in prompt
        # 缺失字段应使用默认值
        assert "暂无记录" in prompt


# ============================================================
# 场景检测测试
# ============================================================
class TestDetectScene:
    """测试 detect_scene 函数"""

    def test_应返回包含必要字段的字典(self):
        """验证返回结果包含所有必要字段"""
        result = pe.detect_scene("你好,今日天气如何?")
        assert "scene_type" in result
        assert "emotion" in result
        assert "topic" in result
        assert "depth" in result

    def test_日常消息应检测为日常场景(self):
        """验证日常问候消息被检测为'日常'场景"""
        result = pe.detect_scene("你好,近来可好?")
        assert result["scene_type"] == "日常"

    def test_争斗相关消息应检测为宫廷争斗场景(self):
        """验证包含争斗关键词的消息被检测为'宫廷争斗'场景"""
        result = pe.detect_scene("听说华妃又在争宠,妃子们宫斗不断")
        assert result["scene_type"] == "宫廷争斗"

    def test_情感消息应检测为情感交流场景(self):
        """验证包含情感关键词的消息被检测为'情感交流'场景"""
        result = pe.detect_scene("我很想念你,每天都在思念")
        assert result["scene_type"] == "情感交流"

    def test_权谋消息应检测为权谋商讨场景(self):
        """验证包含权谋关键词的消息被检测为'权谋商讨'场景"""
        result = pe.detect_scene("我们要想个计策对付他们,好好谋划一下")
        assert result["scene_type"] == "权谋商讨"

    def test_喜悦情感应被检测(self):
        """验证包含喜悦关键词的消息被检测为'喜悦'情感"""
        result = pe.detect_scene("今天我很开心,非常高兴")
        assert result["emotion"] == "喜悦"

    def test_悲伤情感应被检测(self):
        """验证包含悲伤关键词的消息被检测为'悲伤'情感"""
        result = pe.detect_scene("我很伤心,想念过去的日子")
        assert result["emotion"] == "悲伤"

    def test_短消息应判定为浅层深度(self):
        """验证短消息被判定为'浅层'互动深度"""
        result = pe.detect_scene("你好")
        assert result["depth"] == "浅层"

    def test_中长消息应判定为中等深度(self):
        """验证中等长度消息被判定为'中等'互动深度"""
        # 长度在 10-50 之间
        result = pe.detect_scene("今天天气不错,我想去御花园走走。")
        assert result["depth"] == "中等"

    def test_长消息应判定为深度(self):
        """验证长消息被判定为'深度'互动深度"""
        # 长度大于等于 50
        long_message = "今日皇上召见本宫入宫,提及近来后宫事务繁忙,需要多加留意各方动向。" * 2
        result = pe.detect_scene(long_message)
        assert result["depth"] == "深度"

    def test_空消息应使用默认场景(self):
        """验证空消息回退到默认场景"""
        result = pe.detect_scene("")
        assert result["scene_type"] == pe.DEFAULT_SCENE_TYPE
        assert result["emotion"] == pe.DEFAULT_EMOTION

    def test_话题应基于消息内容提取(self):
        """验证话题字段为消息前若干字符的截取"""
        message = "今日皇上召集众人商议国事"
        result = pe.detect_scene(message)
        # 话题应包含消息前缀
        assert "今日皇上" in result["topic"]


# ============================================================
# 提示词组装测试
# ============================================================
class TestAssemblePrompt:
    """测试 assemble_prompt 函数"""

    def test_应返回非空完整提示词(self, sample_context):
        """验证组装后的提示词非空"""
        prompt = pe.assemble_prompt("zhenhuan", "你好,甄嬛", sample_context)
        assert isinstance(prompt, str)
        assert len(prompt) > 0

    def test_应包含系统级提示词区块(self, sample_context):
        """验证组装后的提示词包含系统级提示词"""
        prompt = pe.assemble_prompt("zhenhuan", "你好", sample_context)
        # 应包含系统级提示词中的角色名
        assert "甄嬛" in prompt
        # 应包含不可变约束区块
        assert "【不可变约束】" in prompt

    def test_应包含场景级提示词区块(self, sample_context):
        """验证组装后的提示词包含场景级提示词"""
        prompt = pe.assemble_prompt("zhenhuan", "你好", sample_context)
        assert "【当前对话情境】" in prompt

    def test_应包含用户级提示词区块(self, sample_context):
        """验证组装后的提示词包含用户级提示词"""
        prompt = pe.assemble_prompt("zhenhuan", "你好", sample_context)
        assert "【用户画像】" in prompt

    def test_应包含用户消息区块(self, sample_context):
        """验证组装后的提示词包含用户消息"""
        prompt = pe.assemble_prompt("zhenhuan", "你好,这是测试消息", sample_context)
        assert "【用户消息】" in prompt
        assert "你好,这是测试消息" in prompt

    def test_应包含规则约束区块(self, sample_context):
        """验证组装后的提示词包含规则约束(由 rules_engine 注入)"""
        prompt = pe.assemble_prompt("zhenhuan", "你好", sample_context)
        # 由于匹配到语言风格规则,应有【规则约束】区块
        assert "【规则约束】" in prompt

    def test_使用预设场景应跳过自动检测(self, sample_context):
        """验证 context.scene 优先于自动检测"""
        sample_context["scene"] = {
            "scene_type": "权谋商讨",
            "emotion": "愤怒",
            "topic": "测试预设话题",
            "depth": "深度",
        }
        prompt = pe.assemble_prompt("zhenhuan", "你好", sample_context)
        # 应包含预设场景的字段
        assert "权谋商讨" in prompt
        assert "愤怒" in prompt
        assert "测试预设话题" in prompt
        assert "深度" in prompt

    def test_空角色 ID 应回退到默认角色(self, sample_context):
        """验证角色 ID 为空时回退到默认角色"""
        prompt = pe.assemble_prompt("", "你好", sample_context)
        default_prompt = pe.assemble_prompt(config.DEFAULT_ROLE, "你好", sample_context)
        assert prompt == default_prompt

    def test_空上下文应正常组装(self):
        """验证 context 为空字典时应能正常组装"""
        prompt = pe.assemble_prompt("zhenhuan", "你好", {})
        assert isinstance(prompt, str)
        assert len(prompt) > 0

    def test_包含禁止关键词的消息应触发知识边界规则(self, sample_context):
        """验证消息包含现代科技关键词时,组装的提示词包含禁止规则约束"""
        prompt = pe.assemble_prompt("zhenhuan", "请用手机发短信", sample_context)
        # 应触发知识边界规则 R002-01
        assert "手机" in prompt
        assert "现代科技" in prompt or "禁止提及" in prompt


if __name__ == "__main__":
    # 直接运行时执行所有测试
    pytest.main([__file__, "-v", "--tb=short"])
