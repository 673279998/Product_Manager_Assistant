# Windows 使用指南

Windows用户专用指南，解决常见的Windows特定问题。

## 快速开始

### 推荐方式：使用Windows Terminal

**为什么推荐Windows Terminal？**
- ✅ 自动支持UTF-8编码，无中文乱码
- ✅ 更好的显示效果和性能
- ✅ 支持多标签页
- ✅ 现代化的界面

**安装Windows Terminal：**
1. 打开Microsoft Store
2. 搜索"Windows Terminal"
3. 点击"获取"安装

**使用Windows Terminal运行：**
```powershell
# 打开Windows Terminal
# 导航到项目目录
cd D:\path\to\food-product-manager-assistant

# 运行启动脚本
.\start.bat
```

### 使用CMD运行

如果使用传统CMD，可能会遇到中文乱码问题。

**解决方法：**

**方法1：使用最新版本的start.bat（推荐）**

最新版本的start.bat已经自动设置UTF-8编码：
```batch
chcp 65001 >nul 2>&1
```

只需双击运行即可，无需额外配置。

**方法2：手动设置编码**

如果仍然出现乱码，在运行start.bat之前执行：
```bash
chcp 65001
```

**方法3：创建快捷方式**

1. 右键点击start.bat
2. 选择"创建快捷方式"
3. 右键点击快捷方式，选择"属性"
4. 在"目标"前添加：`cmd /c "chcp 65001 && "`
5. 完整目标示例：
   ```
   cmd /c "chcp 65001 && D:\path\to\start.bat"
   ```
6. 点击"确定"
7. 使用这个快捷方式启动

### 使用PowerShell运行

PowerShell对UTF-8支持更好：

```powershell
# 导航到项目目录
cd D:\path\to\food-product-manager-assistant

# 运行启动脚本
.\start.bat
```

## 常见问题

### 0. 启动后出现黑色窗口？

**问题描述：**
启动后弹出一个或两个黑色CMD窗口，标题为"食品产品经理助手 - 后端"和"食品产品经理助手 - 前端"，但窗口里什么也不显示。

**这是正常的！**

**说明：**
- 这些窗口是**后台服务窗口**，用于运行前后端服务
- 窗口被**最小化**启动，不会干扰您的工作
- 窗口内容被重定向到日志文件，所以看起来是空的
- **不要关闭这些窗口**，否则应用会停止

**窗口说明：**

| 窗口标题 | 用途 | 日志文件 |
|---------|------|---------|
| 食品产品经理助手 - 后端 | 运行Python后端服务 | `logs\backend.log` |
| 食品产品经理助手 - 前端 | 运行Node.js前端服务 | `logs\frontend.log` |

**如何查看实时日志：**

**方法1：打开窗口查看**
1. 在任务栏找到最小化的窗口
2. 点击恢复窗口
3. 虽然窗口是空的，但服务正在运行

**方法2：查看日志文件**
```bash
# 查看后端日志
type logs\backend.log

# 实时监控后端日志（PowerShell）
Get-Content logs\backend.log -Wait -Tail 20

# 查看前端日志
type logs\frontend.log
```

**方法3：使用Windows Terminal**
```powershell
# 在Windows Terminal中打开日志
Get-Content logs\backend.log -Wait
```

**如何隐藏这些窗口：**

窗口已经是最小化启动的。如果您不想看到它们：
1. 在任务栏右键点击窗口
2. 选择"最小化"或直接忽略它们
3. 它们会一直在后台运行

**停止应用：**
```bash
# 运行停止脚本会自动关闭这些窗口
stop.bat
```

### 0.1. 按任意键后应用退出了？

**问题描述：**
启动脚本最后显示"按任意键关闭此窗口"，按键后应用就停止了。

**实际情况：**
**应用并没有停止！** 只是启动脚本窗口关闭了。

**说明：**
- 前后端服务在**独立的后台窗口**中运行（见上面的说明）
- 关闭启动脚本窗口**不会**影响应用运行
- 应用会继续在后台运行

**验证应用仍在运行：**
1. 打开浏览器访问 http://localhost:5173
2. 应用应该正常显示
3. 或者检查任务管理器，应该能看到Python和Node进程
4. 或者在任务栏查看后台服务窗口

**停止应用：**
```bash
# 运行停止脚本
stop.bat
```

### 1. 中文乱码问题

**问题描述：**
双击start.bat后，部分中文显示为乱码或问号（如 `'��拟环境...'`）。

**原因：**
Windows CMD默认使用GBK编码（代码页936），而脚本使用UTF-8编码（代码页65001）。

**解决方案：**

**方法1：使用Windows Terminal（推荐，彻底解决）**
- Windows Terminal自动支持UTF-8
- 无需任何配置
- 从Microsoft Store免费下载

