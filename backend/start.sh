#!/bin/bash

# 甄嬛传角色对话系统 - Flask 后端服务启动脚本
#
# 用法：
#   ./start.sh                # 使用默认模型(qwen2.5:7b)启动
#   ./start.sh qwen2.5:3b     # 指定模型启动
#   ./start.sh --help         # 查看帮助

# 进入脚本所在目录
cd "$(dirname "$0")" || exit 1

# 脚本所在目录
SCRIPT_DIR="$(pwd)"

# PID 文件路径（用于 stop.sh 停止服务）
PID_FILE="$SCRIPT_DIR/.flask.pid"
# 日志文件路径
LOG_FILE="$SCRIPT_DIR/flask.log"

# 显示帮助信息
if [[ "$1" == "--help" || "$1" == "-h" ]]; then
    echo "========================================="
    echo "  甄嬛传角色对话系统 - 后端服务启动脚本"
    echo "========================================="
    echo ""
    echo "用法:"
    echo "  ./start.sh                使用默认模型(qwen2.5:7b)启动"
    echo "  ./start.sh <model_name>   指定模型启动"
    echo "  ./start.sh --help         查看帮助"
    echo ""
    echo "示例:"
    echo "  ./start.sh qwen2.5:7b"
    echo "  ./start.sh qwen2.5:3b"
    echo ""
    exit 0
fi

echo "========================================="
echo "  甄嬛传角色对话系统 - 后端服务启动"
echo "========================================="

# 检查是否已存在运行中的服务
if [[ -f "$PID_FILE" ]]; then
    OLD_PID=$(cat "$PID_FILE")
    if kill -0 "$OLD_PID" 2>/dev/null; then
        echo "警告: 检测到服务已在运行 (PID: $OLD_PID)"
        echo "如需重启，请先执行 ./stop.sh"
        exit 1
    else
        # 旧进程已不存在，清理失效的 PID 文件
        rm -f "$PID_FILE"
    fi
fi

# 解析模型参数（若提供则覆盖默认模型）
if [[ -n "$1" ]]; then
    export OLLAMA_MODEL="$1"
    echo "[信息] 使用指定模型: $OLLAMA_MODEL"
else
    echo "[信息] 使用默认模型: qwen2.5:7b"
fi

# 激活 Python 虚拟环境（若存在）
if [[ -d "$SCRIPT_DIR/venv" ]]; then
    echo "[信息] 激活 Python 虚拟环境..."
    source "$SCRIPT_DIR/venv/bin/activate"
fi

# 检查 Python 是否可用
if ! command -v python3 &>/dev/null; then
    echo "错误: 未找到 python3，请先运行 ./install.sh 安装依赖"
    exit 1
fi

# 检查依赖是否已安装
if ! python3 -c "import flask" &>/dev/null; then
    echo "错误: 依赖未安装，请先运行: pip install -r requirements.txt"
    exit 1
fi

echo "[信息] 启动 Flask 服务..."
echo "[信息] 日志文件: $LOG_FILE"
echo "[信息] PID 文件: $PID_FILE"
echo ""

# 后台启动 Flask 服务，并将输出重定向到日志文件
nohup python3 app.py > "$LOG_FILE" 2>&1 &
# 记录进程 PID
echo $! > "$PID_FILE"

# 等待服务启动
sleep 2

# 校验服务是否成功启动
NEW_PID=$(cat "$PID_FILE")
if kill -0 "$NEW_PID" 2>/dev/null; then
    echo "========================================="
    echo "  服务启动成功!"
    echo "========================================="
    echo "PID: $NEW_PID"
    echo "端口: 5000"
    echo "健康检查: http://localhost:5000/health"
    echo "查看日志: tail -f $LOG_FILE"
    echo "停止服务: ./stop.sh"
    echo "========================================="
else
    echo "错误: 服务启动失败，请查看日志文件: $LOG_FILE"
    rm -f "$PID_FILE"
    exit 1
fi
