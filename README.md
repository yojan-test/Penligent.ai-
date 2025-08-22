# AI2PentestTool
Use AI to install penetration testing tool suites in one click.
=======
# 🚀 AI渗透测试工具自动安装器

基于真正Agent范式的智能渗透测试工具自动安装系统，支持AI智能安装、重试机制、错误恢复和完整的日志记录。

## 📋 项目简介

这是一个专业的渗透测试工具自动安装器，采用AI Agent架构设计，能够智能分析系统环境，自动生成安装方案，并在遇到错误时进行智能恢复。系统完全基于内置配置运行，无论是否有AI服务支持，都能稳定可靠地工作。

## ✨ 核心特性

### 🤖 AI智能安装
- **大模型驱动**: 集成OpenAI GPT-4，生成个性化安装方案
- **智能重试**: AI查询失败时自动重试3次，间隔2秒
- **自动降级**: AI服务不可用时自动使用内置预定义方案
- **错误分析**: AI分析安装错误并提供针对性解决方案

### 🛡️ 强健的错误处理
- **网络错误恢复**: SSL连接失败、DNS解析错误等自动处理
- **多层备用方案**: AI方案 → 预定义方案 → 备用命令 → 手动指导
- **用户交互**: 失败时询问用户是否跳过或重试
- **完整记录**: 所有操作和错误都记录到日志文件

### 🎯 灵活的安装模式
- **单工具安装**: 安装指定的单个工具
- **批量安装**: 一键安装15个核心渗透测试工具
- **自定义安装**: 从文件读取工具列表进行批量安装
- **工具管理**: 查看支持的工具和已安装的工具

### 🌍 跨平台支持
- **macOS**: 使用Homebrew包管理器
- **Linux**: 使用APT包管理器（Ubuntu/Debian）
- **Windows**: 提供下载链接和安装指导

## 🔧 支持的工具 (15个)

### 🌐 网络扫描
- **nmap**: 网络发现和安全审计工具
- **masscan**: 快速端口扫描器

### 🔍 信息收集
- **dig**: DNS查询工具
- **whois**: 域名信息查询
- **amass**: 子域名枚举工具
- **theHarvester**: 邮箱和域名收集工具

### 🌐 Web应用测试
- **gobuster**: 目录/文件爆破工具
- **sqlmap**: 自动化SQL注入工具
- **dirsearch**: Web路径扫描器
- **wfuzz**: Web应用模糊测试工具
- **nikto**: Web服务器扫描器

### 🖥️ 网络工具
- **curl**: HTTP客户端工具
- **netcat**: 网络工具集
- **traceroute**: 路由跟踪工具

### 🔐 SSL/TLS测试
- **sslyze**: SSL/TLS配置分析工具

## 🚀 快速开始

### 1. 环境准备
```bash
# 克隆项目
git clone <项目地址>
cd tools-new

# 安装Python依赖
pip install -r requirements.txt

# 设置OpenAI API密钥（可选，不设置会使用预定义安装方案）
export OPENAI_API_KEY="your-api-key-here"
```

### 2. 基本使用

#### 查看支持的工具
```bash
python main.py show-tools
```

#### 安装单个工具
```bash
python main.py install nmap
```

#### 批量安装所有工具
```bash
python main.py install-default
```

#### 从文件安装工具
```bash
# 创建工具列表文件
echo -e "nmap\ncurl\nsqlmap" > my_tools.txt

# 从文件安装
python main.py install-from-file my_tools.txt
```

#### 查看已安装工具
```bash
python main.py list
```

## 📁 项目结构

```
tools-new/
├── ai_agent.py         # AI代理和重试机制
├── config.py           # 配置管理和工具信息定义
├── main.py             # 命令行入口程序
├── tool_installer.py   # 安装逻辑和错误处理
├── requirements.txt    # Python依赖包列表
├── logs/               # 安装日志（自动创建）
└── tools_config.json   # 已安装工具配置（自动生成）
```

## 🔧 配置系统

### 核心配置文件 (config.py)
项目的所有工具配置都集中在 `config.py` 文件中的 `TOOLS_INFO` 字典，包含：

```python
TOOLS_INFO = {
    "nmap": {
        "name": "nmap",
        "description": "网络发现和安全审计工具",
        "macos": "brew install nmap",
        "linux": "apt update && apt install -y nmap", 
        "windows": "https://nmap.org/download.html",
        "verify_command": "nmap --version",
        "category": "网络扫描"
    },
    # ... 其他14个工具配置
}
```

### 自定义安装方案
您可以通过修改 `config.py` 文件来：
- **添加新工具**: 在 `TOOLS_INFO` 中添加新的工具定义
- **修改安装命令**: 更新现有工具的安装方式
- **调整工具分类**: 修改工具的category分类
- **更新验证命令**: 自定义安装后的验证方式

#### 添加新工具示例
```python
"your_tool": {
    "name": "your_tool", 
    "description": "工具描述",
    "macos": "brew install your_tool",
    "linux": "apt install -y your_tool",
    "windows": "https://download-link.com",
    "verify_command": "your_tool --version",
    "category": "工具分类"
}
```

## 🔄 工作流程

### AI模式（推荐）
```
设置API密钥 → AI分析环境 → 生成安装方案 → 执行命令 → 验证安装 → 记录结果
```

