﻿# 甄嬛传角色对话系统

基于《甄嬛传》电视剧的虚拟聊天室桌面应用，用户可与剧中角色进行沉浸式对话互动。

## 项目结构

`
├── zhenhuan-desktop/    # 前端Electron应用（主项目）
├── backend/             # 后端服务（Python + Ollama）
├── docs/                # 项目文档
│   ├── PRD/            # 产品需求文档
│   └── guides/         # 环境配置与开发指南
├── tests/               # 测试文件
│   ├── e2e/            # 端到端测试
│   └── unit/           # 单元测试
├── scripts/             # 启动/停止脚本
└── archive/             # 归档文件（临时）
`

## 快速开始

### 环境要求
- Node.js >= 18
- Python >= 3.10
- Ollama（本地AI模型）

### 启动应用

scripts\start-all.bat

### 停止应用

scripts\stop-all.bat

## 技术栈

- 前端: Electron + React + TypeScript + Vite
- 后端: Python + Flask/FastAPI + Ollama
- 数据存储: SQLite + JSON文件
