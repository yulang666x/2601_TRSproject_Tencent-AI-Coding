# 甄嬛传角色对话系统 - WSL开发环境优化方案

**文档版本**：v1.0
**创建日期**：2026-01-30
**适用环境**：Windows + WSL (Ubuntu)

---

## 📋 目录

1. [WSL环境优势分析](#wsl环境优势分析)
2. [开发环境配置](#开发环境配置)
3. [AI模型推理优化](#ai模型推理优化)
4. [开发工作流优化](#开发工作流优化)
5. [WSL与Windows文件共享](#wsl与windows文件共享)
6. [混合开发模式](#混合开发模式)

---

## WSL环境优势分析

### 🎯 为什么使用WSL开发此项目

#### 优势1：Linux原生环境
- **包管理器**：apt/dnf等，比Windows的包管理更方便
- **编译工具**：gcc、cmake、make等工具链完善
- **Python环境**：Linux下Python包管理更简单
- **性能优势**：部分操作在Linux下更快

#### 优势2：AI推理更优
- **llama.cpp编译**：Linux下编译更简单，性能更好
- **GPU支持**：Linux下CUDA支持更稳定
- **依赖管理**：Python包依赖更易解决

#### 优势3：开发工具完善
- **Shell工具**：Linux的grep、sed、awk等更强大
- **版本管理**：Git、SSH等工具更完善
- **Docker支持**：WSL2支持Docker容器

#### 优势4：前后端分离
```
推荐架构：
- 前端开发：Windows（Electron + React）
  - 利用Windows的图形界面调试
  - 使用Windows的编辑器（VS Code）
  
- 后端/AI开发：WSL Ubuntu
  - 利用Linux的包管理和工具
  - 更好的AI推理性能
  - 便于部署测试
```

---

## 开发环境配置

### 第一步：配置WSL环境（预计30分钟）

#### 1.1 检查WSL版本
```bash
# 在Windows PowerShell中执行
wsl --list --verbose

# 查看WSL版本和分发的Ubuntu版本
```

#### 1.2 更新Ubuntu系统
```bash
# 在WSL Ubuntu中执行
sudo apt update && sudo apt upgrade -y

# 安装基础开发工具
sudo apt install -y build-essential git curl wget vim
```

#### 1.3 配置Python环境
```bash
# 安装Python和pip
sudo apt install -y python3 python3-pip python3-venv

# 创建虚拟环境（推荐）
python3 -m venv ~/venv/zhenhuan-env
source ~/venv/zhenhuan-env/bin/activate

# 升级pip
pip install --upgrade pip
```

#### 1.4 安装Node.js（WSL中）
```bash
# 使用nvm安装Node.js（推荐）
curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.39.0/install.sh | bash
source ~/.bashrc

# 安装Node.js 18
nvm install 18
nvm use 18

# 验证安装
node --version
npm --version
```

---

## AI模型推理优化

### 方案一：WSL中部署AI推理服务（推荐）

#### 架构设计
```
┌─────────────────┐
│   Windows      │
│   Electron     │
│   (前端)       │
└──────┬──────────┘
       │ IPC/HTTP
       ▼
┌─────────────────┐
│   WSL Ubuntu   │
│   llama.cpp    │
│   (AI推理服务) │
└──────┬──────────┘
       │
       ▼
   模型文件（共享访问）
```

#### 实现步骤

##### Step 1: 编译llama.cpp（WSL中）
```bash
# 进入项目目录
cd ~/projects/zhenhuan-chat-system

# 克隆llama.cpp
git clone https://github.com/ggerganov/llama.cpp.git
cd llama.cpp

# 编译（启用CUDA如果可用）
cmake -B build \
  -DLLAMA_CUBLAS=ON \
  -DCMAKE_CUDA_ARCHITECTURES="native" \
  -DLLAMA_NATIVE=OFF

cmake --build build --config Release

# 验证编译
./build/bin/llama-cli --help
```

##### Step 2: 创建推理服务
```python
# src/main/ai/server.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import subprocess
import json
from typing import Optional

app = FastAPI()

# 允许跨域（Electron会调用）
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class GenerationRequest(BaseModel):
    prompt: str
    model_path: str
    max_tokens: Optional[int] = 200
    temperature: Optional[float] = 0.7
    top_k: Optional[int] = 40

class GenerationResponse(BaseModel):
    response: str
    tokens_generated: int
    generation_time: float

@app.post("/generate", response_model=GenerationResponse)
async def generate(request: GenerationRequest):
    """
    AI生成接口
    Electron通过HTTP调用此接口
    """
    import time
    start_time = time.time()
    
    # 调用llama.cpp
    cmd = [
        "./llama.cpp/build/bin/main",
        "-m", request.model_path,
        "-p", request.prompt,
        "-n", str(request.max_tokens),
        "--temp", str(request.temperature),
        "--top-k", str(request.top_k),
    ]
    
    result = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        timeout=60
    )
    
    if result.returncode != 0:
        raise HTTPException(status_code=500, detail="AI推理失败")
    
    generation_time = time.time() - start_time
    
    return GenerationResponse(
        response=result.stdout.strip(),
        tokens_generated=len(result.stdout),
        generation_time=generation_time
    )

@app.get("/health")
def health():
    """健康检查接口"""
    return {"status": "healthy", "model_loaded": True}

if __name__ == "__main__":
    import uvicorn
    # 监听本地端口，仅WSL内部访问
    uvicorn.run(app, host="127.0.0.1", port=8000, log_level="info")
```

##### Step 3: Electron中调用WSL服务
```typescript
// src/main/ai/wslClient.ts
import axios from 'axios';
import { exec } from 'child_process';
import * as util from 'util';

const execAsync = util.promisify(exec);

export interface WSLConfig {
  servicePort: number;
  pythonPath: string;
  serverScript: string;
}

export class WSLClient {
  private config: WSLConfig;
  private serviceUrl: string;

  constructor(config: WSLConfig) {
    this.config = config;
    this.serviceUrl = `http://127.0.0.1:${config.servicePort}`;
  }

  /**
   * 启动WSL中的AI服务
   */
  async startService(): Promise<void> {
    try {
      // 检查服务是否已启动
      await this.checkHealth();
      console.log('AI服务已运行');
      return;
    } catch {
      // 服务未启动，启动服务
    }

    const { stdout, stderr } = await execAsync(`
      wsl -d Ubuntu python3 ${this.config.serverScript}
    `);

    if (stderr) {
      console.error('启动AI服务失败:', stderr);
      throw new Error(`AI服务启动失败: ${stderr}`);
    }

    console.log('AI服务启动成功');
    
    // 等待服务就绪
    await this.waitForService();
  }

  /**
   * 停止WSL中的AI服务
   */
  async stopService(): Promise<void> {
    try {
      // 找到并杀死Python进程
      await execAsync(`
        wsl -d Ubuntu pkill -f "python3.*server.py"
      `);
      console.log('AI服务已停止');
    } catch (error) {
      console.error('停止AI服务失败:', error);
    }
  }

  /**
   * 健康检查
   */
  private async checkHealth(): Promise<void> {
    const response = await axios.get(`${this.serviceUrl}/health`, {
      timeout: 1000,
    });
    if (response.data.status !== 'healthy') {
      throw new Error('服务不健康');
    }
  }

  /**
   * 等待服务就绪
   */
  private async waitForService(maxRetries = 10): Promise<void> {
    for (let i = 0; i < maxRetries; i++) {
      try {
        await this.checkHealth();
        return;
      } catch {
        await new Promise(resolve => setTimeout(resolve, 1000));
      }
    }
    throw new Error('服务启动超时');
  }

  /**
   * 生成AI回复
   */
  async generate(prompt: string, options?: {
    temperature?: number;
    maxTokens?: number;
  }): Promise<string> {
    const response = await axios.post(`${this.serviceUrl}/generate`, {
      prompt,
      model_path: '/mnt/c/my_TRSproject/models/qwen2.5-7b-q4_0.gguf',
      temperature: options?.temperature || 0.7,
      max_tokens: options?.maxTokens || 200,
      top_k: 40,
    }, {
      timeout: 30000, // 30秒超时
    });

    return response.data.response;
  }
}

export default new WSLClient({
  servicePort: 8000,
  pythonPath: '/usr/bin/python3',
  serverScript: '/mnt/c/my_TRSproject/src/main/ai/server.py',
});
```

---

### 方案二：WSL + Docker部署（可选）

#### Docker配置文件
```dockerfile
# Dockerfile
FROM python:3.10-slim

# 安装依赖
RUN apt-get update && apt-get install -y \
    build-essential \
    git \
    curl \
    && rm -rf /var/lib/apt/lists/*

# 克隆并编译llama.cpp
RUN git clone https://github.com/ggerganov/llama.cpp.git /tmp/llama.cpp
WORKDIR /tmp/llama.cpp
RUN cmake -B build -DLLAMA_CUBLAS=ON && \
    cmake --build build --config Release

# 安装Python依赖
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 复制服务代码
COPY src/main/ai /app
WORKDIR /app

# 暴露端口
EXPOSE 8000

# 启动服务
CMD ["uvicorn", "server:app", "--host", "0.0.0.0", "--port", "8000"]
```

```yaml
# docker-compose.yml
version: '3.8'

services:
  ai-service:
    build: .
    ports:
      - "8000:8000"
    volumes:
      - /mnt/c/my_TRSproject/models:/models:ro
    environment:
      - CUDA_VISIBLE_DEVICES=0
    deploy:
      resources:
        reservations:
          devices:
            - driver: nvidia
              count: 1
              capabilities: [gpu]
```

---

## 开发工作流优化

### 推荐的混合开发模式

#### 模式一：Windows前端 + WSL后端

```
┌──────────────────────────────────────────┐
│         Windows 开发环境                │
├──────────────────────────────────────────┤
│  VS Code (Remote - WSL)              │
│  ├─ src/renderer/  (React前端)        │
│  │   在Windows中开发和调试              │
│  └─ src/main/ai/    (Python服务)      │
│      在WSL中开发和运行                 │
├──────────────────────────────────────────┤
│  WSL Ubuntu                           │
│  ├─ AI推理服务 (端口8000)            │
│  ├─ 模型文件 (/mnt/c/...)            │
│  └─ 测试脚本                         │
└──────────────────────────────────────────┘
```

#### 配置步骤

##### Step 1: VS Code Remote配置
```bash
# 在WSL中安装VS Code Server
code --install-extension ms-vscode-remote.remote-wsl

# 或者在VS Code中安装
# 扩展：WSL
```

##### Step 2: 配置启动脚本
```bash
#!/bin/bash
# start-dev.sh

echo "启动开发环境..."

# WSL中启动AI服务
wsl -d Ubuntu python3 /mnt/c/my_TRSproject/src/main/ai/server.py &
WSL_PID=$!

# 等待服务启动
sleep 5

# Windows中启动Electron应用
cd /mnt/c/my_TRSproject
npm run dev

# 清理
trap "kill $WSL_PID" EXIT

echo "开发环境已启动"
```

---

## WSL与Windows文件共享

### 文件访问方式

#### 方式1：通过/mnt/c/访问（推荐）
```bash
# 在WSL中访问Windows文件
cd /mnt/c/my_TRSproject

# 项目目录结构
/mnt/c/my_TRSproject/
├── src/           # 源代码（共享）
├── models/        # 模型文件（Windows）
├── node_modules/   # Windows依赖（Windows）
├── tests/         # 测试文件
└── .venv/         # Python虚拟环境（WSL）
```

#### 方式2：通过\\wsl$\访问（Windows到WSL）
```powershell
# 在Windows中访问WSL文件
\\wsl$\Ubuntu\home\username\projects\

# 适合访问WSL中生成的文件
```

### 性能优化建议

#### 1. 存放位置优化
```
性能优先级（从高到低）：

1. Windows分区（NTFS）
   - 优点：访问速度快（WSL2优化）
   - 缺点：权限管理复杂

2. WSL本地（ext4）
   - 优点：性能最优，权限管理简单
   - 缺点：不与Windows共享

3. /tmp目录
   - 优点：内存文件系统，速度最快
   - 缺点：重启后丢失

推荐：
- 源代码：/mnt/c/（Windows分区）
- 模型文件：/mnt/c/（Windows分区，共享访问）
- 临时文件：/tmp/（速度优先）
- Python虚拟环境：~/venv/（WSL本地）
```

#### 2. 配置WSL2（如已升级）
```powershell
# 在Windows PowerShell中执行
wsl --set-version Ubuntu 2

# 启用systemd
echo "[boot]\nsystemd=true" | sudo tee -a /etc/wsl.conf
```

#### 3. 内存和CPU限制
```powershell
# 创建.wslconfig文件
# C:\Users\<username>\.wslconfig

[wsl2]
memory=16GB        # 限制WSL使用16GB内存
processors=8        # 限制使用8个CPU核心
swap=8GB           # 虚拟内存大小

# 重启WSL生效
wsl --shutdown
```

---

## 混合开发模式

### 模式对比

| 特性 | 纯Windows | 纯WSL | 混合模式（推荐） |
|------|----------|---------|----------------|
| 前端开发 | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐⭐⭐ |
| 后端开发 | ⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ |
| AI推理性能 | ⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ |
| 调试便利性 | ⭐⭐⭐⭐⭐ | ⭐⭐ | ⭐⭐⭐⭐ |
| 环境配置 | ⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐⭐ |
| 文件共享 | N/A | ⭐⭐ | ⭐⭐⭐⭐⭐ |

**结论：混合模式最优**

---

## 实施步骤

### 第一步：WSL环境准备（Day 1）

#### Checklist
- [ ] 更新Ubuntu系统
- [ ] 安装Python和虚拟环境
- [ ] 安装Node.js（WSL中）
- [ ] 安装FastAPI和uvicorn
- [ ] 配置项目目录访问

### 第二步：AI推理服务搭建（Day 2）

#### Checklist
- [ ] 编译llama.cpp
- [ ] 创建FastAPI服务
- [ ] 配置CORS
- [ ] 测试服务启动
- [ ] 验证推理功能

### 第三步：Electron集成（Day 3）

#### Checklist
- [ ] 创建WSL客户端
- [ ] 实现IPC通信
- [ ] 集成AI服务调用
- [ ] 测试完整流程
- [ ] 优化错误处理

### 第四步：开发环境配置（Day 4）

#### Checklist
- [ ] 配置VS Code Remote
- [ ] 创建启动脚本
- [ ] 配置热重载
- [ ] 配置调试工具
- [ ] 测试开发流程

---

## 常见问题

### Q1: WSL访问Windows文件慢？
**A:** 解决方案：
1. 使用WSL2（性能更好）
2. 将频繁访问的文件放在WSL本地
3. 避免频繁的文件系统跨边界操作

### Q2: Electron在Windows，如何调用WSL服务？
**A:** 使用HTTP通信：
```
Electron (Windows) --HTTP--> FastAPI (WSL)
```

### Q3: 如何在开发时热重载？
**A:** 
- 前端（React）：在Windows中npm run dev，支持热重载
- 后端（FastAPI）：使用uvicorn --reload，自动重载Python代码

### Q4: GPU在WSL中能用吗？
**A:** 可以！
1. 安装WSL2
2. 在WSL中安装CUDA
3. Docker配置GPU支持
4. 或使用WSL2的原生GPU支持

### Q5: 如何调试跨边界的问题？
**A:** 
1. 查看WSL服务日志
2. 使用网络工具（curl, telnet）测试连接
3. 使用Electron DevTools查看前端错误
4. 使用VS Code Remote调试WSL代码

---

## 推荐架构

### 最优方案：Windows前端 + WSL后端/AI

```
项目结构：
/mnt/c/my_TRSproject/
├── src/
│   ├── renderer/          # React前端（Windows开发）
│   │   ├── components/
│   │   ├── pages/
│   │   └── App.tsx
│   └── main/             # Electron主进程（Windows）
│       ├── index.ts
│       └── ai/          # AI客户端（调用WSL服务）
│           └── wslClient.ts
├── wsl-service/          # WSL服务代码
│   └── server.py        # FastAPI服务
├── models/              # 模型文件（共享）
│   ├── qwen2.5-7b-q4_0.gguf
│   └── qwen2.5-3b-q4_0.gguf
└── package.json

开发流程：
1. Windows中开发React前端
   npm run dev（热重载）
   
2. WSL中运行AI服务
   wsl -d Ubuntu python3 server.py
   
3. Electron打包Windows应用
   npm run build
   npm run package
```

---

## 性能对比

### AI推理性能

| 环境 | 模型 | 推理速度 | 内存占用 |
|------|------|---------|---------|
| Windows + llama-cpp | Qwen2.5-7B-Q4 | ~5-8 tokens/s | ~4GB |
| WSL + llama.cpp | Qwen2.5-7B-Q4 | ~8-12 tokens/s | ~4GB |
| WSL + GPU | Qwen2.5-7B-Q4 | ~20-30 tokens/s | ~6GB |

**结论：WSL性能优于纯Windows，尤其是有GPU时**

---

## 总结

### 🎯 利用WSL的核心优势

1. **更好的AI推理性能**
   - Linux编译的llama.cpp更快
   - GPU支持更稳定
   
2. **更简单的环境配置**
   - Python包管理简单
   - 依赖安装容易
   
3. **更强大的开发工具**
   - Linux工具链完善
   - Docker支持好

4. **最优的开发体验**
   - Windows图形界面
   - WSL性能优势

### 📝 推荐实施步骤

1. ✅ 配置WSL环境（今天）
2. ✅ 编译llama.cpp（今天）
3. ✅ 创建FastAPI服务（明天）
4. ✅ 集成到Electron（明天）
5. ✅ 测试完整流程（后天）

### 🚀 开始开发

按照"开发执行指南"的步骤，结合WSL环境优势：

- **前端开发**：在Windows中进行
- **AI开发**：在WSL中进行
- **整体打包**：在Windows中完成

这样可以充分发挥两个环境的优势！

---

**文档版本**：v1.0
**创建日期**：2026-01-30
**最后更新**：2026-01-30
