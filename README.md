<p align="center">
  <img src="docs/images/logo.png" alt="MixFace Logo" width="120" />
</p>

<h1 align="center">MixFace 人脸融合</h1>

<p align="center">
  <strong>与明星融合，发现不一样的自己</strong>
</p>

<p align="center">
  <a href="#功能特性">功能特性</a> •
  <a href="#快速开始">快速开始</a> •
  <a href="#项目结构">项目结构</a> •
  <a href="#api-文档">API 文档</a> •
  <a href="#部署指南">部署指南</a> •
  <a href="#贡献指南">贡献指南</a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10+-blue?logo=python" alt="Python" />
  <img src="https://img.shields.io/badge/Node.js-18+-green?logo=node.js" alt="Node.js" />
  <img src="https://img.shields.io/badge/FastAPI-0.109+-009688?logo=fastapi" alt="FastAPI" />
  <img src="https://img.shields.io/badge/React-18+-61DAFB?logo=react" alt="React" />
  <img src="https://img.shields.io/badge/License-MIT-yellow" alt="License" />
</p>

---

## 📖 项目简介

MixFace 是一个有趣的人脸融合 Web 应用，让用户可以将自己的照片与明星照片进行智能融合，生成独一无二的合成效果。项目采用现代化的前后端分离架构，支持 Web 端和微信小程序端。

### ✨ 核心亮点

- 🎭 **智能人脸融合** - 基于 MediaPipe 的 468 个人脸关键点检测
- 🤖 **AI 智能评语** - 集成 HuggingFace 多模态模型，生成个性化评分和评语
- 🎨 **AI 风格迁移** - 支持卡通、素描、油画、动漫等 8 种艺术风格
- 👑 **会员体系** - 完整的用户系统、签到积分、VIP 会员功能
- 📱 **多端支持** - Web 端 + 微信小程序，一套后端 API 通用

---

## 🚀 功能特性

### 核心功能

| 功能 | 描述 | 状态 |
|------|------|------|
| 人脸融合 | 上传照片与明星预设融合 | ✅ |
| 融合调节 | 可调节融合程度和美颜强度 | ✅ |
| AI 评语 | 智能分析融合效果并生成评语 | ✅ |
| 风格迁移 | 8 种艺术风格转换 | ✅ |
| 历史记录 | 保存用户融合历史 | ✅ |

### 用户系统

| 功能 | 描述 | 状态 |
|------|------|------|
| 注册登录 | 邮箱/用户名注册，JWT 认证 | ✅ |
| 微信登录 | 小程序一键登录 | ✅ |
| 每日签到 | 签到获取积分，连续签到奖励 | ✅ |
| 会员体系 | 月卡/季卡/年卡，VIP 特权 | ✅ |
| 积分兑换 | 积分兑换会员时长 | ✅ |

### 技术特性

| 特性 | 描述 |
|------|------|
| 前后端分离 | FastAPI + React 独立部署 |
| 响应式设计 | 适配桌面端和移动端 |
| 现代化 UI | Tailwind CSS + 渐变动画 |
| 类型安全 | Pydantic 数据校验 |
| 自动文档 | Swagger / ReDoc API 文档 |

---

## 📦 快速开始

### 环境要求

- **Python**: 3.10+ (推荐 3.11)
- **Node.js**: 18+ (推荐 20 LTS)
- **npm**: 8+
- **操作系统**: Linux / macOS / Windows

### 1️⃣ 克隆项目

```bash
git clone https://github.com/your-username/MixFace.git
cd MixFace
```

### 2️⃣ 启动后端

```bash
# 进入后端目录
cd backend

# 创建虚拟环境（推荐）
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt

# 启动服务
python main.py
```

后端将在 `http://localhost:8000` 启动。

📝 **可选配置**：创建 `.env` 文件配置环境变量：

```bash
# .env
SECRET_KEY=your-secret-key-change-in-production
HF_API_TOKEN=your-huggingface-api-token  # 可选，用于 AI 功能
```

### 3️⃣ 启动前端

