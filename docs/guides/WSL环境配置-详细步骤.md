# WSL Ubuntu 环境配置详细步骤

**文档版本**：v1.0
**创建日期**：2026-01-30
**适用环境**：Windows + WSL Ubuntu

---

## 📋 配置清单

- [ ] 更新WSL Ubuntu系统
- [ ] 安装Python和虚拟环境
- [ ] 安装Node.js（WSL中）
- [ ] 验证所有工具安装

---

## 第一步：更新WSL Ubuntu系统

### 1.1 打开WSL Ubuntu

#### 方法一：通过Windows Terminal
```powershell
# 在Windows Terminal中
wsl
```

#### 方法二：通过PowerShell
```powershell
# 在PowerShell中执行
wsl -d Ubuntu
```

#### 方法三：通过开始菜单
- 点击开始菜单
- 搜索"Ubuntu"
- 点击打开

**预期结果：**看到类似以下的提示符
```bash
username@hostname:~$
```

---

### 1.2 更新系统包

```bash
# 更新软件包列表
sudo apt update

# 升级已安装的软件包
sudo apt upgrade -y

# 清理不再需要的依赖
sudo apt autoremove -y

# 清理包缓存
sudo apt autoclean
```

**说明：**
- `-y` 参数表示自动确认，无需手动输入Y
- 整个过程可能需要5-10分钟，取决于网络速度

**预期结果：**所有软件包更新到最新版本

---

### 1.3 安装基础开发工具

```bash
# 安装编译工具
sudo apt install -y build-essential

# 安装版本控制
sudo apt install -y git

# 安装网络工具
sudo apt install -y curl wget

# 安装文本编辑器
sudo apt install -y vim

# 安装压缩工具
sudo apt install -y zip unzip

# 验证安装
gcc --version
git --version
curl --version
```

**预期结果：**所有基础工具安装成功

---

## 第二步：安装Python和虚拟环境

### 2.1 检查Python版本

```bash
# 查看当前Python版本
python3 --version

# 查看pip版本
pip3 --version
```

**说明：**
- Ubuntu 20.04+ 通常自带Python 3.8+
- 如果Python版本 < 3.8，需要安装更新的版本

---

### 2.2 安装Python相关工具

```bash
# 安装Python开发工具
sudo apt install -y python3-dev python3-pip python3-venv

# 安装额外的Python工具
sudo apt install -y python3-setuptools

# 验证安装
python3 --version
pip3 --version
which python3-venv
```

**预期结果：**
```
Python 3.x.x
pip x.x.x from /usr/lib/python3.x/dist-packages/pip (python 3.x)
/usr/bin/python3 -m venv
```

---

### 2.3 创建Python虚拟环境

#### 方式一：使用venv（推荐）

```bash
# 创建项目目录（如果不存在）
mkdir -p ~/projects
cd ~/projects
cd zhenhuan-chat-system

# 创建虚拟环境
python3 -m venv venv

# 激活虚拟环境
source venv/bin/activate

# 验证激活（提示符前会显示(venv)）
(venv) username@hostname:~/projects/zhenhuan-chat-system$
```

#### 方式二：使用conda（如果已安装）

```bash
# 创建conda环境
conda create -n zhenhuan python=3.10 -y

# 激活conda环境
conda activate zhenhuan

# 验证激活
(zhenhuan) username@hostname:~/projects$
```

**说明：**
- 虚拟环境可以隔离项目依赖
- 推荐为每个项目创建独立的虚拟环境
- 激活虚拟环境后，pip安装的包只在当前环境中可用

---

### 2.4 升级pip并安装基础包

```bash
# 确保虚拟环境已激活
source venv/bin/activate

# 升级pip到最新版本
pip install --upgrade pip

# 安装基础开发包
pip install wheel setuptools

# 验证pip版本
pip --version

# 预期结果：pip 24.0 或更新
```

---

### 2.5 安装FastAPI和AI推理依赖

```bash
# 确保虚拟环境已激活
source venv/bin/activate

# 安装FastAPI和Uvicorn
pip install fastapi uvicorn[standard]

# 安装其他依赖
pip install pydantic requests python-multipart

# 安装Python请求库（Electron会用到）
pip install aiohttp httpx

# 验证安装
python -c "import fastapi; import uvicorn; print('FastAPI安装成功')"
```

**预期输出：**
```
FastAPI安装成功
```

---

### 2.6 创建requirements.txt（可选但推荐）

```bash
# 确保虚拟环境已激活
source venv/bin/activate

# 查看已安装的包
pip freeze > requirements.txt

# 编辑requirements.txt（可选）
cat requirements.txt
```

**requirements.txt示例：**
```txt
fastapi>=0.104.1
uvicorn[standard]>=0.24.0
pydantic>=2.5.0
requests>=2.31.0
aiohttp>=3.9.0
```

**说明：**
- requirements.txt可以记录项目依赖
- 便于在其他环境重现
- 便于版本控制

---

### 2.7 配置虚拟环境自动激活（可选）

