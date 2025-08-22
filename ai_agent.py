import json
import openai
from config import Config
from rich.console import Console
from rich.panel import Panel

console = Console()

class AIAgent:
    def __init__(self):
        self.client = None
        self._init_openai_client()
    
    def _init_openai_client(self):
        """初始化OpenAI客户端"""
        if not Config.OPENAI_API_KEY:
            console.print("[red]错误: 未设置OPENAI_API_KEY环境变量[/red]")
            console.print("请设置环境变量: export OPENAI_API_KEY='your-api-key'")
            return
        
        try:
            self.client = openai.OpenAI(api_key=Config.OPENAI_API_KEY)
            console.print("[green]✓ OpenAI客户端初始化成功[/green]")
        except Exception as e:
            console.print(f"[red]错误: OpenAI客户端初始化失败 - {e}[/red]")
    
    def get_install_plan(self, tool_name, max_retries=3):
        """获取工具的安装方案，支持重试机制"""
        if not self.client:
            console.print("[yellow]⚠ OpenAI客户端未初始化，使用默认安装方案[/yellow]")
            return self._get_default_install_plan(tool_name)
        
        # 获取工具信息
        tool_info = Config.TOOLS_INFO.get(tool_name, {})
        if not tool_info:
            console.print(f"[red]错误: 未找到工具 {tool_name} 的信息[/red]")
            return None
        
        # 获取推荐安装命令
        os_type = Config.OS_TYPE
        if os_type == "darwin":
            recommended_command = tool_info.get("macos", "")
        elif os_type == "linux":
            recommended_command = tool_info.get("linux", "")
        elif os_type == "windows":
            recommended_command = tool_info.get("windows", "")
        else:
            recommended_command = ""
        
        # 重试机制
        for attempt in range(1, max_retries + 1):
            try:
                console.print(f"[blue]正在向AI询问 {tool_name} 的安装方案... (尝试 {attempt}/{max_retries})[/blue]")
                
                prompt = Config.INSTALL_PROMPT_TEMPLATE.format(
                    tool_name=tool_name,
                    tool_description=tool_info.get("description", ""),
                    os_type=Config.OS_TYPE,
                    os_version=Config.OS_VERSION,
                    package_manager=Config.PACKAGE_MANAGERS.get(Config.OS_TYPE, "unknown"),
                    recommended_command=recommended_command
                )
                
                response = self.client.chat.completions.create(
                    model=Config.OPENAI_MODEL,
                    messages=[
                        {"role": "system", "content": "你是一个专业的渗透测试工具安装专家，请提供准确的安装命令和步骤。"},
                        {"role": "user", "content": prompt}
                    ],
                    temperature=0.1,
                    timeout=30  # 30秒超时
                )
                
                content = response.choices[0].message.content
                console.print(f"[green]✓ AI返回安装方案 (尝试 {attempt})[/green]")
                
                # 尝试解析JSON响应
                try:
                    plan = json.loads(content)
                    # 如果没有验证命令，使用工具信息中的默认命令
                    if not plan.get("verify_command") and tool_info.get("verify_command"):
                        plan["verify_command"] = tool_info["verify_command"]
                    return plan
                except json.JSONDecodeError:
                    console.print(f"[yellow]警告: AI返回的不是有效JSON格式 (尝试 {attempt})，尝试提取有用信息[/yellow]")
                    extracted_plan = self._extract_info_from_text(content, tool_info)
                    if extracted_plan.get("install_commands"):
                        return extracted_plan
                    # 如果提取失败，继续重试
                    continue
                    
            except Exception as e:
                console.print(f"[yellow]⚠ 尝试 {attempt} 失败: {e}[/yellow]")
                if attempt < max_retries:
                    console.print(f"[blue]等待 2 秒后重试...[/blue]")
                    import time
                    time.sleep(2)
                else:
                    console.print(f"[red]✗ 经过 {max_retries} 次尝试后仍然失败[/red]")
        
        # 所有重试都失败，使用默认安装方案
        console.print(f"[yellow]⚠ 使用默认安装方案安装 {tool_name}[/yellow]")
        return self._get_default_install_plan(tool_name)
    
    def _get_default_install_plan(self, tool_name):
        """获取默认安装方案"""
        tool_info = Config.TOOLS_INFO.get(tool_name, {})
        if not tool_info:
            return None
        
        # 根据操作系统获取默认安装命令
        os_type = Config.OS_TYPE
        if os_type == "darwin":
            install_commands = [tool_info.get("macos", "")]
        elif os_type == "linux":
            install_commands = [tool_info.get("linux", "")]
        elif os_type == "windows":
            install_commands = [tool_info.get("windows", "")]
        else:
            install_commands = [""]
        
        # 过滤空命令
        install_commands = [cmd for cmd in install_commands if cmd.strip()]
        
        if not install_commands:
            console.print(f"[red]错误: 没有找到 {tool_name} 的默认安装命令[/red]")
            return None
        
        return {
            "install_commands": install_commands,
            "verify_command": tool_info.get("verify_command", f"{tool_name} --version"),
            "description": tool_info.get("description", "渗透测试工具"),
            "dependencies": [],
            "notes": "使用默认安装方案，AI服务不可用",
            "fallback_commands": [],
            "is_default_plan": True
        }
    
    def analyze_error(self, tool_name, error_message, max_retries=3):
        """分析安装错误并提供解决方案，支持重试机制"""
        if not self.client:
            console.print("[yellow]⚠ OpenAI客户端未初始化，无法分析错误[/yellow]")
            return None
        
        # 获取工具信息
        tool_info = Config.TOOLS_INFO.get(tool_name, {})
        if not tool_info:
            console.print(f"[red]错误: 未找到工具 {tool_name} 的信息[/red]")
            return None
        
        # 获取推荐安装命令
        os_type = Config.OS_TYPE
        if os_type == "darwin":
            recommended_command = tool_info.get("macos", "")
        elif os_type == "linux":
            recommended_command = tool_info.get("linux", "")
        elif os_type == "windows":
            recommended_command = tool_info.get("windows", "")
        else:
            recommended_command = ""
        
        # 重试机制
        for attempt in range(1, max_retries + 1):
            try:
                console.print(f"[blue]正在向AI分析 {tool_name} 的安装错误... (尝试 {attempt}/{max_retries})[/blue]")
                
                prompt = Config.ERROR_ANALYSIS_PROMPT.format(
                    tool_name=tool_name,
                    tool_description=tool_info.get("description", ""),
                    error_message=error_message,
                    os_type=Config.OS_TYPE,
                    package_manager=Config.PACKAGE_MANAGERS.get(Config.OS_TYPE, "unknown"),
                    recommended_command=recommended_command
                )
                
                response = self.client.chat.completions.create(
                    model=Config.OPENAI_MODEL,
                    messages=[
                        {"role": "system", "content": "你是一个专业的渗透测试工具安装专家，请分析错误并提供解决方案。"},
                        {"role": "user", "content": prompt}
                    ],
                    temperature=0.1,
                    timeout=30  # 30秒超时
                )
                
                content = response.choices[0].message.content
                console.print(f"[green]✓ AI返回错误分析 (尝试 {attempt})[/green]")
                
                try:
                    analysis = json.loads(content)
                    return analysis
                except json.JSONDecodeError:
                    console.print(f"[yellow]警告: AI返回的不是有效JSON格式 (尝试 {attempt})[/yellow]")
                    if attempt < max_retries:
                        continue
                    else:
                        return None
                        
            except Exception as e:
                console.print(f"[yellow]⚠ 错误分析尝试 {attempt} 失败: {e}[/yellow]")
                if attempt < max_retries:
                    console.print(f"[blue]等待 2 秒后重试...[/blue]")
                    import time
                    time.sleep(2)
                else:
                    console.print(f"[red]✗ 经过 {max_retries} 次尝试后仍然失败[/red]")
        
        return None
    
    def _extract_info_from_text(self, text, tool_info):
        """从文本中提取安装信息"""
        # 简单的文本解析，提取可能的安装命令
        lines = text.split('\n')
        install_commands = []
        description = tool_info.get("description", "渗透测试工具")
        
        for line in lines:
            line = line.strip()
            if line.startswith('$') or line.startswith('sudo') or line.startswith('brew') or line.startswith('apt'):
                install_commands.append(line)
            elif 'install' in line.lower() or 'download' in line.lower():
                install_commands.append(line)
        
        # 如果没有找到安装命令，使用工具信息中的默认命令
        if not install_commands:
            os_type = Config.OS_TYPE
            if os_type == "darwin":
                install_commands = [tool_info.get("macos", "")]
            elif os_type == "linux":
                install_commands = [tool_info.get("linux", "")]
            elif os_type == "windows":
                install_commands = [tool_info.get("windows", "")]
        
        return {
            "install_commands": [cmd for cmd in install_commands if cmd],
            "verify_command": tool_info.get("verify_command", f"{tool_info.get('name', 'tool')} --version"),
            "description": description,
            "dependencies": [],
            "notes": "AI返回的信息格式异常，使用默认安装命令",
            "fallback_commands": [],
            "is_default_plan": False
        }

