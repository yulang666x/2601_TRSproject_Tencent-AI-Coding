#!/bin/bash

# 甄嬛传角色对话系统 - WSL后端服务安装脚本

echo "========================================="
echo "  甄嬛传角色对话系统 - 后端服务安装"
echo "========================================="
echo ""

# 检查是否在WSL中
if ! grep -qi microsoft /proc/version; then
    echo "错误: 此脚本必须在WSL Ubuntu中运行"
    exit 1
fi

# 更新系统
echo "[1/5] 更新系统包..."
sudo apt update && sudo apt upgrade -y

# 安装Python和pip
echo "[2/5] 安装Python环境..."
sudo apt install -y python3 python3-pip python3-venv

# 安装Ollama
echo "[3/5] 安装Ollama..."
curl -fsSL https://ollama.com/install.sh | sh

# 创建Python虚拟环境
echo "[4/5] 创建Python虚拟环境..."
python3 -m venv venv
source venv/bin/activate

# 安装Python依赖
echo "[5/5] 安装Python依赖..."
pip install fastapi uvicorn llama-cpp-python

echo ""
echo "========================================="
echo "  安装完成!"
echo "========================================="
echo ""
echo "下一步操作:"
echo "1. 下载模型: ollama pull qwen2.5:7b"
echo "2. 启动服务: ./start.sh"
echo ""
