# MixFace 开发指南

本文档帮助开发者快速上手 MixFace 项目开发。

## 技术栈

### 后端
- **FastAPI** - 高性能 Python Web 框架
- **SQLAlchemy** - ORM 数据库操作
- **MediaPipe** - 人脸关键点检测
- **OpenCV** - 图像处理
- **JWT** - 用户认证

### 前端
- **React 18** - UI 框架
- **Vite 5** - 构建工具
- **Tailwind CSS** - 样式框架
- **Lucide** - 图标库

---

## 本地开发

### 后端

```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# 热重载启动
uvicorn main:app --reload --port 8000
```

### 前端

```bash
cd frontend
npm install
npm run dev
```

---

## 代码结构说明

### 后端核心文件

| 文件 | 说明 |
|------|------|
| `main.py` | 应用入口，路由注册，人脸融合核心逻辑 |
| `database.py` | 数据库连接配置 |
| `models.py` | 数据库模型定义 |
| `schemas.py` | Pydantic 数据模式 |
| `auth.py` | JWT 认证逻辑 |
| `ai_service.py` | HuggingFace AI 服务封装 |

### 前端核心文件

| 文件 | 说明 |
|------|------|
| `App.jsx` | 主应用组件 |
| `api.js` | API 请求封装 |
| `components/` | UI 组件目录 |

---

## 添加新功能

### 1. 添加新 API

```python
# backend/routers/example.py
from fastapi import APIRouter

router = APIRouter(prefix="/api/example", tags=["示例"])

@router.get("/")
async def get_example():
    """获取示例数据"""
    return {"message": "Hello"}
```

在 `main.py` 中注册：

```python
from routers import example
app.include_router(example.router)
```

### 2. 添加新组件

```jsx
// frontend/src/components/Example.jsx
export default function Example({ data }) {
  return (
    <div className="p-4 bg-white rounded-xl">
      <h2>{data.title}</h2>
    </div>
  );
}
```

---

## 调试技巧

### 后端调试

```python
# 使用 print 或 logging
import logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

logger.debug(f"处理请求: {request}")
```

### 前端调试

```javascript
// 使用 React DevTools
// 使用 console.log 查看状态
console.log('当前状态:', state);
```

---

## 测试

### 后端测试

```bash
pip install pytest pytest-asyncio
pytest tests/
```

### 前端测试

```bash
npm run test
```
