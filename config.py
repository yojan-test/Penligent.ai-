import os
import platform

# 系统配置
class Config:
    # OpenAI配置
    OPENAI_API_KEY = os.getenv('OPENAI_API_KEY', '')
    OPENAI_MODEL = "gpt-4"
    
    # 安装配置
    INSTALL_DIR = os.path.expanduser("~/penetration_tools")
    LOG_DIR = os.path.join(os.getcwd(), "logs")
    CONFIG_FILE = os.path.join(os.getcwd(), "tools_config.json")
    
    # 系统信息
    OS_TYPE = platform.system().lower()
    OS_VERSION = platform.version()
    
    # 工具信息配置 - 支持的渗透测试工具定义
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
        "masscan": {
            "name": "masscan",
            "description": "快速端口扫描器",
            "macos": "brew install masscan",
            "linux": "apt update && apt install -y masscan",
            "windows": "https://github.com/robertdavidgraham/masscan/releases",
            "verify_command": "masscan --version",
            "category": "网络扫描"
        },
        "gobuster": {
            "name": "gobuster",
            "description": "目录/文件爆破工具",
            "macos": "brew install gobuster",
            "linux": "apt update && apt install -y gobuster",
            "windows": "https://github.com/OJ/gobuster/releases",
            "verify_command": "gobuster version",
            "category": "Web应用测试"
        },
        "sqlmap": {
            "name": "sqlmap",
            "description": "自动化SQL注入工具",
            "macos": "brew install sqlmap",
            "linux": "apt update && apt install -y sqlmap",
            "windows": "pip install sqlmap",
            "verify_command": "sqlmap --version",
            "category": "Web应用测试"
        },
        "dirsearch": {
            "name": "dirsearch",
            "description": "Web路径扫描器",
            "macos": "brew install dirac",
            "linux": "apt update && apt install -y dirsearch",
            "windows": "pip install dirsearch",
            "verify_command": "dirsearch --version",
            "category": "Web应用测试"
        },
        "wfuzz": {
            "name": "wfuzz",
            "description": "Web应用模糊测试工具",
            "macos": "pip install wfuzz",
            "linux": "apt update && apt install -y wfuzz",
            "windows": "pip install wfuzz",
            "verify_command": "wfuzz --version",
            "category": "Web应用测试"
        },
        "whois": {
            "name": "whois",
            "description": "域名信息查询工具",
            "macos": "brew install whois",
            "linux": "apt update && apt install -y whois",
            "windows": "https://learn.microsoft.com/sysinternals/downloads/whois",
            "verify_command": "whois --version",
            "category": "信息收集"
        },
        "dig": {
            "name": "dig",
            "description": "DNS查询工具",
            "macos": "brew install bind",
            "linux": "apt update && apt install -y dnsutils",
            "windows": "https://www.isc.org/download/",
            "verify_command": "dig -v",
            "category": "信息收集"
        },
        "traceroute": {
            "name": "traceroute",
            "description": "路由跟踪工具",
            "macos": "brew install --cask openvisualtraceroute",
            "linux": "apt update && apt install -y traceroute",
            "windows": "内置工具 tracert",
            "verify_command": "traceroute --version",
            "category": "网络工具"
        },
        "netcat": {
            "name": "netcat",
            "description": "网络工具集",
            "macos": "brew install netcat",
            "linux": "apt update && apt install -y netcat-openbsd",
            "windows": "https://eternallybored.org/misc/netcat/",
            "verify_command": "nc -h",
            "category": "网络工具"
        },
        "curl": {
            "name": "curl",
            "description": "HTTP客户端工具",
            "macos": "brew install curl",
            "linux": "apt update && apt install -y curl",
            "windows": "https://curl.se/windows/",
            "verify_command": "curl --version",
            "category": "网络工具"
        },
        "amass": {
            "name": "amass",
            "description": "子域名枚举工具",
            "macos": "brew install amass",
            "linux": "apt update && apt install -y amass",
            "windows": "https://github.com/OWASP/Amass/releases/latest",
            "verify_command": "amass version",
            "category": "信息收集"
        },
        "theHarvester": {
            "name": "theHarvester",
            "description": "邮箱和域名收集工具",
            "macos": "brew install theharvester",
            "linux": "apt update && apt install -y theharvester",
            "windows": "pip install theharvester",
            "verify_command": "theHarvester --version",
            "category": "信息收集"
        },
        "nikto": {
            "name": "nikto",
            "description": "Web服务器扫描器",
            "macos": "brew install nikto",
            "linux": "apt update && apt install -y nikto",
            "windows": "perl nikto.pl",
            "verify_command": "nikto -Version",
            "category": "Web应用测试"
        },
        "sslyze": {
            "name": "sslyze",
            "description": "SSL/TLS配置分析工具",
            "macos": "pip install sslyze",
            "linux": "apt update && apt install -y sslyze",
            "windows": "pip install sslyze",
            "verify_command": "sslyze --version",
            "category": "SSL/TLS测试"
        }
    }
    
    # 默认工具列表（按优先级排序）
    DEFAULT_TOOLS = [
        "nmap",        # 基础网络扫描
        "curl",        # 基础网络工具
        "dig",         # DNS工具
        "whois",       # 域名信息
        "netcat",      # 网络工具
        "masscan",     # 快速扫描
        "gobuster",    # 目录爆破
        "sqlmap",      # SQL注入
        "dirsearch",   # 路径扫描
        "wfuzz",       # 模糊测试
        "amass",       # 子域名枚举
        "theHarvester", # 信息收集
        "nikto",       # Web扫描
        "sslyze",      # SSL测试
        "traceroute"   # 路由跟踪
    ]
    
    # 包管理器映射
    PACKAGE_MANAGERS = {
        "darwin": "brew",  # macOS
        "linux": "apt",    # Ubuntu/Debian
        "windows": "choco" # Windows
    }
    
    # 提示词模板
    INSTALL_PROMPT_TEMPLATE = """
你是一个专业的渗透测试工具安装专家。请根据以下信息，为指定的渗透测试工具生成安装命令和步骤：

工具名称: {tool_name}
工具描述: {tool_description}
操作系统: {os_type} {os_version}
包管理器: {package_manager}
推荐安装命令: {recommended_command}

请提供：
1. 安装命令（优先使用推荐的安装命令）
2. 安装后的验证命令
3. 可能遇到的问题和解决方案
4. 工具的基本描述

请以JSON格式返回：
{{
    "install_commands": ["命令1", "命令2"],
    "verify_command": "验证命令",
    "description": "工具描述",
    "dependencies": ["依赖1", "依赖2"],
    "notes": "注意事项",
    "fallback_commands": ["备用命令1", "备用命令2"]
}}
"""

    ERROR_ANALYSIS_PROMPT = """
安装过程中遇到以下错误，请分析并提供解决方案：

工具名称: {tool_name}
工具描述: {tool_description}
错误信息: {error_message}
操作系统: {os_type}
包管理器: {package_manager}
推荐安装命令: {recommended_command}

请分析错误原因并提供：
1. 错误分析
2. 解决方案
3. 新的安装命令
4. 备用安装方案

请以JSON格式返回：
{{
    "error_analysis": "错误分析",
    "solution": "解决方案",
    "new_install_commands": ["新命令1", "新命令2"],
    "fallback_commands": ["备用命令1", "备用命令2"],
    "additional_steps": ["额外步骤1", "额外步骤2"],
    "manual_installation": "手动安装说明"
}}
"""

