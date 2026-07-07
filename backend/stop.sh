#!/bin/bash

# 甄嬛传角色对话系统 - Flask 后端服务停止脚本

# 进入脚本所在目录
cd "$(dirname "$0")" || exit 1

SCRIPT_DIR="$(pwd)"
PID_FILE="$SCRIPT_DIR/.flask.pid"

echo "========================================="
echo "  甄嬛传角色对话系统 - 后端服务停止"
echo "========================================="

# 方式一：通过 PID 文件停止服务
if [[ -f "$PID_FILE" ]]; then
    PID=$(cat "$PID_FILE")
    if kill -0 "$PID" 2>/dev/null; then
        echo "[信息] 正在停止服务 (PID: $PID)..."
        kill "$PID"
        # 等待进程退出
        for i in {1..10}; do
            if kill -0 "$PID" 2>/dev/null; then
                sleep 1
            else
                break
            fi
        done
        # 若仍未退出，强制终止
        if kill -0 "$PID" 2>/dev/null; then
            echo "[警告] 服务未响应，强制终止..."
            kill -9 "$PID"
        fi
        rm -f "$PID_FILE"
        echo "========================================="
        echo "  服务已停止"
        echo "========================================="
        exit 0
    else
        echo "[信息] PID $PID 对应的进程已不存在，清理 PID 文件..."
        rm -f "$PID_FILE"
    fi
fi

# 方式二：通过端口号查找进程（兜底机制）
echo "[信息] 尝试通过端口 5000 查找进程..."
PORT_PID=$(lsof -ti:5000 2>/dev/null || fuser 5000/tcp 2>/dev/null | awk '{print $1}')
if [[ -n "$PORT_PID" ]]; then
    echo "[信息] 找到占用端口 5000 的进程: $PORT_PID"
    kill "$PORT_PID"
    sleep 2
    if kill -0 "$PORT_PID" 2>/dev/null; then
        kill -9 "$PORT_PID"
    fi
    echo "========================================="
    echo "  服务已停止"
    echo "========================================="
    exit 0
fi

# 未找到运行中的服务
echo "[信息] 未发现运行中的 Flask 服务"
echo "========================================="
exit 0
