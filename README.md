# MixFace

> 一个将用户自拍与预设明星头像进行融合的娱乐向 Web 应用。
>
> A playful web app that blends user selfies with celebrity presets.

---

## 特性 Features

- **前后端分离架构**：
  - 后端使用 **FastAPI + OpenCV + MediaPipe** 做人脸关键点检测与几何变换。
  - 前端使用 **React + Vite + Tailwind CSS** 提供现代化交互体验。
- **人脸融合与美化**：
  - 使用人脸关键点 + Delaunay 三角剖分进行几何校正和融合。
  - 使用双边滤波做基础“美颜”处理，柔化皮肤细节。
- **多明星预设**：
  - 在 `backend/assets/presets` 目录中添加明星正脸照片即可扩展预设列表。
- **开箱即用的开发环境**：
  - Python 后端与 Node 前端都提供简单的启动命令与 CI 配置，适合学习和二次开发。

---

## 项目结构 Project Structure

```text
MixFace/
├── backend/                # FastAPI 后端（人脸融合服务）
│   ├── main.py             # 主应用入口（/presets, /mix 等接口）
│   └── requirements.txt    # 后端依赖列表
├── frontend/               # React + Vite 前端
│   ├── src/
│   │   ├── App.jsx         # 主界面（上传、选择明星、预览结果）
│   │   └── main.jsx        # 前端入口
│   ├── index.html          # 前端 HTML 模板
│   └── package.json        # 前端依赖与脚本
├── assets/                 # 根级别静态资源（保留扩展用）
├── uploads/                # 运行时：用户上传原始图片（已在 .gitignore 中忽略）
├── results/                # 运行时：合成结果图片（已在 .gitignore 中忽略）
├── docs/                   # 额外文档（架构、使用说明等）
├── .github/
│   └── workflows/
│       └── ci.yml          # GitHub Actions CI 配置
├── .gitignore
└── README.md
```

---

## 环境要求 Prerequisites

- **Python**: 3.10+（建议 3.10 或 3.11）
- **Node.js**: 18+（建议 18 或 20）
- **npm**: 8+（与你的 Node 版本匹配即可）
- 系统：Linux / macOS / Windows 均可（本项目在 Linux 上开发测试）

---

## 快速开始 Getting Started

### 1. 克隆仓库 Clone the repo

```bash
git clone https://github.com/<your-username>/<your-repo>.git
cd <your-repo>
```

### 2. 启动后端（FastAPI）

```bash
cd backend
pip install -r requirements.txt
python3 main.py
```

默认会在 `http://0.0.0.0:8000` 启动服务。

接口示例：
- `GET /presets`：列出可用明星预设图片。
- `POST /mix`：上传用户自拍 + 选择预设 ID，返回融合结果的图片 URL。

### 3. 启动前端（开发模式）

打开新终端：

```bash
cd frontend
npm install
npm run dev
```

默认访问地址：`http://localhost:5173`

> 注意：前端默认会请求 `http://localhost:8000` 作为后端地址。

如需修改，请在 `frontend` 目录下创建 `.env`：

```bash
VITE_API_URL=http://localhost:8000
```

---

## 使用说明 Usage

1. 确保 **后端服务** 已经运行在 `:8000` 端口。
2. 在浏览器打开前端页面 `http://localhost:5173`。
3. 在左侧面板：
   - 选择一位预设明星（预设来自 `backend/assets/presets` 目录）。
   - 上传一张清晰的正脸自拍（小于 10MB）。
4. 点击「生成融合效果」，稍等数秒后右侧会展示合成图像：
   - 可点击「下载图片」保存本地。
   - 可「重新合成」继续尝试不同的自拍或明星。

### 添加自己的明星预设

1. 将明星的**正脸照片**（尽量高清、单人正脸）放入：

   ```text
   backend/assets/presets/
   ```

2. 确保文件名为英文或数字，扩展名为 `.jpg` / `.jpeg` / `.png`。
3. 刷新前端页面，新的明星会自动出现在「选择明星模板」列表中。

---

## docs 文档

本仓库在 `docs/` 目录下提供了进一步说明：

- `docs/overview.md`：整体介绍与使用指南。
- `docs/architecture.md`：前后端架构、人脸融合流程说明。

你可以根据需要扩展更多文档，例如部署指南、API 详细说明等。

---

## CI / CD

本仓库内置了一份基础的 **GitHub Actions** 工作流：`.github/workflows/ci.yml`

主要步骤：

1. 安装后端依赖并做一次 Python 语法检查（`python -m compileall backend`）。
2. 安装前端依赖并执行 `npm run build` 进行打包构建。

当你将仓库推送到 GitHub，并启用 Actions 后，每次 `push` / `pull_request` 到 `main` 分支都会自动运行 CI，帮助你在合并前发现明显问题。

> 如需 CD（自动部署），可以根据自己的部署目标（例如 Vercel / Netlify / 自建服务器）在现有 CI 的基础上扩展。

---

## 开源协议 License

本项目当前未固定具体开源协议，你可以根据自己的需要选择：

- MIT
- Apache-2.0
- GPL-3.0
- 其他兼容协议

推荐在仓库根目录新增 `LICENSE` 文件并在此处补充说明。
