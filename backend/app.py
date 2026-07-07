# -*- coding: utf-8 -*-
"""
甄嬛传角色对话系统 - Flask 后端服务主程序

提供以下 HTTP 接口：
- GET  /health       健康检查，返回服务状态与 Ollama 连接状态
- POST /chat         聊天接口，接收消息并调用 Ollama 生成回复
- GET  /models       获取本地 Ollama 可用模型列表
- POST /chat/stream  流式聊天接口，支持逐 token 返回
- GET  /characters   获取后端支持的角色列表
- POST /feedback     反馈评分接口，接收消息评分数据
- GET  /attributes/leaderboard           获取角色属性排行榜
- GET  /attributes/<character_id>        获取角色当前属性
- POST /attributes/<character_id>/update 更新角色属性（接收评分数据）
- GET  /attributes/<character_id>/achievements 获取角色成就解锁情况

运行方式：
    python app.py
或通过 start.sh 启动（支持传入模型参数覆盖默认模型）
"""

import os
import json
import logging
from typing import Generator

from flask import Flask, request, jsonify, Response, stream_with_context
from flask_cors import CORS
from pydantic import BaseModel, ValidationError, Field
import ollama

# 导入本地配置与提示词工程模块
import config
import prompt_engineering
import rules_engine
import attributes_system

# ============================================================
# 日志配置
# ============================================================
# 设置日志格式与级别，便于问题排查与运行追踪
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger("zhenhuan-backend")

# ============================================================
# Flask 应用初始化
# ============================================================
app = Flask(__name__)
# 启用 CORS 跨域支持，允许前端 Electron 应用访问
CORS(app)

# 当前使用的模型（可通过环境变量 OLLAMA_MODEL 覆盖默认配置）
# start.sh 启动时可传入模型参数，会设置该环境变量
CURRENT_MODEL = os.environ.get("OLLAMA_MODEL", config.DEFAULT_MODEL)
logger.info("当前使用的模型: %s", CURRENT_MODEL)

# 创建 Ollama 客户端（指向本地 Ollama 服务）
ollama_client = ollama.Client(host=config.OLLAMA_HOST)


# ============================================================
# 请求体数据模型（使用 Pydantic 进行参数校验）
# ============================================================
class ChatRequest(BaseModel):
    """聊天接口请求体模型"""

    # 用户发送的消息内容（必填）
    message: str = Field(..., description="用户发送的消息内容")
    # 角色ID，默认为甄嬛
    role: str = Field(default=config.DEFAULT_ROLE, description="对话角色ID")
    # 温度参数，控制生成多样性，范围 0.0-1.0
    temperature: float = Field(default=0.7, ge=0.0, le=1.0, description="生成温度")
    # 最大生成 token 数
    max_tokens: int = Field(default=512, ge=1, le=8192, description="最大生成token数")


class AttributeUpdateRequest(BaseModel):
    """属性更新接口请求体模型

    用于接收对话评分数据，触发角色属性养成逻辑。
    """

    # 评分维度字典，key 为维度名，value 为星级（1-5）
    rating: dict = Field(
        default_factory=dict,
        description="评分维度字典，支持 consistency/naturalness/depth/emotion/credibility",
    )
    # 本次对话消息数（用于累计统计，默认 1）
    message_count: int = Field(default=1, ge=1, le=1000, description="本次对话消息数")


class FeedbackRequest(BaseModel):
    """反馈评分接口请求体模型

    用于接收前端发送的消息评分数据。
    """

    character: str = Field(..., description="角色ID")
    messageId: str = Field(..., description="消息ID")
    consistencyScore: int = Field(ge=1, le=5, description="角色一致性评分（1-5）")
    accuracyScore: int = Field(ge=1, le=5, description="历史准确性评分（1-5）")
    naturalnessScore: int = Field(ge=1, le=5, description="自然度评分（1-5）")
    emotionScore: int = Field(ge=1, le=5, description="情感表达评分（1-5）")
    overallScore: int = Field(ge=1, le=5, description="总体评分（1-5）")
    comment: str = Field(default="", description="用户评论")


