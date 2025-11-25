# MixFace 微信小程序

这是 MixFace 人脸融合应用的微信小程序版本。

## 功能特性

- 🎭 **人脸融合** - 与明星照片融合，生成独特效果
- 📅 **每日签到** - 签到获取积分，连续签到有额外奖励
- 👑 **VIP会员** - 更多使用次数，专属特权
- 🤖 **AI评语** - AI 智能分析融合效果
- 📤 **一键分享** - 分享给朋友或朋友圈

## 项目结构

```
miniprogram/
├── app.js              # 小程序入口
├── app.json            # 全局配置
├── app.wxss            # 全局样式
├── pages/
│   ├── index/          # 首页（融合功能）
│   ├── user/           # 用户中心
│   ├── vip/            # 会员页面
│   └── result/         # 结果展示
├── components/         # 自定义组件
├── utils/              # 工具函数
└── assets/             # 静态资源
```

## 使用说明

### 1. 配置 AppID

在 `project.config.json` 中替换 `appid` 为你的小程序 AppID：

```json
{
  "appid": "你的小程序AppID"
}
```

### 2. 配置后端地址

在 `app.js` 中修改 `apiUrl` 为你的后端服务地址：

```javascript
globalData: {
  apiUrl: 'https://your-api-domain.com',
}
```

### 3. 导入项目

1. 打开微信开发者工具
2. 选择"导入项目"
3. 选择 `miniprogram` 目录
4. 填入你的 AppID

### 4. 开发调试

- 在开发者工具中预览和调试
- 可以使用"真机调试"功能在手机上测试

## 后端 API 要求

小程序需要以下后端 API：

| 接口 | 方法 | 说明 |
|------|------|------|
| `/presets` | GET | 获取明星预设列表 |
| `/mix` | POST | 上传图片进行融合 |
| `/api/wechat/login` | POST | 微信登录 |
| `/api/checkin/` | POST | 每日签到 |
| `/api/checkin/status` | GET | 签到状态 |
| `/api/vip/packages` | GET | 会员套餐 |
| `/api/vip/status` | GET | 会员状态 |
| `/api/vip/purchase` | POST | 购买会员 |

## 注意事项

1. **域名配置**：需要在小程序管理后台配置合法域名
2. **HTTPS**：小程序要求所有请求使用 HTTPS
3. **图片域名**：需要配置图片下载域名白名单
4. **微信支付**：如需支付功能，需要开通微信支付商户号

## 发布上线

1. 在开发者工具中点击"上传"
2. 登录小程序管理后台
3. 提交审核
4. 审核通过后发布

---

© 2024 MixFace