**方法2：使用PowerShell运行**
```powershell
.\start.bat
```

**方法3：确保文件编码正确**
如果仍有乱码，可能是文件编码问题：
1. 用记事本打开start.bat
2. 点击"文件" -> "另存为"
3. 编码选择"UTF-8"（不是UTF-8 BOM）
4. 保存

**验证编码设置：**
```bash
# 查看当前代码页
chcp

# 应该显示：活动代码页: 65001
```

**注意：** 即使有少量乱码，也不影响脚本功能。应用会正常启动。

### 2. 首页显示"加载仪表盘数据失败"

**问题描述：**
打开应用后，首页显示"加载仪表盘数据失败"的错误提示。

**常见原因：**

1. **后端还未完全启动**（最常见）
   - 后端需要5-10秒启动时间
   - 浏览器打开太快

2. **后端服务未运行**
   - 后端启动失败
   - 后端进程被意外终止

3. **端口冲突**
   - 8000端口被占用
   - 防火墙阻止连接

**解决方案：**

**方法1：刷新页面（最简单）**
```
按 F5 或 Ctrl+R 刷新浏览器
```

**方法2：验证后端状态**
```
访问: http://localhost:8000/docs
应该能看到API文档页面
```

**方法3：查看后端日志**
```bash
type logs\backend.log
```

查找错误信息，常见错误：
- `Address already in use` - 端口被占用
- `ModuleNotFoundError` - 缺少依赖
- `Permission denied` - 权限问题

**方法4：重启应用**
```bash
# 停止应用
stop.bat

# 等待3秒

# 重新启动
start.bat
```

**方法5：检查端口占用**
```bash
# 检查8000端口
netstat -ano | findstr :8000

# 如果被占用，终止进程
taskkill /F /PID <PID>
```

**预防措施：**
- ✅ 启动后等待浏览器自动打开
- ✅ 不要在启动过程中手动打开浏览器
- ✅ 确保看到"[成功] 后端服务已启动"后再访问
- ✅ 首次访问时等待5-10秒

### 3. 权限问题

**问题描述：**
提示"拒绝访问"或"权限不足"。

**解决方案：**

**方法1：以管理员身份运行**
1. 右键点击start.bat
2. 选择"以管理员身份运行"

**方法2：修改文件夹权限**
1. 右键点击项目文件夹
2. 选择"属性" -> "安全"
3. 点击"编辑"
4. 给当前用户添加"完全控制"权限

### 3. 端口被占用

**问题描述：**
提示端口8000或5173已被占用。

**解决方案：**

**查找占用端口的进程：**
```bash
# 查找占用8000端口的进程
netstat -ano | findstr :8000

# 查找占用5173端口的进程
netstat -ano | findstr :5173
```

**终止进程：**
```bash
# 终止进程（替换PID为实际进程ID）
taskkill /F /PID <PID>
```

**或者使用stop.bat：**
```bash
stop.bat
```

### 4. Python或Node.js未找到

**问题描述：**
提示"python不是内部或外部命令"或"node不是内部或外部命令"。

**解决方案：**

**检查是否已安装：**
```bash
python --version
node --version
```

**如果未安装：**

**安装Python：**
1. 访问 https://www.python.org/downloads/
2. 下载Python 3.10或更高版本
3. 安装时勾选"Add Python to PATH"

**安装Node.js：**
1. 访问 https://nodejs.org/
2. 下载LTS版本
3. 运行安装程序

**如果已安装但未找到：**

需要添加到系统PATH：
1. 右键点击"此电脑" -> "属性"
2. 点击"高级系统设置"
3. 点击"环境变量"
4. 在"系统变量"中找到"Path"
5. 点击"编辑"
6. 添加Python和Node.js的安装路径
7. 重启CMD或PowerShell

### 5. 虚拟环境激活失败

**问题描述：**
提示"无法加载文件，因为在此系统上禁止运行脚本"。

**原因：**
PowerShell执行策略限制。

**解决方案：**

**临时解决（推荐）：**
```powershell
# 以管理员身份运行PowerShell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope Process
```