# ============================================================
# 辅助函数
# ============================================================
def build_messages(chat_req: ChatRequest) -> list:
    """根据请求构造发送给 Ollama 的消息列表。

    使用提示词工程模块组装完整提示词（系统级 + 场景级 + 用户级 + 规则约束），
    作为 system 消息发送给 Ollama。

    Args:
        chat_req: 已校验的聊天请求对象

    Returns:
        Ollama chat 接口所需的消息列表
    """
    # 构建上下文信息（可扩展以支持用户画像、历史对话等）
    context = {}
    # 使用提示词工程组装完整提示词
    full_prompt = prompt_engineering.assemble_prompt(
        chat_req.role, chat_req.message, context
    )
    return [
        {"role": "system", "content": full_prompt},
        {"role": "user", "content": chat_req.message},
    ]


def check_ollama_connection() -> bool:
    """检测 Ollama 服务是否可连接。

    Returns:
        True 表示连接正常，False 表示无法连接
    """
    try:
        ollama_client.list()
        return True
    except Exception as e:
        logger.warning("Ollama 连接检测失败: %s", e)
        return False


# ============================================================
# 接口定义
# ============================================================
@app.route("/health", methods=["GET"])
def health() -> Response:
    """健康检查接口

    返回服务状态及 Ollama 连接状态，供前端检测后端可用性。

    Returns:
        JSON 响应，包含 service、ollama、model 字段
    """
    logger.info("收到健康检查请求")
    ollama_ok = check_ollama_connection()
    return jsonify(
        {
            "service": "running",
            "ollama": "connected" if ollama_ok else "disconnected",
            "model": CURRENT_MODEL,
        }
    )


@app.route("/models", methods=["GET"])
def models() -> Response:
    """模型列表接口

    返回本地 Ollama 服务中已安装的模型列表。

    Returns:
        JSON 响应，包含 models 字段（模型列表）
    """
    logger.info("收到模型列表请求")
    try:
        resp = ollama_client.list()
        # 兼容不同版本 ollama 库的返回结构
        raw_models = resp.get("models") if isinstance(resp, dict) else getattr(resp, "models", [])
        model_list = []
        for m in raw_models:
            # 提取模型名称与大小信息，兼容 dict 与对象两种形式
            if isinstance(m, dict):
                name = m.get("name") or m.get("model", "")
                size = m.get("size", 0)
            else:
                name = getattr(m, "name", "") or getattr(m, "model", "")
                size = getattr(m, "size", 0) or 0
            # 大小转换为 MB（Ollama 返回字节数）
            size_mb = round(size / (1024 * 1024), 2) if size else 0.0
            model_list.append({"name": name, "size": size, "size_mb": size_mb})
        logger.info("成功获取模型列表，共 %d 个模型", len(model_list))
        return jsonify({"models": model_list})
    except Exception as e:
        logger.error("获取模型列表失败: %s", e, exc_info=True)
        return jsonify({"error": f"获取模型列表失败: {str(e)}", "models": []}), 500


