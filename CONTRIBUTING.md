# 贡献指南 Contributing Guide

感谢你考虑为 MixFace 做出贡献！本文档将帮助你了解如何参与项目开发。

## 📋 目录

- [行为准则](#行为准则)
- [如何贡献](#如何贡献)
- [开发环境设置](#开发环境设置)
- [代码规范](#代码规范)
- [提交规范](#提交规范)
- [Pull Request 流程](#pull-request-流程)

---

## 行为准则

请确保你的行为符合以下准则：

- 尊重所有参与者
- 使用友好和包容的语言
- 接受建设性的批评
- 关注对社区最有利的事情

---

## 如何贡献

### 🐛 报告 Bug

如果你发现了 Bug，请创建一个 Issue 并包含：

1. **Bug 描述** - 简洁清晰地描述问题
2. **复现步骤** - 详细列出复现 Bug 的步骤
3. **预期行为** - 描述你期望发生什么
4. **实际行为** - 描述实际发生了什么
5. **环境信息** - 操作系统、浏览器、Python/Node 版本等
6. **截图** - 如果适用，添加截图帮助解释

### 💡 功能建议

欢迎提出新功能建议！请创建一个 Issue 并包含：

1. **功能描述** - 清晰描述你想要的功能
2. **使用场景** - 说明这个功能解决什么问题
3. **可能的实现方案** - 如果你有想法的话

### 📝 改进文档

文档改进同样重要！你可以：

- 修复错别字或语法错误
- 改进说明的清晰度
- 添加缺失的文档
- 翻译文档

### 🔧 提交代码

1. Fork 这个仓库
2. 创建你的特性分支
3. 编写代码和测试
4. 确保所有测试通过
5. 提交 Pull Request

---

## 开发环境设置

### 后端开发

```bash
# 克隆仓库
git clone https://github.com/your-username/MixFace.git
cd MixFace/backend

# 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt

# 安装开发依赖
pip install pytest pytest-asyncio black flake8 mypy

# 启动开发服务器
uvicorn main:app --reload
```

### 前端开发

```bash
cd MixFace/frontend

# 安装依赖
npm install

# 启动开发服务器
npm run dev

# 代码检查
npm run lint
```

### 小程序开发

1. 下载 [微信开发者工具](https://developers.weixin.qq.com/miniprogram/dev/devtools/download.html)
2. 打开 `miniprogram` 目录
3. 配置项目 AppID

---

## 代码规范

### Python 代码规范

我们使用以下工具确保代码质量：

- **Black** - 代码格式化
- **Flake8** - 代码检查
- **MyPy** - 类型检查

```bash
# 格式化代码
black .

# 检查代码
flake8 .

# 类型检查
mypy .
```

#### Python 代码风格

```python
"""
模块说明文档

这是一个示例模块，展示代码风格规范。
"""

from typing import Optional, List
from pydantic import BaseModel


class UserModel(BaseModel):
    """
    用户数据模型
    
    Attributes:
        id: 用户唯一标识
        username: 用户名
        email: 邮箱地址
    """
    id: int
    username: str
    email: Optional[str] = None


def process_user(user: UserModel) -> dict:
    """
    处理用户数据
    
    Args:
        user: 用户模型实例
        
    Returns:
        处理后的用户字典
        
    Raises:
        ValueError: 当用户名为空时
    """
    if not user.username:
        raise ValueError("用户名不能为空")
    
    return {
        "id": user.id,
        "name": user.username.upper()
    }
```

### JavaScript/React 代码规范

- 使用 ES6+ 语法
- 组件使用函数式组件 + Hooks
- 使用 ESLint + Prettier

```jsx
/**
 * 用户卡片组件
 * 
 * @param {Object} props - 组件属性
 * @param {Object} props.user - 用户数据
 * @param {Function} props.onEdit - 编辑回调
 */
function UserCard({ user, onEdit }) {
  // 状态管理
  const [isLoading, setIsLoading] = useState(false);
  
  // 事件处理
  const handleEdit = async () => {
    setIsLoading(true);
    try {
      await onEdit(user.id);
    } finally {
      setIsLoading(false);
    }
  };
  
  return (
    <div className="user-card">
      <h3>{user.name}</h3>
      <button onClick={handleEdit} disabled={isLoading}>
        {isLoading ? '处理中...' : '编辑'}
      </button>
    </div>
  );
}
```

### 中文注释规范

所有代码应包含清晰的中文注释：

```python
# 好的注释示例
def calculate_blend_ratio(face_points: List[Point]) -> float:
    """
    计算人脸融合比例
    
    根据检测到的人脸关键点位置，计算最佳的融合比例。
    算法考虑了眼睛、鼻子、嘴巴的相对位置。
    
    Args:
        face_points: 人脸关键点列表，包含 468 个点
        
    Returns:
        融合比例值，范围 0.0-1.0
    """
    # 提取眼睛关键点
    left_eye = face_points[33]
    right_eye = face_points[263]
    
    # 计算眼间距
    eye_distance = calculate_distance(left_eye, right_eye)
    
    # 根据眼间距计算融合比例
    ratio = normalize_ratio(eye_distance)
    
    return ratio
```

---

## 提交规范

我们使用 [Conventional Commits](https://www.conventionalcommits.org/) 规范。

### 提交格式

```
<type>(<scope>): <subject>

<body>

<footer>
```

### 类型说明

| 类型 | 说明 |
|------|------|
| `feat` | 新功能 |
| `fix` | Bug 修复 |
| `docs` | 文档更新 |
| `style` | 代码格式（不影响代码运行） |
| `refactor` | 重构（不是新功能也不是修复） |
| `perf` | 性能优化 |
| `test` | 添加测试 |
| `chore` | 构建过程或辅助工具的变动 |

### 示例

```bash
# 新功能
git commit -m "feat(auth): 添加微信登录功能"

# Bug 修复
git commit -m "fix(mix): 修复大图片融合失败的问题"

# 文档
git commit -m "docs: 更新 API 文档"

# 重构
git commit -m "refactor(api): 重构用户认证模块"
```

---

## Pull Request 流程

### 1. 准备工作

- 确保你的代码基于最新的 `main` 分支
- 确保所有测试通过
- 确保代码符合规范

### 2. 创建 PR

```bash
# 创建特性分支
git checkout -b feature/your-feature

# 提交更改
git add .
git commit -m "feat: your feature description"

# 推送到你的 Fork
git push origin feature/your-feature
```

### 3. PR 描述模板

```markdown
## 描述
简要描述这个 PR 做了什么

## 改动类型
- [ ] Bug 修复
- [ ] 新功能
- [ ] 文档更新
- [ ] 重构
- [ ] 其他

## 测试
描述你如何测试这些更改

## 检查清单
- [ ] 代码符合项目规范
- [ ] 已添加必要的注释
- [ ] 已更新相关文档
- [ ] 所有测试通过

## 相关 Issue
关联的 Issue 编号（如果有）
```

### 4. 代码审查

- 维护者会审查你的代码
- 可能会要求修改
- 讨论和迭代直到合并

---

## 🎉 感谢

再次感谢你的贡献！每一个贡献都让 MixFace 变得更好。

如有问题，欢迎在 Issue 或 Discussion 中讨论。