```bash
# 新开终端，进入前端目录
cd frontend

# 安装依赖
npm install

# 启动开发服务器
npm run dev
```

前端将在 `http://localhost:5173` 启动。

### 4️⃣ 开始使用

1. 打开浏览器访问 `http://localhost:5173`
2. 选择一位明星模板
3. 上传你的正脸照片
4. 点击「生成融合效果」
5. 查看结果，下载或分享！

---

## 📁 项目结构

```
MixFace/
├── 📂 backend/                    # 后端服务
│   ├── 📄 main.py                 # FastAPI 主应用入口
│   ├── 📄 database.py             # 数据库配置 (SQLAlchemy)
│   ├── 📄 models.py               # 数据库模型 (用户、签到、会员等)
│   ├── 📄 schemas.py              # Pydantic 数据模式
│   ├── 📄 auth.py                 # JWT 认证模块
│   ├── 📄 config.py               # 应用配置管理
│   ├── 📄 ai_service.py           # AI 服务 (HuggingFace 集成)
│   ├── 📂 routers/                # API 路由模块
│   │   ├── 📄 users.py            # 用户相关 API
│   │   ├── 📄 checkin.py          # 签到系统 API
│   │   ├── 📄 vip.py              # 会员系统 API
│   │   └── 📄 ai.py               # AI 功能 API
│   ├── 📂 assets/presets/         # 明星预设图片
│   ├── 📄 requirements.txt        # Python 依赖
│   └── 📄 .env.example            # 环境变量示例
│
├── 📂 frontend/                   # Web 前端
│   ├── 📂 src/
│   │   ├── 📄 App.jsx             # 主应用组件
│   │   ├── 📄 api.js              # API 服务层
│   │   ├── 📂 components/         # UI 组件
│   │   │   ├── 📄 AuthModal.jsx   # 登录注册弹窗
│   │   │   ├── 📄 CheckInModal.jsx # 签到弹窗
│   │   │   ├── 📄 VIPModal.jsx    # 会员中心
│   │   │   ├── 📄 UserMenu.jsx    # 用户菜单
│   │   │   ├── 📄 StyleTransfer.jsx # 风格迁移
│   │   │   └── 📄 HistoryModal.jsx # 历史记录
│   │   └── 📄 main.jsx            # 入口文件
│   ├── 📄 package.json            # Node 依赖
│   ├── 📄 vite.config.js          # Vite 配置
│   └── 📄 tailwind.config.js      # Tailwind 配置
│
├── 📂 miniprogram/                # 微信小程序
│   ├── 📄 app.js                  # 小程序入口
│   ├── 📄 app.json                # 全局配置
│   ├── 📂 pages/                  # 页面
│   │   ├── 📂 index/              # 首页 - 融合功能
│   │   ├── 📂 user/               # 用户中心
│   │   ├── 📂 vip/                # 会员页面
│   │   └── 📂 result/             # 结果页面
│   └── 📄 project.config.json     # 项目配置
│
├── 📂 docs/                       # 文档
│   ├── 📄 api.md                  # API 文档
│   ├── 📄 architecture.md         # 架构说明
│   ├── 📄 deployment.md           # 部署指南
│   └── 📄 development.md          # 开发指南
│
├── 📂 changelog/                  # 变更日志
├── 📂 .github/workflows/          # CI/CD 配置
├── 📄 LICENSE                     # 开源协议
├── 📄 CONTRIBUTING.md             # 贡献指南
└── 📄 README.md                   # 项目说明
```

---

## 📚 API 文档

启动后端后，可以访问自动生成的 API 文档：

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

### 主要接口

#### 🖼️ 人脸融合

```http
POST /mix
Content-Type: multipart/form-data

参数:
- file: 用户照片 (必填)
- preset_id: 明星预设 ID (必填)
- alpha: 融合程度 0-1 (可选, 默认 0.5)
- beautify: 美颜强度 0-2 (可选, 默认 1.0)
- with_ai_comment: 是否生成 AI 评语 (可选)

返回:
{
  "result_url": "/results/xxx.jpg",
  "ai_comment": "融合效果非常自然...",
  "ai_score": 8.5,
  "remaining_uses": 2
}
```

