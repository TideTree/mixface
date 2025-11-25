# MixFace API 文档

本文档详细描述了 MixFace 后端提供的所有 API 接口。

## 基础信息

- **Base URL**: `http://localhost:8000`
- **认证方式**: JWT Bearer Token
- **响应格式**: JSON

## 目录

- [公共接口](#公共接口)
- [用户认证](#用户认证)
- [人脸融合](#人脸融合)
- [签到系统](#签到系统)
- [会员系统](#会员系统)
- [AI 功能](#ai-功能)
- [错误处理](#错误处理)

---

## 公共接口

### 获取明星预设列表

获取所有可用的明星预设图片。

```http
GET /presets
```

**响应示例**:

```json
[
  {
    "id": "star1",
    "name": "明星A",
    "url": "/assets/presets/star1.jpg"
  },
  {
    "id": "star2", 
    "name": "明星B",
    "url": "/assets/presets/star2.jpg"
  }
]
```

### 获取统计数据

获取平台统计信息。

```http
GET /stats
```

**响应示例**:

```json
{
  "total_mixes": 12580,
  "total_users": 3200,
  "today_mixes": 156
}
```

### 健康检查

检查服务是否正常运行。

```http
GET /health
```

**响应示例**:

```json
{
  "status": "healthy",
  "version": "2.0.0",
  "timestamp": "2024-11-25T10:30:00Z"
}
```

---

## 用户认证

### 用户注册

创建新用户账号。

```http
POST /api/users/register
Content-Type: application/json
```

**请求参数**:

| 参数 | 类型 | 必填 | 描述 |
|------|------|------|------|
| username | string | ✅ | 用户名，3-20 字符 |
| email | string | ✅ | 邮箱地址 |
| password | string | ✅ | 密码，至少 6 字符 |

**请求示例**:

```json
{
  "username": "testuser",
  "email": "test@example.com",
  "password": "password123"
}
```

**响应示例**:

```json
{
  "id": 1,
  "username": "testuser",
  "email": "test@example.com",
  "points": 0,
  "is_vip": false,
  "created_at": "2024-11-25T10:30:00Z"
}
```

**错误响应**:

| 状态码 | 描述 |
|--------|------|
| 400 | 用户名或邮箱已存在 |
| 422 | 参数验证失败 |

### 用户登录

使用用户名和密码登录。

```http
POST /api/users/login
Content-Type: application/json
```

**请求参数**:

| 参数 | 类型 | 必填 | 描述 |
|------|------|------|------|
| username | string | ✅ | 用户名 |
| password | string | ✅ | 密码 |

**请求示例**:

```json
{
  "username": "testuser",
  "password": "password123"
}
```

**响应示例**:

```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "user": {
    "id": 1,
    "username": "testuser",
    "email": "test@example.com",
    "points": 100,
    "is_vip": true,
    "vip_expire_at": "2025-01-25T00:00:00Z"
  }
}
```

### 获取当前用户信息

获取当前登录用户的详细信息。

```http
GET /api/users/me
Authorization: Bearer <token>
```

**响应示例**:

```json
{
  "id": 1,
  "username": "testuser",
  "email": "test@example.com",
  "points": 150,
  "is_vip": true,
  "vip_level": 2,
  "vip_expire_at": "2025-01-25T00:00:00Z",
  "total_mix_count": 28,
  "daily_mix_count": 3,
  "created_at": "2024-11-20T08:00:00Z"
}
```

### 微信登录（小程序）

使用微信 code 登录。

```http
POST /api/wechat/login
Content-Type: application/json
```

**请求参数**:

| 参数 | 类型 | 必填 | 描述 |
|------|------|------|------|
| code | string | ✅ | 微信登录凭证 |

**请求示例**:

```json
{
  "code": "0a3xxx..."
}
```

---

## 人脸融合

### 执行人脸融合

上传照片并与明星预设进行融合。

```http
POST /mix
Content-Type: multipart/form-data
Authorization: Bearer <token>  # 可选，登录用户可获得更多功能
```

**请求参数**:

| 参数 | 类型 | 必填 | 描述 |
|------|------|------|------|
| file | file | ✅ | 用户照片，支持 jpg/png，最大 10MB |
| preset_id | string | ✅ | 明星预设 ID |
| alpha | float | ❌ | 融合程度 0-1，默认 0.5 |
| beautify | float | ❌ | 美颜强度 0-2，默认 1.0 |
| with_ai_comment | bool | ❌ | 是否生成 AI 评语，默认 false |

**请求示例** (使用 curl):

```bash
curl -X POST "http://localhost:8000/mix" \
  -H "Authorization: Bearer <token>" \
  -F "file=@photo.jpg" \
  -F "preset_id=star1" \
  -F "alpha=0.6" \
  -F "beautify=1.2" \
  -F "with_ai_comment=true"
```

**响应示例**:

```json
{
  "result_url": "/results/mix_20241125_abc123.jpg",
  "ai_comment": "融合效果非常自然，眼神中带着明星的魅力，同时保留了你的特点。整体气质提升很大！",
  "ai_score": 8.5,
  "style_tags": ["自然", "和谐", "明星范"],
  "remaining_uses": 2,
  "record_id": 156
}
```

**错误响应**:

| 状态码 | 描述 |
|--------|------|
| 400 | 图片格式不支持或大小超限 |
| 404 | 预设不存在 |
| 429 | 今日次数已用完 |
| 500 | 融合处理失败 |

### 获取融合记录

获取当前用户的融合历史记录。

```http
GET /api/mix/records
Authorization: Bearer <token>
```

**查询参数**:

| 参数 | 类型 | 必填 | 描述 |
|------|------|------|------|
| limit | int | ❌ | 每页数量，默认 20 |
| offset | int | ❌ | 偏移量，默认 0 |

**响应示例**:

```json
{
  "records": [
    {
      "id": 156,
      "result_url": "/results/mix_20241125_abc123.jpg",
      "preset_id": "star1",
      "ai_comment": "融合效果很好...",
      "ai_score": 8.5,
      "created_at": "2024-11-25T10:30:00Z"
    }
  ],
  "total": 28,
  "has_more": true
}
```

---

## 签到系统

### 执行签到

执行每日签到，获取积分奖励。

```http
POST /api/checkin/
Authorization: Bearer <token>
```

**响应示例**:

```json
{
  "success": true,
  "points_earned": 15,
  "total_points": 165,
  "consecutive_days": 3,
  "bonus_message": "连续签到3天，额外奖励5积分！"
}
```

**错误响应**:

| 状态码 | 描述 |
|--------|------|
| 400 | 今日已签到 |
| 401 | 未登录 |

### 获取签到状态

获取当前用户的签到状态。

```http
GET /api/checkin/status
Authorization: Bearer <token>
```

**响应示例**:

```json
{
  "today_checked": false,
  "consecutive_days": 2,
  "total_checkin_days": 15,
  "next_bonus_days": 3,
  "next_bonus_points": 5
}
```

### 获取签到日历

获取本月签到日历。

```http
GET /api/checkin/calendar
Authorization: Bearer <token>
```

**查询参数**:

| 参数 | 类型 | 必填 | 描述 |
|------|------|------|------|
| year | int | ❌ | 年份，默认当前年 |
| month | int | ❌ | 月份，默认当前月 |

**响应示例**:

```json
{
  "year": 2024,
  "month": 11,
  "checkin_days": [1, 2, 5, 6, 7, 10, 11, 12, 15]
}
```

---

## 会员系统

### 获取会员套餐

获取所有可购买的会员套餐。

```http
GET /api/vip/packages
```

**响应示例**:

```json
[
  {
    "type": 1,
    "name": "月卡会员",
    "price": 19.9,
    "original_price": 29.9,
    "days": 30,
    "daily_uses": 30,
    "features": [
      "每日30次高清融合",
      "AI智能评语",
      "专属VIP标识"
    ]
  },
  {
    "type": 2,
    "name": "季卡会员",
    "price": 49.9,
    "original_price": 89.7,
    "days": 90,
    "daily_uses": 50,
    "features": [
      "每日50次高清融合",
      "AI智能评语",
      "AI风格迁移(5种)"
    ]
  }
]
```

### 获取会员状态

获取当前用户的会员状态。

```http
GET /api/vip/status
Authorization: Bearer <token>
```

**响应示例**:

```json
{
  "is_vip": true,
  "vip_level": 2,
  "vip_level_name": "季卡会员",
  "expire_at": "2025-02-25T00:00:00Z",
  "days_remaining": 92,
  "daily_uses": 50,
  "today_used": 3
}
```

### 购买会员

创建会员购买订单。

```http
POST /api/vip/purchase
Authorization: Bearer <token>
Content-Type: application/json
```

**请求参数**:

| 参数 | 类型 | 必填 | 描述 |
|------|------|------|------|
| vip_type | int | ✅ | 套餐类型 1/2/3 |
| pay_method | string | ✅ | 支付方式 wechat/alipay |

**请求示例**:

```json
{
  "vip_type": 2,
  "pay_method": "wechat"
}
```

**响应示例**:

```json
{
  "order_no": "VIP20241125103000001",
  "vip_type": 2,
  "price": 49.9,
  "pay_method": "wechat",
  "created_at": "2024-11-25T10:30:00Z"
}
```

### 积分兑换会员

使用积分兑换会员时长。

```http
POST /api/vip/use-points
Authorization: Bearer <token>
```

**查询参数**:

| 参数 | 类型 | 必填 | 描述 |
|------|------|------|------|
| days | int | ✅ | 兑换天数 |

**响应示例**:

```json
{
  "success": true,
  "message": "成功兑换7天会员",
  "points_used": 140,
  "remaining_points": 60,
  "new_expire_at": "2025-03-04T00:00:00Z"
}
```

---

## AI 功能

### 图像分析

使用 AI 分析图像内容。

```http
POST /api/ai/analyze
Authorization: Bearer <token>
Content-Type: multipart/form-data
```

**请求参数**:

| 参数 | 类型 | 必填 | 描述 |
|------|------|------|------|
| file | file | ✅ | 要分析的图片 |

**响应示例**:

```json
{
  "description": "一位年轻女性的自拍照，面带微笑，光线充足",
  "tags": ["人像", "微笑", "自拍"],
  "face_detected": true,
  "quality_score": 8.2
}
```

### 风格迁移

将图片转换为艺术风格。

```http
POST /api/ai/style-transfer
Authorization: Bearer <token>
Content-Type: multipart/form-data
```

**请求参数**:

| 参数 | 类型 | 必填 | 描述 |
|------|------|------|------|
| file | file | ✅ | 原始图片 |
| style | string | ✅ | 风格类型 |

**支持的风格**:

| 风格 | 描述 | VIP 等级 |
|------|------|----------|
| cartoon | 卡通风格 | 免费 |
| sketch | 素描风格 | 免费 |
| oil_painting | 油画风格 | VIP |
| anime | 动漫风格 | VIP |
| watercolor | 水彩风格 | VIP |
| pop_art | 波普艺术 | VIP |
| cyberpunk | 赛博朋克 | 年卡 |
| vintage | 复古风格 | 年卡 |

**响应示例**:

```json
{
  "result_url": "/results/style_20241125_xyz789.jpg",
  "style": "anime",
  "processing_time": 2.5
}
```

### AI 评语生成

为融合结果生成 AI 评语。

```http
POST /api/ai/comment
Authorization: Bearer <token>
Content-Type: multipart/form-data
```

**请求参数**:

| 参数 | 类型 | 必填 | 描述 |
|------|------|------|------|
| file | file | ✅ | 融合结果图片 |

**响应示例**:

```json
{
  "comment": "这张融合照片展现了独特的魅力，明星的气质与你的特点完美结合。眼神深邃有神，整体效果非常和谐自然。",
  "score": 8.7,
  "tags": ["自然", "和谐", "明星范", "眼神有戏"]
}
```

---

## 错误处理

所有错误响应遵循统一格式：

```json
{
  "detail": "错误描述信息"
}
```

### 通用错误码

| 状态码 | 描述 |
|--------|------|
| 400 | 请求参数错误 |
| 401 | 未认证或 Token 过期 |
| 403 | 权限不足 |
| 404 | 资源不存在 |
| 422 | 数据验证失败 |
| 429 | 请求过于频繁 |
| 500 | 服务器内部错误 |

### 业务错误示例

```json
// 今日次数用完
{
  "detail": "今日免费次数已用完，请明天再来或开通VIP"
}

// 积分不足
{
  "detail": "积分不足，需要140积分，当前只有60积分"
}

// VIP 权限不足
{
  "detail": "此功能需要季卡会员或以上等级"
}
```

---

## 附录

### 认证 Token 使用

所有需要认证的接口，需要在请求头中携带 Token：

```http
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

### 文件上传限制

- 支持格式：jpg, jpeg, png
- 最大文件大小：10MB
- 建议分辨率：至少 512x512

### 速率限制

- 未登录用户：每分钟 10 次请求
- 普通用户：每分钟 30 次请求
- VIP 用户：每分钟 60 次请求
