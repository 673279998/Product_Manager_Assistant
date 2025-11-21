# 实施任务列表

- [x] 1. 项目初始化和基础架构搭建





  - 创建项目目录结构（frontend、backend、data）
  - 初始化Git仓库和.gitignore配置
  - 创建README.md文档，包含项目说明和运行指南
  - _需求: 所有需求的基础_

- [x] 1.1 后端项目初始化


  - 创建backend目录和Python虚拟环境
  - 创建requirements.txt，包含FastAPI、SQLAlchemy、cryptography、openai、anthropic、mcp等依赖
  - 创建backend/app目录结构（api、services、models、schemas、core）
  - 创建main.py作为FastAPI应用入口
  - _需求: 所有后端需求的基础_


- [x] 1.2 前端项目初始化

  - 使用Vite创建React + TypeScript项目
  - 安装TailwindCSS、React Router、Zustand、React Query、Axios等依赖
  - 创建src目录结构（components、pages、stores、services、types、utils）
  - 配置Vite和TailwindCSS
  - _需求: 所有前端需求的基础_

- [x] 2. 数据库和配置管理核心功能





  - 实现SQLite数据库连接和SQLAlchemy配置
  - 创建所有数据模型（projects、analyses、innovations、documents、history、favorites、favorite_folders）
  - 实现配置文件加密存储功能（使用cryptography的Fernet）
  - 创建配置管理服务，支持读取和写入加密配置
  - _需求: 1.6, 2.3_


- [x] 2.1 数据库模型定义

  - 创建SQLAlchemy模型类对应所有7个数据表
  - 定义表关系和外键约束
  - 实现UUID主键生成
  - 添加时间戳自动更新
  - _需求: 2.3, 3.4, 4.4, 5.4, 8.4, 10.1, 10.3_

- [x] 2.2 配置加密和管理


  - 实现Fernet加密密钥生成（基于机器特征）
  - 创建ConfigService类处理配置的加密存储和读取
  - 实现config.json的结构化读写
  - 添加配置验证逻辑
  - _需求: 1.6_

- [x] 3. LLM服务层实现





  - 创建LLMService类，支持多提供商管理
  - 实现OpenAI客户端初始化和调用（支持自定义base_url）
  - 实现Anthropic客户端初始化和调用（支持自定义base_url）
  - 实现统一的generate接口，根据api_type自动路由
  - 实现流式生成接口（stream_generate）
  - 添加提供商列表查询功能
  - _需求: 1.1, 1.2, 1.3, 1.7, 1.8_


- [x] 3.1 OpenAI格式API集成

  - 实现_generate_openai方法处理OpenAI格式的API调用
  - 实现_stream_openai方法处理流式响应
  - 支持system_prompt和temperature参数
  - 添加错误处理和重试机制
  - _需求: 1.2, 1.3_


- [x] 3.2 Anthropic格式API集成

  - 实现_generate_anthropic方法处理Anthropic格式的API调用
  - 实现_stream_anthropic方法处理流式响应
  - 支持system_prompt和max_tokens参数
  - 添加错误处理和重试机制
  - _需求: 1.2, 1.3_

- [x] 4. MCP客户端集成





  - 创建MCPClient类，管理MCP服务器连接
  - 实现MCP服务器启动和stdio连接（使用mcp Python SDK）
  - 实现call_tool方法调用MCP工具
  - 实现list_all_tools和list_search_tools方法
  - 添加MCP服务器状态管理和错误处理
  - _需求: 1.5, 1.9, 1.10_

- [x] 4.1 MCP服务器连接管理


  - 实现_connect_server方法，使用StdioServerParameters启动服务器
  - 处理uvx和npx命令执行
  - 实现服务器会话初始化
  - 添加连接超时和重连机制
  - _需求: 1.5_

- [x] 5. 搜索服务层实现





  - 创建SearchService类，支持多搜索提供商
  - 实现SerpAPI集成（可选）
  - 实现Tavily API集成（可选）
  - 实现MCP搜索工具调用
  - 实现自动选择可用搜索提供商的逻辑
  - 实现搜索结果格式化供LLM使用
  - _需求: 1.4, 1.5, 1.9, 3.1, 4.1, 6.1, 7.1_

- [x] 5.1 MCP搜索集成


  - 实现_search_via_mcp方法
  - 识别和调用MCP服务器的搜索工具
  - 解析MCP搜索结果为统一格式
  - 处理不同MCP搜索工具的参数差异
  - _需求: 1.5, 3.1, 4.1_