### 离线模式（无API密钥）
```
系统检测 → 使用预定义方案 → 执行命令 → 验证安装 → 记录结果
```

### 错误处理流程
```
安装失败 → 错误分析 → 尝试备用方案 → 用户选择 → 继续/跳过
```

## 🚨 错误处理机制

### 网络错误
- **SSL连接失败**: 自动尝试HTTP源或镜像站点
- **DNS解析失败**: 使用备用DNS或直接IP访问
- **连接超时**: 增加超时时间并重试

### 安装错误
- **包管理器锁定**: 等待锁定释放并重试
- **依赖冲突**: 提供虚拟环境隔离解决方案
- **权限不足**: 智能提示使用sudo权限

### AI服务错误
- **API调用限制**: 自动重试3次，间隔递增
- **网络连接问题**: 降级到预定义安装方案
- **响应格式错误**: 尝试解析或使用备用方案

## 📊 日志系统

### 日志文件管理
- **位置**: `./logs/` 目录（当前工作目录下）
- **命名**: `installation_YYYYMMDD_HHMMSS.log`
- **内容**: 详细的安装过程、错误信息、用户操作记录

### 日志级别
- **INFO**: 正常安装进程和状态信息
- **WARNING**: 潜在问题和警告提示
- **ERROR**: 安装错误和异常情况

### 配置文件
- **位置**: `./tools_config.json`（当前目录）
- **内容**: 已安装工具的详细信息，包括路径、描述、安装时间等

## ⚙️ 环境配置

### 必需配置
- **Python 3.7+**: 运行环境要求
- **网络连接**: 用于下载工具和AI服务

### 可选配置
- **OPENAI_API_KEY**: OpenAI API密钥（提升安装成功率）
- **包管理器**: Homebrew (macOS) 或 APT (Linux)

### 系统适配
```python
# 自动检测操作系统
OS_TYPE = platform.system().lower()  # darwin, linux, windows
OS_VERSION = platform.version()      # 系统版本信息
```

## 🛡️ 安全特性

### 命令安全
- **预验证**: 执行前验证所有安装命令的安全性
- **权限检查**: 智能检测所需权限并提示用户
- **输入验证**: 严格验证所有用户输入和参数

### 审计功能
- **操作记录**: 完整记录所有安装操作和命令
- **错误追踪**: 详细的错误堆栈和诊断信息
- **配置备份**: 自动备份工具配置状态

## 🔧 高级功能

### 批量操作
```bash
# 创建自定义工具列表
cat > custom_tools.txt << EOF
nmap
sqlmap
gobuster
nikto
EOF

# 批量安装
python main.py install-from-file custom_tools.txt
```

### 配置查看
```bash
# 查看所有支持的工具
python main.py show-tools

# 查看已安装工具状态
python main.py list

# 查看配置详情
python -c "from config import Config; print(Config.TOOLS_INFO)"
```

## 🐛 故障排除

### 常见问题

#### 1. AI查询失败
```bash
# 检查API连接
curl -I https://api.openai.com

# 验证API密钥
echo $OPENAI_API_KEY

# 查看详细日志
tail -f logs/installation_*.log
```

#### 2. 权限问题
```bash
# 使用管理员权限
sudo python main.py install <tool>

# 或安装到用户目录
python main.py install <tool>
```

#### 3. 包管理器问题
```bash
# macOS - 安装/更新Homebrew
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# Linux - 更新包管理器
sudo apt update && sudo apt upgrade

# 检查包管理器状态
brew doctor  # macOS
apt list --upgradable  # Linux
```

#### 4. 网络连接问题
```bash
# 测试网络连通性
ping google.com

# 检查DNS解析
nslookup brew.sh

# 使用代理（如需要）
export https_proxy=http://proxy:port
```

## 📈 项目优势

- **🎯 零依赖**: 基于内置配置，无需外部文件依赖
- **🤖 智能化**: AI驱动的个性化安装方案
- **🛡️ 高可靠**: 多层错误处理和备用方案
- **🌍 跨平台**: 完整的多操作系统支持
- **📊 可观测**: 详细的日志记录和状态追踪
- **🔧 易扩展**: 简单的配置文件即可添加新工具

## 💡 最佳实践

1. **首次使用**: 建议设置OpenAI API密钥获得最佳体验
2. **网络环境**: 确保网络连接稳定，系统会自动处理临时故障
3. **权限管理**: 根据提示合理使用管理员权限
4. **日志监控**: 定期查看日志文件了解系统状态
5. **配置备份**: 重要环境建议备份tools_config.json配置

## 📚 技术架构

### 核心组件
- **AIAgent**: 负责与OpenAI API交互和重试逻辑
- **ToolInstaller**: 处理工具安装、验证和配置管理
- **Config**: 集中化的配置管理和工具定义
- **主程序**: 命令行接口和用户交互

### 设计理念
- **Agent范式**: 真正的智能代理架构
- **容错优先**: 多层备用方案确保高可用性
- **用户友好**: 清晰的反馈和交互设计
- **安全第一**: 严格的验证和权限控制

---

🎯 **立即开始使用这个强大的AI渗透测试工具自动安装器，让智能化为您的安全测试工作提供便利！**
>>>>>>> e4dfd6e (first test)