#### 👤 用户认证

```http
# 注册
POST /api/users/register
{
  "username": "user123",
  "email": "user@example.com",
  "password": "password123"
}

# 登录
POST /api/users/login
{
  "username": "user123",
  "password": "password123"
}

# 返回 JWT Token
{
  "access_token": "eyJ...",
  "token_type": "bearer",
  "user": { ... }
}
```

#### 📅 签到系统

```http
# 执行签到
POST /api/checkin/
Authorization: Bearer <token>

# 获取签到状态
GET /api/checkin/status
Authorization: Bearer <token>
```

#### 👑 会员系统

```http
# 获取套餐列表
GET /api/vip/packages

# 购买会员
POST /api/vip/purchase
Authorization: Bearer <token>
{
  "vip_type": 2,
  "pay_method": "wechat"
}
```

完整 API 文档请参考 [docs/api.md](docs/api.md)

---

## 🛠️ 部署指南

### Docker 部署（推荐）

```bash
# 构建镜像
docker-compose build

# 启动服务
docker-compose up -d
```

### 手动部署

详细部署步骤请参考 [docs/deployment.md](docs/deployment.md)

#### 后端部署（以 Ubuntu 为例）

```bash
# 1. 安装依赖
sudo apt update
sudo apt install python3.11 python3.11-venv nginx

# 2. 创建虚拟环境
cd /opt/mixface/backend
python3.11 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# 3. 使用 Gunicorn 启动
pip install gunicorn
gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker -b 0.0.0.0:8000

# 4. 配置 Nginx 反向代理
# 5. 配置 Systemd 服务
```

#### 前端部署

```bash
# 构建生产版本
cd frontend
npm run build

# dist 目录可部署到任何静态服务器
# 如 Nginx、Vercel、Netlify 等
```

---

## 🔧 开发指南

### 添加明星预设

1. 准备明星正脸照片（高清、单人、正脸）
2. 将图片放入 `backend/assets/presets/` 目录
3. 文件名使用英文或数字，如 `star_name.jpg`
4. 刷新页面即可看到新预设

### 配置 AI 功能

1. 注册 [HuggingFace](https://huggingface.co/) 账号
2. 获取 API Token
3. 在 `.env` 中配置：

```bash
HF_API_TOKEN=hf_xxxxxxxxxxxxx
```

### 本地开发

```bash
# 后端热重载
cd backend
uvicorn main:app --reload

# 前端热重载
cd frontend
npm run dev
```

---

## 🤝 贡献指南

我们欢迎所有形式的贡献！请阅读 [CONTRIBUTING.md](CONTRIBUTING.md) 了解详情。

### 贡献方式

- 🐛 报告 Bug
- 💡 提出新功能建议
- 📝 改进文档
- 🔧 提交代码修复

### 开发流程

1. Fork 本仓库
2. 创建特性分支 (`git checkout -b feature/amazing-feature`)
3. 提交更改 (`git commit -m 'feat: add amazing feature'`)
4. 推送分支 (`git push origin feature/amazing-feature`)
5. 提交 Pull Request

---

## 📄 开源协议

本项目采用 [MIT 协议](LICENSE) 开源。

---

## 🙏 致谢

- [FastAPI](https://fastapi.tiangolo.com/) - 高性能 Python Web 框架
- [MediaPipe](https://mediapipe.dev/) - Google 的机器学习解决方案
- [React](https://react.dev/) - 用户界面库
- [Tailwind CSS](https://tailwindcss.com/) - 实用优先的 CSS 框架
- [HuggingFace](https://huggingface.co/) - AI 模型平台

---

## 📮 联系我们

- **Issues**: [GitHub Issues](https://github.com/your-username/MixFace/issues)
- **Discussions**: [GitHub Discussions](https://github.com/your-username/MixFace/discussions)

---

<p align="center">
  如果这个项目对你有帮助，请给一个 ⭐ Star 支持一下！
</p>