- [x] 6. 配置管理API实现





  - 创建/api/config/llm路由（GET、POST、PUT）
  - 实现LLM提供商配置的增删改查
  - 实现API密钥验证功能（POST /api/config/llm/validate）
  - 创建/api/config/search路由配置传统搜索API
  - 创建/api/config/mcp路由管理MCP服务器
  - 实现GET /api/config/mcp/tools列出所有MCP工具
  - _需求: 1.1, 1.2, 1.3, 1.4, 1.5, 1.7, 1.8, 1.9, 1.10_

- [x] 6.1 LLM配置API


  - 实现添加/更新LLM提供商的API端点
  - 实现提供商列表查询
  - 实现默认提供商设置
  - 实现API密钥验证（调用实际API测试连接）
  - 添加Pydantic模式验证请求数据
  - _需求: 1.1, 1.2, 1.3, 1.7, 1.8_



- [x] 6.2 MCP配置API


  - 实现MCP服务器配置的增删改查
  - 实现MCP工具列表查询
  - 实现MCP服务器连接测试
  - 添加配置验证和错误提示
  - _需求: 1.5, 1.9, 1.10_

- [x] 7. 产品项目管理功能





  - 创建Project数据模型和Pydantic模式
  - 实现/api/projects路由（GET、POST、PUT、DELETE）
  - 实现项目CRUD操作的服务层逻辑
  - 添加项目状态管理
  - 实现删除确认逻辑
  - _需求: 2.1, 2.2, 2.4, 2.5_


- [x] 7.1 项目API端点

  - 实现GET /api/projects获取所有项目
  - 实现POST /api/projects创建新项目
  - 实现GET /api/projects/{id}获取项目详情
  - 实现PUT /api/projects/{id}更新项目
  - 实现DELETE /api/projects/{id}删除项目
  - _需求: 2.1, 2.2, 2.4, 2.5_

- [x] 8. 分析服务实现





  - 创建AnalysisService类整合LLM和搜索服务
  - 实现市场趋势分析功能（analyze_market_trends）
  - 实现竞品分析功能（analyze_competitor）
  - 实现消费者洞察分析（analyze_consumer_insights）
  - 实现成分研究功能（analyze_ingredient）
  - 实现分析结果的结构化解析
  - _需求: 3.1, 3.2, 3.3, 4.1, 4.2, 6.1, 6.2, 7.1, 7.2_

- [x] 8.1 市场趋势分析


  - 实现搜索查询构建（基于用户输入）
  - 实现提示词模板（market analysis prompt）
  - 调用搜索服务获取数据
  - 调用LLM服务生成分析报告
  - 解析和结构化分析结果（summary、key_trends、opportunities、risks）
  - 保存分析结果到数据库
  - _需求: 3.1, 3.2, 3.3, 3.4_

- [x] 8.2 竞品分析

  - 实现竞品信息搜索
  - 实现竞品分析提示词模板
  - 生成竞品对比表格
  - 生成竞争策略建议
  - 保存分析结果
  - _需求: 4.1, 4.2, 4.3, 4.4_

- [x] 8.3 消费者洞察分析

  - 实现目标人群数据搜索
  - 实现消费者分析提示词模板
  - 生成消费者画像
  - 生成产品开发建议
  - 保存分析结果
  - _需求: 7.1, 7.2, 7.3, 7.4_

- [x] 8.4 成分研究功能

  - 实现成分信息搜索
  - 实现成分分析提示词模板
  - 生成配方建议
  - 标注过敏原和法规限制
  - 保存分析结果
  - _需求: 6.1, 6.2, 6.3, 6.4_

- [x] 9. 分析API端点实现





  - 创建POST /api/analysis/market-trends路由
  - 创建POST /api/analysis/competitor路由
  - 创建POST /api/analysis/consumer-insights路由
  - 创建POST /api/analysis/ingredient路由
  - 实现分析请求的参数验证
  - 实现异步分析处理和超时控制
  - _需求: 3.1, 3.2, 3.5, 4.1, 4.2, 6.1, 6.2, 7.1, 7.2_

- [x] 10. 产品创新建议功能





  - 创建InnovationService类
  - 实现创新建议生成逻辑（至少3个方向）
  - 实现创新建议的详细描述生成
  - 实现创新建议评分和备注功能
  - 创建POST /api/innovation/generate路由
  - 创建POST /api/innovation/{id}/rate路由
  - _需求: 5.1, 5.2, 5.3, 5.4_