@app.route("/chat", methods=["POST"])
def chat() -> Response:
    """聊天接口

    接收用户消息、角色、温度、最大token数等参数，调用 Ollama 生成回复。
    使用提示词工程模块组装完整提示词（系统级+场景级+用户级+规则约束），
    并对生成回复进行规则检查，未通过则自动重试（最多重试 2 次）。

    请求体 JSON 字段：
        - message: str      用户消息（必填）
        - role: str          角色ID（默认 zhenhuan）
        - temperature: float 生成温度（默认 0.7）
        - max_tokens: int    最大token数（默认 512）

    Returns:
        JSON 响应，包含以下字段：
        - reply: str         AI 生成的回复内容
        - role: str          角色ID
        - rule_check: dict   规则检查结果（passed 是否通过、violations 违规列表）
    """
    data = request.get_json(silent=True) or {}
    try:
        chat_req = ChatRequest(**data)
    except ValidationError as e:
        logger.warning("请求参数校验失败: %s", e)
        return jsonify({"error": "请求参数校验失败", "details": e.errors()}), 400

    logger.info("收到聊天请求 - 角色: %s, 消息长度: %d", chat_req.role, len(chat_req.message))

    try:
        messages = build_messages(chat_req)
        # 调用 Ollama 并进行规则检查与重试
        # 对应 PRD 3.3.4 节异常处理机制：角色一致性偏差 → 触发规则纠错 → 重新生成
        max_retries = 2
        reply = ""
        check_result = {"passed": True, "violations": [], "suggestions": []}
        for attempt in range(max_retries + 1):
            # 调用 Ollama chat 接口（非流式）
            response = ollama_client.chat(
                model=CURRENT_MODEL,
                messages=messages,
                stream=False,
                options={
                    "temperature": chat_req.temperature,
                    "num_predict": chat_req.max_tokens,
                },
            )
            # 提取回复内容，兼容 dict 与对象两种返回形式
            if isinstance(response, dict):
                reply = response.get("message", {}).get("content", "")
            else:
                reply = response.message.content
            logger.info("Ollama 生成回复成功（第 %d 次），长度: %d", attempt + 1, len(reply))

            # 规则检查：验证回复是否符合角色一致性与知识边界规则
            check_result = rules_engine.check_response(reply, chat_req.role)
            if check_result["passed"]:
                logger.info("回复通过规则检查")
                break

            # 未通过规则检查，准备重试
            logger.warning(
                "回复未通过规则检查（第 %d 次），违规: %s",
                attempt + 1,
                check_result["violations"],
            )
            if attempt < max_retries:
                # 在系统提示中加入修正建议后重试
                suggestions = "；".join(check_result["suggestions"])
                messages = [
                    {
                        "role": "system",
                        "content": messages[0]["content"]
                        + f"\n\n注意：上一次回复存在以下问题，请修正：{suggestions}",
                    },
                    {"role": "user", "content": chat_req.message},
                ]

        return jsonify(
            {
                "reply": reply,
                "role": chat_req.role,
                "rule_check": {
                    "passed": check_result["passed"],
                    "violations": check_result["violations"],
                },
            }
        )
    except Exception as e:
        logger.error("调用 Ollama 聊天失败: %s", e, exc_info=True)
        return jsonify({"error": f"生成回复失败: {str(e)}"}), 500


@app.route("/chat/stream", methods=["POST"])
def chat_stream() -> Response:
    """流式聊天接口

    与 /chat 接口参数一致，但采用流式响应（Server-Sent Events）逐 token 返回，
    适用于前端实现打字机效果，提升交互体验。

    响应格式：每条数据形如 `data: {"token": "..."}\n\n`
    结束时发送 `data: [DONE]\n\n`

    Returns:
        流式 Response，mimetype 为 text/event-stream
    """
    data = request.get_json(silent=True) or {}
    try:
        chat_req = ChatRequest(**data)
    except ValidationError as e:
        logger.warning("流式请求参数校验失败: %s", e)
        return jsonify({"error": "请求参数校验失败", "details": e.errors()}), 400

    logger.info("收到流式聊天请求 - 角色: %s", chat_req.role)

    def generate() -> Generator[str, None, None]:
        """流式生成器：逐 token 输出 Ollama 响应内容"""
        try:
            messages = build_messages(chat_req)
            # 调用 Ollama chat 接口（流式模式）
            stream = ollama_client.chat(
                model=CURRENT_MODEL,
                messages=messages,
                stream=True,
                options={
                    "temperature": chat_req.temperature,
                    "num_predict": chat_req.max_tokens,
                },
            )
            for chunk in stream:
                # 提取每个 chunk 中的 token 内容
                if isinstance(chunk, dict):
                    content = chunk.get("message", {}).get("content", "")
                else:
                    content = getattr(getattr(chunk, "message", None), "content", "")
                if content:
                    # 以 SSE 格式输出 token
                    yield f"data: {json.dumps({'token': content}, ensure_ascii=False)}\n\n"
            # 流结束标志
            yield "data: [DONE]\n\n"
        except Exception as e:
            logger.error("流式生成失败: %s", e, exc_info=True)
            # 错误信息以 SSE 格式返回
            yield f"data: {json.dumps({'error': str(e)}, ensure_ascii=False)}\n\n"

    # 使用 stream_with_context 保持请求上下文
    return Response(stream_with_context(generate()), mimetype="text/event-stream")