```bash
# 编辑.bashrc
echo 'alias zhenhuan="cd ~/projects/zhenhuan-chat-system && source venv/bin/activate"' >> ~/.bashrc

# 重新加载.bashrc
source ~/.bashrc

# 测试别名
zhenhuan

# 预期结果：自动cd到项目目录并激活虚拟环境
```

**说明：**
- 配置别名后，可以通过命令快速进入项目环境
- 需要根据实际项目路径调整

---

## 第三步：安装Node.js（WSL中）

### 3.1 选择安装方式

#### 方式一：使用nvm（推荐，版本灵活）

```bash
# 安装nvm（Node Version Manager）
curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.39.0/install.sh | bash

# 重新加载shell配置
source ~/.bashrc

# 验证nvm安装
nvm --version
```

**说明：**
- nvm可以安装和管理多个Node.js版本
- 便于切换不同项目的Node.js版本

---

### 3.2 安装Node.js

```bash
# 查看可用的Node.js版本
nvm ls-remote --lts

# 安装长期支持版本（推荐）
nvm install --lts

# 或安装指定版本（如18.x）
nvm install 18

# 设置默认版本
nvm alias default 18

# 使用指定版本
nvm use 18

# 验证安装
node --version
npm --version
```

**预期结果：**
```
v18.x.x
9.x.x
```

---

### 3.3 配置npm（可选）

```bash
# 配置npm镜像（国内用户推荐）
npm config set registry https://registry.npmmirror.com

# 或使用淘宝镜像
# npm config set registry https://registry.npm.taobao.org

# 查看当前npm配置
npm config list

# 恢复官方镜像
npm config set registry https://registry.npmjs.org
```

**说明：**
- 国内镜像可以加速npm包下载
- 根据网络情况选择

---

### 3.4 安装常用npm工具

```bash
# 安装全局工具（可选）
npm install -g create-react-app
npm install -g create-next-app
npm install -g typescript
npm install -g @vue/cli

# 或安装yarn（替代npm）
npm install -g yarn

# 验证安装
create-react-app --version
yarn --version
```

---

### 3.5 测试Node.js环境

```bash
# 创建测试文件
mkdir -p ~/test-node
cd ~/test-node

# 初始化Node.js项目
npm init -y

# 创建简单的测试脚本
echo 'console.log("Node.js环境配置成功！");' > test.js

# 运行测试
node test.js

# 预期输出
Node.js环境配置成功！

# 清理
cd ..
rm -rf ~/test-node
```

**预期结果：**Node.js可以正常运行

---

## 第四步：配置VS Code集成（可选但推荐）

### 4.1 在WSL中安装VS Code Server

```bash
# 在WSL中安装code命令
curl -fsSL https://code-server.dev/install.sh | sh

# 或使用Windows VS Code的WSL扩展
# 在Windows VS Code中搜索并安装 "WSL" 扩展
```

---

### 4.2 配置WSL工作区

```bash
# 在Windows VS Code中
# 打开WSL目录
# 文件 -> 打开文件夹 -> 输入：\\wsl$\Ubuntu\home\username\projects\zhenhuan-chat-system

# 或使用命令面板（Ctrl+Shift+P）
# 输入：WSL: Open Folder in WSL...
```

**说明：**
- 这样可以在Windows中使用VS Code编辑WSL中的文件
- 享受Windows的图形界面和WSL的Linux环境

---

## 第五步：验证所有工具

### 5.1 验证Python环境

```bash
# 确保虚拟环境已激活
source ~/projects/zhenhuan-chat-system/venv/bin/activate

# 验证Python
python --version
pip --version

# 验证FastAPI
python -c "import fastapi; print('FastAPI版本:', fastapi.__version__)"

# 验证uvicorn
uvicorn --version
```

**预期输出：**
```
Python 3.x.x
pip 24.0.x
FastAPI版本: 0.x.x
...
```

---

### 5.2 验证Node.js环境

```bash
# 验证Node.js
node --version

# 验证npm
npm --version

# 验证nvm
nvm --version

# 列出已安装的Node.js版本
nvm ls
```

**预期输出：**
```
v18.x.x
9.x.x
0.39.0
       v18.x.x
default -> 18.x
```

---

### 5.3 创建测试脚本

```bash
#!/bin/bash
# check-env.sh

echo "==================================="
echo "环境验证脚本"
echo "==================================="

# 检查Python
echo -n "Python版本: "
python3 --version

echo -n "pip版本: "
pip3 --version

# 检查FastAPI
if python3 -c "import fastapi" 2>/dev/null; then
    echo "✅ FastAPI: 已安装"
else
    echo "❌ FastAPI: 未安装"
fi

# 检查Node.js
echo -n "Node.js版本: "
node --version

echo -n "npm版本: "
npm --version

# 检查nvm
if command -v nvm &> /dev/null; then
    echo "✅ nvm: 已安装"
    nvm --version
else
    echo "❌ nvm: 未安装"
fi

# 检查Git
echo -n "Git版本: "
git --version

echo "==================================="
echo "验证完成"
echo "==================================="
```

