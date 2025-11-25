# MixFace 部署指南

本文档介绍如何将 MixFace 部署到生产环境。

## 部署方式

- [Docker 部署](#docker-部署)（推荐）
- [手动部署](#手动部署)

---

## Docker 部署

### 1. 创建 Dockerfile

后端 `backend/Dockerfile`:

```dockerfile
FROM python:3.11-slim
WORKDIR /app
RUN apt-get update && apt-get install -y libgl1-mesa-glx libglib2.0-0
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
RUN mkdir -p uploads results
EXPOSE 8000
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### 2. docker-compose.yml

```yaml
version: '3.8'
services:
  backend:
    build: ./backend
    ports:
      - "8000:8000"
    volumes:
      - ./backend/uploads:/app/uploads
      - ./backend/results:/app/results
    environment:
      - SECRET_KEY=${SECRET_KEY}
      - HF_API_TOKEN=${HF_API_TOKEN}
    restart: unless-stopped

  frontend:
    build: ./frontend
    ports:
      - "80:80"
    depends_on:
      - backend
```

### 3. 启动

```bash
docker-compose up -d
```

---

## 手动部署

### 后端

```bash
cd backend
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt gunicorn
gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker -b 0.0.0.0:8000
```

### 前端

```bash
cd frontend
npm ci && npm run build
# 将 dist 目录部署到 Nginx
```

### Nginx 配置

```nginx
server {
    listen 80;
    server_name your-domain.com;
    
    location / {
        root /var/www/mixface;
        try_files $uri /index.html;
    }
    
    location /api/ {
        proxy_pass http://127.0.0.1:8000;
    }
    
    location /mix {
        proxy_pass http://127.0.0.1:8000;
        client_max_body_size 15M;
    }
}
```

---

## 环境变量

| 变量 | 说明 | 必填 |
|------|------|------|
| SECRET_KEY | JWT 密钥 | ✅ |
| HF_API_TOKEN | HuggingFace Token | ❌ |
| DATABASE_URL | 数据库连接 | ❌ |