# ============================================================
# 角色列表接口（附加，便于前端获取后端支持的角色清单）
# ============================================================
@app.route("/characters", methods=["GET"])
def characters() -> Response:
    """角色列表接口

    返回后端支持的所有角色清单。

    Returns:
        JSON 响应，包含 characters 字段
    """
    logger.info("收到角色列表请求")
    return jsonify({"characters": config.list_characters()})


# ============================================================
# 角色属性养成系统接口（对应 PRD 2.1 节）
# 数据存储使用 JSON 文件（backend/data/attributes.json），不需要数据库
# ============================================================
@app.route("/attributes/leaderboard", methods=["GET"])
def attributes_leaderboard() -> Response:
    """属性排行榜接口

    返回所有角色按属性等级（五维平均值）降序排列的排行榜。
    支持通过 query 参数 limit 限制返回数量，默认 10。

    Returns:
        JSON 响应，包含 leaderboard 字段（排行榜列表）
    """
    logger.info("收到属性排行榜请求")
    try:
        # 解析 limit 参数，默认 10，最大 100
        limit = request.args.get("limit", default=10, type=int)
        limit = max(1, min(100, limit))
        leaderboard = attributes_system.get_leaderboard(limit=limit)
        return jsonify({"leaderboard": leaderboard, "total": len(leaderboard)})
    except Exception as e:
        logger.error("获取属性排行榜失败: %s", e, exc_info=True)
        return jsonify({"error": f"获取排行榜失败: {str(e)}"}), 500


@app.route("/attributes/<character_id>", methods=["GET"])
def get_attributes(character_id: str) -> Response:
    """获取角色属性接口

    返回指定角色的当前属性、等级、称号、成就及任务进度等信息。

    Path Parameters:
        - character_id: 角色 ID（如 zhenhuan、huafei 等）

    Returns:
        JSON 响应，包含角色属性摘要（attributes、level、title、achievements 等）
    """
    logger.info("收到获取角色属性请求 - 角色: %s", character_id)
    try:
        result = attributes_system.get_attributes(character_id)
        return jsonify(result)
    except Exception as e:
        logger.error("获取角色属性失败: %s", e, exc_info=True)
        return jsonify({"error": f"获取角色属性失败: {str(e)}"}), 500


@app.route("/attributes/<character_id>/update", methods=["POST"])
def update_attributes(character_id: str) -> Response:
    """更新角色属性接口

    接收对话评分数据，根据评分星级调整角色五维属性，
    同时更新消息计数、任务进度并检查成就解锁。

    Path Parameters:
        - character_id: 角色 ID

    请求体 JSON 字段：
        - rating: dict         评分维度字典，key 为维度名（consistency/
                               naturalness/depth/emotion/credibility），
                               value 为星级（1-5）
        - message_count: int   本次对话消息数（默认 1）

    Returns:
        JSON 响应，包含更新后的属性、变化量、等级、新解锁成就等
    """
    data = request.get_json(silent=True) or {}
    try:
        update_req = AttributeUpdateRequest(**data)
    except ValidationError as e:
        logger.warning("属性更新请求参数校验失败: %s", e)
        return jsonify({"error": "请求参数校验失败", "details": e.errors()}), 400

    logger.info(
        "收到属性更新请求 - 角色: %s, 评分维度数: %d, 消息数: %d",
        character_id, len(update_req.rating), update_req.message_count,
    )

    try:
        result = attributes_system.update_attributes(
            character_id, update_req.rating, update_req.message_count
        )
        return jsonify(result)
    except Exception as e:
        logger.error("更新角色属性失败: %s", e, exc_info=True)
        return jsonify({"error": f"更新角色属性失败: {str(e)}"}), 500