**永久解决（需要管理员权限）：**
```powershell
# 以管理员身份运行PowerShell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### 6. 防火墙阻止

**问题描述：**
Windows防火墙弹出警告，或者无法访问应用。

**解决方案：**

**允许Python和Node.js通过防火墙：**
1. 打开"Windows Defender 防火墙"
2. 点击"允许应用通过防火墙"
3. 点击"更改设置"
4. 找到Python和Node.js
5. 勾选"专用"和"公用"
6. 点击"确定"

### 7. 长路径问题

**问题描述：**
提示"文件名太长"或路径相关错误。

**原因：**
Windows默认限制路径长度为260字符。

**解决方案：**

**启用长路径支持（Windows 10 1607+）：**

**方法1：通过组策略**
1. 按Win+R，输入`gpedit.msc`
2. 导航到：计算机配置 -> 管理模板 -> 系统 -> 文件系统
3. 启用"启用 Win32 长路径"
4. 重启电脑

**方法2：通过注册表**
1. 按Win+R，输入`regedit`
2. 导航到：`HKEY_LOCAL_MACHINE\SYSTEM\CurrentControlSet\Control\FileSystem`
3. 创建或修改DWORD值：`LongPathsEnabled`
4. 设置值为：`1`
5. 重启电脑

**临时解决：**
将项目移动到较短的路径，如：
```
C:\Projects\food-pm-assistant
```

## 性能优化

### 1. 使用SSD

将项目放在SSD上可以显著提升性能：
- 更快的依赖安装
- 更快的应用启动
- 更快的数据库操作

### 2. 排除杀毒软件扫描

将项目文件夹添加到杀毒软件的排除列表：

**Windows Defender：**
1. 打开"Windows 安全中心"
2. 点击"病毒和威胁防护"
3. 点击"管理设置"
4. 滚动到"排除项"
5. 点击"添加或删除排除项"
6. 添加项目文件夹

### 3. 禁用实时保护（开发时）

**注意：** 仅在开发时临时禁用，完成后记得重新启用。

1. 打开"Windows 安全中心"
2. 点击"病毒和威胁防护"
3. 点击"管理设置"
4. 临时关闭"实时保护"

### 4. 使用WSL2（高级）

如果经常遇到Windows特定问题，可以考虑使用WSL2：

**安装WSL2：**
```powershell
# 以管理员身份运行PowerShell
wsl --install
```

**在WSL2中运行项目：**
```bash
# 在WSL2终端中
cd /mnt/d/path/to/project
./start.sh
```

**优势：**
- 更好的兼容性
- 更快的文件系统性能
- 原生Linux环境

## 开发工具推荐

### 1. Windows Terminal

- 现代化的终端
- 支持多标签页
- 自动UTF-8编码
- 下载：Microsoft Store

### 2. VS Code

- 强大的代码编辑器
- 集成终端
- 丰富的扩展
- 下载：https://code.visualstudio.com/

### 3. Git for Windows

- Windows版Git客户端
- 包含Git Bash
- 下载：https://git-scm.com/download/win

### 4. Python for Windows

- 官方Python发行版
- 记得勾选"Add to PATH"
- 下载：https://www.python.org/downloads/

### 5. Node.js for Windows

- 官方Node.js发行版
- 包含npm和npx
- 下载：https://nodejs.org/

## 快捷方式和技巧

### 1. 创建桌面快捷方式

**启动应用快捷方式：**
1. 右键点击start.bat
2. 选择"发送到" -> "桌面快捷方式"
3. 重命名为"食品产品经理助手"

**停止应用快捷方式：**
1. 右键点击stop.bat
2. 选择"发送到" -> "桌面快捷方式"
3. 重命名为"停止食品产品经理助手"

### 2. 添加到开始菜单

1. 创建快捷方式
2. 将快捷方式移动到：
   ```
   C:\ProgramData\Microsoft\Windows\Start Menu\Programs
   ```

### 3. 设置开机自启动（可选）

**注意：** 仅在需要时设置。

1. 按Win+R，输入`shell:startup`
2. 将start.bat的快捷方式复制到打开的文件夹
3. 重启电脑测试

### 4. 使用任务计划程序

更高级的自启动方式：

1. 打开"任务计划程序"
2. 点击"创建基本任务"
3. 设置触发器为"计算机启动时"
4. 操作选择"启动程序"
5. 浏览并选择start.bat
6. 完成设置

## 故障排查清单

遇到问题时，按顺序检查：

- [ ] 是否使用管理员权限运行
- [ ] 是否设置了UTF-8编码（chcp 65001）
- [ ] Python和Node.js是否正确安装
- [ ] 是否在PATH中
- [ ] 端口是否被占用
- [ ] 防火墙是否允许
- [ ] 杀毒软件是否阻止
- [ ] 项目路径是否过长
- [ ] 是否有足够的磁盘空间
- [ ] 网络连接是否正常

## 获取帮助

如果以上方法都无法解决问题：

1. 查看日志文件：
   ```
   type logs\backend.log
   type logs\frontend.log
   ```

2. 查看[部署指南](DEPLOYMENT.md#故障排查)

3. 在[Issues](https://github.com/your-repo/issues)提交问题，包含：
   - Windows版本
   - Python版本
   - Node.js版本
   - 错误信息
   - 日志文件内容

## 相关文档

- [快速入门](QUICKSTART.md)
- [部署指南](DEPLOYMENT.md)
- [配置指南](CONFIGURATION.md)

---

**最后更新**: 2025-11-21
