# MixFace Architecture

本文件介绍 MixFace 的整体架构、后端处理流程与前端交互逻辑。

## 总体架构

```text
+--------------------------+            +---------------------------+
|        Frontend          |  HTTP API  |          Backend          |
|  React + Vite + Tailwind | <--------> | FastAPI + OpenCV + MediaPipe|
+--------------------------+            +---------------------------+
           |                                      |
           |                                      |
           v                                      v
   Browser (user)                         File system (uploads, results, presets)
```

- 前端与后端通过 HTTP 接口通信：
  - `GET /presets`：获取明星预设列表。
  - `POST /mix`：上传用户照片和预设 ID，返回融合结果图片 URL。
- 后端管理三个重要目录：
  - `uploads/`：用户上传原始图片。
  - `results/`：最终融合结果图片。
  - `assets/presets/`：明星预设图片。

## 后端模块（backend/main.py）

### 关键组件

- **FastAPI 应用与路由**：
  - `@app.get("/presets")`：扫描 `assets/presets` 目录，返回图片文件列表。
  - `@app.post("/mix")`：处理上传图片和预设 ID，完成融合并返回结果 URL。
- **人脸关键点检测**：
  - 使用 `mediapipe.solutions.face_mesh.FaceMesh` 检测 468 个面部关键点。
  - `get_landmarks(image)` 将关键点坐标转换为像素级二维坐标数组。
- **几何变换与融合**：
  - 使用 Delaunay 三角剖分划分人脸区域。
  - 对应三角形之间使用仿射变换 `apply_affine_transform` 进行几何对齐。
  - 在目标图像上按三角形区域进行插值混合（`morph_triangle`）。
- **美化处理**：
  - `beautify_face(img)` 使用 OpenCV 的双边滤波，平滑皮肤纹理，同时保留边缘。

### 主要流程（POST /mix）

1. 接收前端上传的图片文件与 `preset_id`。
2. 将用户图片保存到 `uploads/` 目录。
3. 从 `assets/presets/` 中读取对应明星图片。
4. 对两张图分别调用 `get_landmarks` 获取人脸关键点。
5. 基于关键点生成 Delaunay 三角剖分，并对每个三角区域进行：
   - 仿射变换（从两张图映射到融合空间）。
   - 逐像素 Alpha 混合（目前默认 0.5:0.5）。
6. 对融合后的人脸做一次 `beautify_face` 滤波，柔化皮肤细节。
7. 将结果图保存到 `results/`，生成文件名并将其 URL 返回给前端。

## 前端模块（frontend/src/App.jsx）

### 技术栈

- React 18 + Vite
- Tailwind CSS
- 图标库：`lucide-react`

### 交互逻辑

1. **加载预设明星列表**：
   - 初次加载时调用 `GET /presets`，将返回的列表展示为缩略图网格。
2. **选择明星**：
   - 用户点击某个预设卡片，即将其设为 `selectedPreset`，并高亮。
3. **上传图片**：
   - 支持点击上传或拖拽到上传区域。
   - 对文件类型与大小做前端校验（仅允许图片、小于 10MB）。
   - 使用 `URL.createObjectURL` 显示预览图。
4. **发起融合**：
   - 点击「生成融合效果」会构造 `FormData`，附带图片和 `preset_id`，发送到 `POST /mix`。
   - 显示加载状态（按钮禁用 + 文案提示）。
5. **展示结果**：
   - 收到结果后将 `result_url` 显示为图片。
   - 提供「下载图片」与「重新合成」按钮。

### 错误处理

- 顶层使用 `ErrorBoundary` 捕获 React 渲染报错，避免页面白屏。
- 通过错误提示条显示：
  - 后端连接失败（例如 FastAPI 未启动）。
  - 接口返回错误信息（例如未检测到人脸）。

## 部署建议

- **开发环境**：本地直接 `python main.py` + `npm run dev` 即可。
- **生产环境**（示例思路）：
  - 使用 `uvicorn` + `nginx` 部署 FastAPI 后端。
  - 使用 `npm run build` 产出的静态文件部署到任意静态托管（如 Nginx / Vercel / Netlify）。
  - 若启用 HTTPS 和域名，可将前端通过环境变量 `VITE_API_URL` 指向后端 API 域名。

## 扩展方向

- 人脸识别/对齐算法替换或升级（如 dlib / face-alignment 等）。
- 增加更多参数化控制（如融合权重、只融合五官或轮廓）。
- 增加多语言国际化支持（i18n）。
- 引入自动化测试（pytest、React Testing Library、Playwright 等）。