**运行测试脚本：**
```bash
# 保存为check-env.sh
chmod +x check-env.sh
./check-env.sh
```

---

## 第六步：常见问题排查

### 6.1 Python相关问题

#### 问题：pip安装速度慢

**解决方案：**
```bash
# 使用国内镜像
pip install -i https://pypi.tuna.tsinghua.edu.cn/simple fastapi

# 或使用阿里云镜像
pip install -i https://mirrors.aliyun.com/pypi/simple/ fastapi
```

#### 问题：虚拟环境激活失败

**解决方案：**
```bash
# 检查venv目录是否存在
ls -la venv/

# 重新创建虚拟环境
rm -rf venv
python3 -m venv venv
source venv/bin/activate
```

#### 问题：缺少权限

**解决方案：**
```bash
# 使用sudo安装系统级包（不推荐用于项目）
sudo apt install -y python3-pip

# 推荐：使用虚拟环境，避免sudo
```

---

### 6.2 Node.js相关问题

#### 问题：nvm命令不可用

**解决方案：**
```bash
# 手动加载nvm
source ~/.nvm/nvm.sh

# 或重启shell
exec bash

# 验证nvm
command -v nvm
```

#### 问题：npm包安装失败

**解决方案：**
```bash
# 清理npm缓存
npm cache clean --force

# 切换到官方镜像
npm config set registry https://registry.npmjs.org

# 使用yarn替代npm
npm install -g yarn
yarn install
```

#### 问题：Node.js版本不兼容

**解决方案：**
```bash
# 安装特定版本
nvm install 16
nvm use 16

# 或查看项目推荐的版本
nvm ls-remote
```

---

### 6.3 WSL相关问题

#### 问题：WSL访问Windows文件慢

**解决方案：**
```powershell
# 在Windows PowerShell中执行
# 启用WSL 2（如果可用）
wsl --set-version Ubuntu 2

# 配置性能优化
# 创建 .wslconfig 文件
```

#### 问题：网络连接问题

**解决方案：**
```bash
# 测试网络连接
ping -c 3 google.com

# 配置代理（如果需要）
export http_proxy=http://proxy-server:port
export https_proxy=http://proxy-server:port

# WSL重启后持久化代理
echo 'export http_proxy=http://proxy-server:port' >> ~/.bashrc
```

---

## 第七步：下一步行动

### 7.1 环境配置完成后的下一步

```bash
# 1. 确认虚拟环境已激活
source ~/projects/zhenhuan-chat-system/venv/bin/activate

# 2. 验证所有工具
./check-env.sh

# 3. 准备开发
# 按照开发执行指南继续
```

---

### 7.2 建议的开发目录结构

```bash
# 在WSL中
~/projects/
├── zhenhuan-chat-system/    # 项目主目录
│   ├── venv/                 # Python虚拟环境
│   ├── wsl-service/          # WSL服务代码
│   │   └── server.py        # FastAPI服务
│   └── check-env.sh          # 环境验证脚本
│
└── models/                   # AI模型（链接到Windows）
    └── qwen2.5-7b-q4_0.gguf

# 在Windows中（通过/mnt/c/访问）
/mnt/c/my_TRSproject/
├── src/                     # 源代码
├── models/                  # 模型文件（与WSL共享）
├── package.json             # Node.js依赖
└── README.md
```

---

## 附录：快速参考

### 常用命令速查表

| 命令 | 说明 |
|------|------|
| `source venv/bin/activate` | 激活Python虚拟环境 |
| `deactivate` | 退出Python虚拟环境 |
| `nvm use 18` | 切换Node.js版本到18 |
| `nvm ls` | 列出已安装的Node.js版本 |
| `pip freeze > req.txt` | 导出Python依赖 |
| `pip install -r req.txt` | 安装Python依赖 |
| `npm install` | 安装Node.js依赖 |
| `npm run dev` | 运行开发服务器 |

---

### 配置文件位置

| 配置文件 | 位置 | 说明 |
|---------|------|------|
| `.bashrc` | `~/.bashrc` | Bash配置文件 |
| `.nvm/nvm.sh` | `~/.nvm/nvm.sh` | nvm配置 |
| `.npmrc` | `~/.npmrc` | npm配置 |
| `requirements.txt` | 项目根目录 | Python依赖列表 |
| `package.json` | 项目根目录 | Node.js依赖和脚本 |

---

## 总结

### ✅ 完成后的状态

- [ ] WSL Ubuntu系统已更新
- [ ] Python 3.x 已安装
- [ ] Python虚拟环境已创建
- [ ] FastAPI已安装
- [ ] Node.js已安装（推荐18.x）
- [ ] npm已配置
- [ ] 所有工具已验证

### 🚀 下一步

环境配置完成后，按照以下顺序继续：

1. **编译llama.cpp**（见WSL开发环境优化方案）
2. **创建FastAPI服务**（见WSL开发环境优化方案）
3. **集成到Electron**（见开发执行指南）

---

**文档版本**：v1.0
**创建日期**：2026-01-30
**最后更新**：2026-01-30