- [x] 10.1 创新建议生成


  - 实现创新提示词模板
  - 调用LLM生成多个创新方向
  - 解析和结构化创新建议
  - 保存创新建议到数据库
  - _需求: 5.1, 5.2, 5.3, 5.4_

- [x] 11. 文档生成功能





  - 创建DocumentService类
  - 定义文档模板（产品简报、市场分析报告、产品规格书）
  - 实现基于模板的文档生成
  - 实现Markdown导出
  - 实现PDF导出（使用reportlab）
  - 实现Word导出（使用python-docx）
  - 创建GET /api/documents/templates路由
  - 创建POST /api/documents/generate路由
  - 创建POST /api/documents/export路由
  - _需求: 8.1, 8.2, 8.3, 8.4_

- [x] 11.1 文档模板和生成


  - 创建文档模板定义
  - 实现模板变量替换
  - 调用LLM填充文档内容
  - 实现文档编辑功能
  - 保存文档到数据库
  - _需求: 8.1, 8.2, 8.3_

- [x] 11.2 文档导出功能


  - 实现Markdown格式导出
  - 实现PDF格式导出
  - 实现Word格式导出
  - 实现文件保存到本地文件系统
  - _需求: 8.4_

- [x] 12. 历史记录和收藏功能





  - 实现历史记录自动保存逻辑
  - 创建GET /api/history路由
  - 实现收藏功能（POST /api/favorites）
  - 实现收藏夹管理（POST /api/favorites/folders）
  - 创建GET /api/favorites路由
  - 创建DELETE /api/favorites/{id}路由
  - _需求: 10.1, 10.2, 10.3, 10.4_

- [x] 12.1 历史记录功能


  - 在分析服务中添加历史记录保存
  - 实现历史记录查询（按时间倒序）
  - 实现历史记录过滤和搜索
  - _需求: 10.1, 10.2_

- [x] 12.2 收藏管理功能


  - 实现收藏添加和删除
  - 实现收藏夹创建和管理
  - 实现收藏项分类
  - _需求: 10.3, 10.4_

- [x] 13. 数据导入导出功能





  - 实现单个项目导出为JSON
  - 实现所有项目导出为压缩包
  - 实现项目数据导入
  - 实现导入数据验证和预览
  - 创建POST /api/export/project/{id}路由
  - 创建POST /api/export/all路由
  - 创建POST /api/import路由
  - _需求: 9.1, 9.2, 9.3, 9.4_

- [x] 14. 前端基础组件开发




  - 创建Layout组件（导航栏、侧边栏）
  - 创建Button、Input、Select等基础UI组件
  - 创建Loading和Error状态组件
  - 创建Modal对话框组件
  - 创建Toast通知组件
  - 配置React Router路由
  - _需求: 所有前端需求的基础_

- [x] 15. 设置页面开发





  - 创建SettingsPage组件
  - 实现LLM提供商配置表单
  - 实现搜索提供商配置表单
  - 实现MCP服务器配置表单
  - 实现API密钥验证UI
  - 实现提供商列表展示
  - 实现默认提供商选择
  - 集成配置API调用
  - _需求: 1.1, 1.2, 1.3, 1.4, 1.5, 1.7, 1.8, 1.9, 1.10_

- [x] 15.1 LLM提供商配置UI


  - 创建LLM提供商添加/编辑表单
  - 实现提供商列表展示
  - 实现API密钥验证按钮和状态显示
  - 实现提供商启用/禁用切换
  - _需求: 1.1, 1.2, 1.3, 1.7, 1.8_

- [x] 15.2 MCP配置UI


  - 创建MCP服务器配置表单
  - 实现MCP工具列表展示
  - 实现MCP服务器测试连接
  - 添加配置示例和帮助文档
  - _需求: 1.5, 1.9, 1.10_

- [x] 16. 项目管理页面开发





  - 创建ProjectsPage组件
  - 创建ProjectCard组件展示项目卡片
  - 实现项目列表展示
  - 实现项目创建表单
  - 实现项目编辑功能
  - 实现项目删除确认对话框
  - 实现项目详情视图
  - 集成项目管理API
  - _需求: 2.1, 2.2, 2.4, 2.5_

