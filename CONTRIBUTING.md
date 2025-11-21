# 贡献指南

感谢您考虑为食品产品经理助手做出贡献！

## 行为准则

### 我们的承诺

为了营造一个开放和友好的环境，我们承诺：
- 尊重不同的观点和经验
- 优雅地接受建设性批评
- 关注对社区最有利的事情
- 对其他社区成员表示同理心

### 我们的标准

积极行为包括：
- ✅ 使用友好和包容的语言
- ✅ 尊重不同的观点和经验
- ✅ 优雅地接受建设性批评
- ✅ 关注对社区最有利的事情
- ✅ 对其他社区成员表示同理心

不可接受的行为包括：
- ❌ 使用性化的语言或图像
- ❌ 挑衅、侮辱或贬损的评论
- ❌ 人身攻击或政治攻击
- ❌ 公开或私下骚扰
- ❌ 未经许可发布他人的私人信息

## 如何贡献

### 报告Bug

在提交Bug报告之前：
1. 检查[已有Issues](https://github.com/your-repo/issues)，避免重复
2. 确保使用最新版本
3. 尝试在[故障排查](DEPLOYMENT.md#故障排查)中找到解决方案

提交Bug报告时，请包含：
- 📝 清晰的标题和描述
- 🔢 复现步骤
- 💻 您的环境信息（操作系统、Python版本、Node.js版本）
- 📋 相关日志和错误信息
- 📸 截图（如适用）

**Bug报告模板:**
```markdown
## Bug描述
简要描述问题

## 复现步骤
1. 进入 '...'
2. 点击 '...'
3. 滚动到 '...'
4. 看到错误

## 期望行为
描述您期望发生什么

## 实际行为
描述实际发生了什么

## 环境信息
- 操作系统: [例如 Windows 11]
- Python版本: [例如 3.11.0]
- Node.js版本: [例如 20.0.0]
- 浏览器: [例如 Chrome 120]

## 日志
```
粘贴相关日志
```

## 截图
如果适用，添加截图
```

### 建议新功能

在提交功能建议之前：
1. 检查[已有Issues](https://github.com/your-repo/issues)
2. 确保功能符合项目目标
3. 考虑功能的实用性和可维护性

提交功能建议时，请包含：
- 🎯 功能的目的和价值
- 📝 详细的功能描述
- 💡 可能的实现方案
- 🔄 对现有功能的影响

**功能建议模板:**
```markdown
## 功能描述
清晰简洁地描述您想要的功能

## 问题背景
这个功能解决什么问题？

## 建议的解决方案
描述您希望如何实现

## 替代方案
描述您考虑过的其他方案

## 额外信息
添加任何其他相关信息
```

### 提交代码

#### 开发环境设置

1. **Fork项目**
   ```bash
   # 在GitHub上Fork项目
   # 克隆您的Fork
   git clone https://github.com/your-username/food-product-manager-assistant.git
   cd food-product-manager-assistant
   ```

2. **创建开发分支**
   ```bash
   git checkout -b feature/your-feature-name
   ```

3. **设置开发环境**
   ```bash
   # 后端
   cd backend
   python -m venv venv
   source venv/bin/activate  # Windows: venv\Scripts\activate
   pip install -r requirements.txt
   
   # 前端
   cd ../frontend
   npm install
   ```

4. **运行开发服务器**
   ```bash
   # 使用启动脚本
   ./start.sh  # Windows: start.bat
   ```

#### 代码规范

##### Python代码规范

遵循 [PEP 8](https://pep8.org/) 风格指南：

```python
# 好的示例
def analyze_market_trends(
    query: str,
    provider: str,
    project_id: Optional[str] = None
) -> MarketAnalysis:
    """
    分析市场趋势
    
    Args:
        query: 查询内容
        provider: LLM提供商名称
        project_id: 项目ID（可选）
    
    Returns:
        MarketAnalysis: 分析结果
    """
    # 实现代码
    pass
```

**要求:**
- ✅ 使用4个空格缩进
- ✅ 函数和类添加文档字符串
- ✅ 使用类型提示
- ✅ 变量名使用snake_case
- ✅ 类名使用PascalCase
- ✅ 常量使用UPPER_CASE

##### TypeScript/React代码规范

遵循 [Airbnb JavaScript Style Guide](https://github.com/airbnb/javascript)：

```typescript
// 好的示例
interface AnalysisFormProps {
  onSubmit: (data: AnalysisRequest) => void;
  loading?: boolean;
}

export const AnalysisForm: React.FC<AnalysisFormProps> = ({
  onSubmit,
  loading = false
}) => {
  // 组件实现
  return (
    <form onSubmit={handleSubmit}>
      {/* JSX */}
    </form>
  );
};
```

**要求:**
- ✅ 使用2个空格缩进
- ✅ 使用函数组件和Hooks
- ✅ 组件添加TypeScript类型
- ✅ 使用camelCase命名变量和函数
- ✅ 使用PascalCase命名组件
- ✅ 导出组件使用命名导出

#### 提交信息规范

使用 [Conventional Commits](https://www.conventionalcommits.org/) 格式：

```
<类型>(<范围>): <描述>

[可选的正文]

[可选的脚注]
```

**类型:**
- `feat`: 新功能
- `fix`: Bug修复
- `docs`: 文档更新
- `style`: 代码格式（不影响代码运行）
- `refactor`: 重构（既不是新功能也不是Bug修复）
- `perf`: 性能优化
- `test`: 测试相关
- `chore`: 构建过程或辅助工具的变动

**示例:**
```bash
feat(analysis): 添加市场趋势分析功能

- 实现搜索查询构建
- 集成LLM分析
- 添加结果结构化解析

Closes #123
```

#### Pull Request流程

1. **确保代码质量**
   ```bash
   # Python代码检查
   cd backend
   flake8 app/
   mypy app/
   
   # TypeScript代码检查
   cd frontend
   npm run lint
   npm run type-check
   ```

2. **测试您的更改**
   ```bash
   # 后端测试
   cd backend
   pytest
   
   # 前端测试
   cd frontend
   npm run test
   ```

3. **更新文档**
   - 如果添加了新功能，更新相关文档
   - 如果修改了API，更新API文档
   - 如果修改了配置，更新配置指南

4. **提交Pull Request**
   - 推送到您的Fork
   - 在GitHub上创建Pull Request
   - 填写PR模板
   - 等待代码审查

**Pull Request模板:**
```markdown
## 更改类型
- [ ] Bug修复
- [ ] 新功能
- [ ] 重构
- [ ] 文档更新
- [ ] 其他

## 更改描述
清晰描述您的更改

## 相关Issue
Closes #(issue编号)

## 测试
描述您如何测试这些更改

## 截图
如果适用，添加截图

## 检查清单
- [ ] 代码遵循项目规范
- [ ] 已添加必要的文档
- [ ] 已添加测试
- [ ] 所有测试通过
- [ ] 已更新CHANGELOG.md
```

#### 代码审查

所有提交都需要经过代码审查：

**审查者关注点:**
- ✅ 代码质量和可读性
- ✅ 是否遵循项目规范
- ✅ 是否有足够的测试
- ✅ 是否更新了文档
- ✅ 是否有潜在的性能问题
- ✅ 是否有安全隐患

**贡献者职责:**
- 及时响应审查意见
- 根据反馈修改代码
- 保持PR的更新
- 保持友好和专业

### 文档贡献

文档同样重要！您可以：
- 📝 修正拼写或语法错误
- 📖 改进现有文档的清晰度
- ✨ 添加示例和教程
- 🌐 翻译文档到其他语言

### 测试贡献

帮助改进测试覆盖率：
- 🧪 添加单元测试
- 🔄 添加集成测试
- 🎯 添加端到端测试
- 📊 改进测试覆盖率报告

## 开发指南

### 项目结构

```
food-product-manager-assistant/
├── backend/              # 后端应用
│   ├── app/
│   │   ├── api/         # API路由
│   │   ├── services/    # 业务逻辑
│   │   ├── models/      # 数据模型
│   │   ├── schemas/     # Pydantic模式
│   │   └── core/        # 核心配置
│   └── tests/           # 后端测试
├── frontend/            # 前端应用
│   ├── src/
│   │   ├── components/  # React组件
│   │   ├── pages/       # 页面组件
│   │   ├── stores/      # 状态管理
│   │   ├── services/    # API服务
│   │   └── types/       # TypeScript类型
│   └── tests/           # 前端测试
└── docs/                # 文档
```

### 添加新功能

#### 后端新功能

1. **创建数据模型** (`backend/app/models/`)
2. **创建Pydantic模式** (`backend/app/schemas/`)
3. **实现业务逻辑** (`backend/app/services/`)
4. **创建API路由** (`backend/app/api/`)
5. **添加测试** (`backend/tests/`)
6. **更新文档**

#### 前端新功能

1. **定义TypeScript类型** (`frontend/src/types/`)
2. **创建API服务** (`frontend/src/services/`)
3. **创建React组件** (`frontend/src/components/`)
4. **创建页面** (`frontend/src/pages/`)
5. **添加路由** (`frontend/src/App.tsx`)
6. **添加测试** (`frontend/tests/`)
7. **更新文档**

### 调试技巧

#### 后端调试

```python
# 使用Python调试器
import pdb; pdb.set_trace()

# 或使用日志
import logging
logger = logging.getLogger(__name__)
logger.debug("调试信息")
```

#### 前端调试

```typescript
// 使用浏览器开发者工具
console.log('调试信息', data);

// 使用React DevTools
// 安装浏览器扩展
```

### 性能优化

- 使用数据库索引
- 实现缓存策略
- 优化查询
- 使用异步处理
- 代码分割和懒加载

### 安全考虑

- 验证所有输入
- 使用参数化查询防止SQL注入
- 转义输出防止XSS
- 使用HTTPS（生产环境）
- 定期更新依赖

## 发布流程

（仅限维护者）

1. 更新版本号
2. 更新CHANGELOG.md
3. 创建Git标签
4. 构建发布包
5. 发布到GitHub Releases

## 获取帮助

需要帮助？

- 📖 查看[文档](README.md)
- 💬 在[Discussions](https://github.com/your-repo/discussions)提问
- 🐛 在[Issues](https://github.com/your-repo/issues)报告问题

## 许可证

通过贡献，您同意您的贡献将在[MIT License](LICENSE)下授权。

## 致谢

感谢所有贡献者！您的努力让这个项目变得更好。

---

**再次感谢您的贡献！** 🎉