@app.route("/attributes/<character_id>/achievements", methods=["GET"])
def get_achievements(character_id: str) -> Response:
    """获取角色成就接口

    返回指定角色的成就解锁情况，包括已解锁成就列表、
    全部成就定义及解锁进度。

    Path Parameters:
        - character_id: 角色 ID

    Returns:
        JSON 响应，包含：
        - unlocked: 已解锁的成就列表
        - all: 全部成就定义列表
        - progress: 成就解锁进度（已解锁数/总数）
    """
    logger.info("收到获取角色成就请求 - 角色: %s", character_id)
    try:
        attrs_data = attributes_system.get_attributes(character_id)
        unlocked_ids = set(
            ach["id"] for ach in attrs_data.get("achievements", [])
        )
        # 构建带解锁状态的成就列表
        all_achievements = []
        for ach in attributes_system.ACHIEVEMENTS:
            item = dict(ach)
            item["unlocked"] = ach["id"] in unlocked_ids
            all_achievements.append(item)

        unlocked = [a for a in all_achievements if a["unlocked"]]
        return jsonify({
            "character_id": character_id,
            "unlocked": unlocked,
            "all": all_achievements,
            "progress": {
                "unlocked_count": len(unlocked),
                "total_count": len(all_achievements),
            },
        })
    except Exception as e:
        logger.error("获取角色成就失败: %s", e, exc_info=True)
        return jsonify({"error": f"获取角色成就失败: {str(e)}"}), 500


# ============================================================
# 反馈评分接口
# ============================================================
@app.route("/feedback", methods=["POST"])
def save_feedback() -> Response:
    """反馈评分接口

    接收前端发送的消息评分数据，保存到本地存储。

    请求体 JSON 字段：
        - character: str        角色ID
        - messageId: str        消息ID
        - consistencyScore: int 角色一致性评分（1-5）
        - accuracyScore: int    历史准确性评分（1-5）
        - naturalnessScore: int 自然度评分（1-5）
        - emotionScore: int     情感表达评分（1-5）
        - overallScore: int     总体评分（1-5）
        - comment: str          用户评论

    Returns:
        JSON 响应，包含 success 字段
    """
    data = request.get_json(silent=True) or {}
    try:
        feedback_req = FeedbackRequest(**data)
    except ValidationError as e:
        logger.warning("反馈评分请求参数校验失败: %s", e)
        return jsonify({"error": "请求参数校验失败", "details": e.errors()}), 400

    logger.info(
        "收到反馈评分请求 - 角色: %s, 消息ID: %s, 总体评分: %d",
        feedback_req.character, feedback_req.messageId, feedback_req.overallScore,
    )

    try:
        rating_dict = {
            "consistency": feedback_req.consistencyScore,
            "naturalness": feedback_req.naturalnessScore,
            "depth": feedback_req.accuracyScore,
            "emotion": feedback_req.emotionScore,
            "credibility": feedback_req.overallScore,
        }
        attributes_system.update_attributes(
            feedback_req.character, rating_dict, 1
        )
        return jsonify({"success": True, "message": "反馈评分已保存"})
    except Exception as e:
        logger.error("保存反馈评分失败: %s", e, exc_info=True)
        return jsonify({"error": f"保存反馈评分失败: {str(e)}"}), 500


# ============================================================
# 全局错误处理
# ============================================================
@app.errorhandler(404)
def not_found(error):
    """404 错误处理"""
    logger.warning("请求的资源不存在: %s", request.path)
    return jsonify({"error": "资源不存在", "path": request.path}), 404


@app.errorhandler(500)
def internal_error(error):
    """500 错误处理"""
    logger.error("服务器内部错误: %s", error)
    return jsonify({"error": "服务器内部错误"}), 500


@app.errorhandler(Exception)
def handle_exception(error):
    """未捕获异常的兜底处理"""
    logger.error("未处理的异常: %s", error, exc_info=True)
    return jsonify({"error": "服务器异常", "message": str(error)}), 500


# ============================================================
# 程序入口
# ============================================================
if __name__ == "__main__":
    logger.info("=========================================")
    logger.info("  甄嬛传角色对话系统 - 后端服务启动")
    logger.info("=========================================")
    logger.info("Ollama 地址: %s", config.OLLAMA_HOST)
    logger.info("使用模型: %s", CURRENT_MODEL)
    logger.info("监听端口: %d", config.PORT)
    logger.info("=========================================")
    # 启动 Flask 服务
    app.run(
        host=config.HOST,
        port=config.PORT,
        debug=config.DEBUG,
    )