- [x] 17. 分析工具页面开发





  - 创建AnalysisPage组件
  - 创建分析类型选择器（市场趋势、竞品、消费者、成分）
  - 创建AnalysisForm组件（输入查询和参数）
  - 创建ResultDisplay组件展示分析结果
  - 实现LLM提供商选择器
  - 实现分析进度指示器
  - 实现分析结果保存到项目
  - 集成分析API调用
  - _需求: 3.1, 3.2, 3.3, 3.4, 3.5, 4.1, 4.2, 4.3, 4.4, 6.1, 6.2, 6.3, 6.4, 7.1, 7.2, 7.3, 7.4_

- [x] 17.1 市场趋势分析UI


  - 创建市场趋势分析表单
  - 实现查询输入和提交
  - 实现分析结果展示（summary、trends、opportunities、risks）
  - 实现结果保存功能
  - _需求: 3.1, 3.2, 3.3, 3.4, 3.5_

- [x] 17.2 竞品分析UI


  - 创建竞品分析表单
  - 实现竞品对比表格展示
  - 实现竞争策略建议展示
  - _需求: 4.1, 4.2, 4.3, 4.4_

- [x] 17.3 消费者洞察UI


  - 创建消费者洞察表单
  - 实现消费者画像展示
  - 实现产品开发建议展示
  - _需求: 7.1, 7.2, 7.3, 7.4_

- [x] 17.4 成分研究UI


  - 创建成分研究表单
  - 实现成分信息展示
  - 实现配方建议展示
  - 实现过敏原和法规提示
  - _需求: 6.1, 6.2, 6.3, 6.4_

- [x] 18. 创新建议页面开发





  - 创建InnovationPage组件
  - 创建创新建议生成表单
  - 实现创新建议卡片展示
  - 实现创新建议评分UI
  - 实现创新建议备注功能
  - 集成创新API调用
  - _需求: 5.1, 5.2, 5.3, 5.4_

- [x] 19. 文档生成页面开发





  - 创建DocumentsPage组件
  - 实现文档模板选择器
  - 创建文档生成表单
  - 创建MarkdownEditor组件
  - 实现文档编辑功能
  - 实现文档导出对话框（选择格式）
  - 集成文档API调用
  - _需求: 8.1, 8.2, 8.3, 8.4_

- [x] 20. 历史记录和收藏页面开发





  - 创建HistoryPage组件
  - 实现历史记录列表展示
  - 实现历史记录搜索和过滤
  - 实现收藏按钮和状态
  - 实现收藏夹管理UI
  - 实现收藏项分类展示
  - 集成历史和收藏API
  - _需求: 10.1, 10.2, 10.3, 10.4_

- [x] 21. 仪表盘页面开发





  - 创建DashboardPage组件
  - 实现最近项目展示
  - 实现快速操作入口
  - 实现统计信息展示（项目数、分析数等）
  - 实现最近分析结果展示
  - _需求: 所有需求的汇总展示_

- [x] 22. 数据导入导出UI开发





  - 在设置页面添加导入导出功能
  - 实现项目导出按钮和选项
  - 实现全部导出功能
  - 实现导入文件选择和上传
  - 实现导入预览对话框
  - 集成导入导出API
  - _需求: 9.1, 9.2, 9.3, 9.4_

- [x] 23. 状态管理实现





  - 使用Zustand创建全局状态store
  - 实现配置状态管理（LLM提供商、搜索提供商）
  - 实现项目状态管理
  - 实现用户偏好状态管理
  - 使用React Query管理服务端状态和缓存
  - _需求: 所有前端需求_

- [x] 24. API服务层实现





  - 创建Axios实例和拦截器
  - 实现所有API调用函数（config、projects、analysis、innovation、documents、history、favorites、import/export）
  - 实现错误处理和重试逻辑
  - 实现请求取消功能
  - _需求: 所有前端需求_

- [x] 25. 错误处理和用户反馈





  - 实现全局错误处理
  - 实现Toast通知系统
  - 实现Loading状态管理
  - 实现错误边界组件
  - 实现友好的错误提示信息
  - _需求: 所有需求_

- [x] 26. 性能优化





  - 实现React组件懒加载
  - 实现虚拟滚动（长列表）
  - 实现防抖和节流
  - 配置React Query缓存策略
  - 优化数据库查询（添加索引）
  - _需求: 所有需求_

- [x] 27. 文档和部署准备





  - 编写README.md（安装、配置、运行指南）
  - 编写API文档
  - 创建环境变量配置示例
  - 编写部署指南
  - 创建启动脚本
  - _需求: 所有需求_
