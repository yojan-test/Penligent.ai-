import os
import sys
import json
import subprocess
import time
import logging
import datetime
from pathlib import Path
from rich.console import Console
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.table import Table
from config import Config
from ai_agent import AIAgent

console = Console()

class ToolInstaller:
    def __init__(self):
        self.ai_agent = AIAgent()
        self.installed_tools = []
        self._ensure_directories()
        self._setup_logging()
        self._load_existing_config()
    
    def _ensure_directories(self):
        """确保必要的目录存在"""
        Path(Config.INSTALL_DIR).mkdir(parents=True, exist_ok=True)
        Path(Config.LOG_DIR).mkdir(parents=True, exist_ok=True)
    
    def _setup_logging(self):
        """设置日志配置"""
        # 创建日志文件名
        timestamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
        log_file = os.path.join(Config.LOG_DIR, f"installation_{timestamp}.log")
        
        # 配置日志格式
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_file, encoding='utf-8'),
                logging.StreamHandler(sys.stdout)
            ]
        )
        
        # 创建logger
        self.logger = logging.getLogger('ToolInstaller')
        
        # 记录初始化信息
        self.logger.info("工具安装器启动")
        self.logger.info(f"操作系统: {Config.OS_TYPE}")
        self.logger.info(f"日志文件: {log_file}")
        
        console.print(f"[green]✓ 日志记录已启用: {log_file}[/green]")
    
    def _load_existing_config(self):
        """加载现有的配置文件"""
        try:
            if os.path.exists(Config.CONFIG_FILE):
                with open(Config.CONFIG_FILE, 'r', encoding='utf-8') as f:
                    config_data = json.load(f)
                    self.installed_tools = config_data.get('tools', [])
                self.logger.info(f"已加载 {len(self.installed_tools)} 个工具配置")
                console.print(f"[green]✓ 已加载 {len(self.installed_tools)} 个工具配置[/green]")
            else:
                self.logger.info("配置文件不存在，将创建新的配置")
        except Exception as e:
            self.logger.error(f"加载配置文件失败: {e}")
            console.print(f"[yellow]⚠ 加载配置文件失败: {e}[/yellow]")
            self.installed_tools = []
    
    def install_single_tool(self, tool_name):
        """安装单个工具"""
        self.logger.info(f"开始安装工具: {tool_name}")
        console.print(Panel(f"开始安装工具: [bold blue]{tool_name}[/bold blue]", style="blue"))
        
        # 检查工具是否在支持列表中
        if tool_name not in Config.TOOLS_INFO:
            error_msg = f"工具 {tool_name} 不在支持列表中"
            self.logger.error(error_msg)
            console.print(f"[red]错误: {error_msg}[/red]")
            console.print(f"支持的工具: {', '.join(Config.TOOLS_INFO.keys())}")
            return False
        
        # 获取安装方案
        self.logger.info(f"正在获取 {tool_name} 的安装方案")
        install_plan = self.ai_agent.get_install_plan(tool_name)
        if not install_plan:
            error_msg = f"无法获取 {tool_name} 的安装方案"
            self.logger.error(error_msg)
            console.print(f"[red]{error_msg}[/red]")
            return False
        
        # 显示安装计划
        self._display_install_plan(tool_name, install_plan)
        
        # 如果是默认安装方案，显示提示
        if install_plan.get("is_default_plan"):
            console.print(f"\n[yellow]⚠ 注意: 这是 {tool_name} 的默认安装方案[/yellow]")
            console.print("[yellow]AI服务不可用或查询失败，使用预定义的默认安装命令[/yellow]")
        
        # 执行安装命令
        success = self._execute_install_commands(tool_name, install_plan)
        
        if success:
            # 验证安装
            if self._verify_installation(tool_name, install_plan.get("verify_command", "")):
                self._save_tool_config(tool_name, install_plan)
                console.print(f"[green]✓ {tool_name} 安装成功！[/green]")
                return True
            else:
                console.print(f"[yellow]⚠ {tool_name} 安装可能不完整，请手动验证[/yellow]")
                return False
        else:
            console.print(f"[red]✗ {tool_name} 安装失败[/red]")
            
            # 如果是默认安装方案失败，询问用户是否继续
            if install_plan and install_plan.get("is_default_plan"):
                if self._ask_continue_after_failure(tool_name):
                    return False  # 用户选择继续，返回False让调用者知道
                else:
                    return False  # 用户选择停止
            
            return False
    
    def install_default_tools(self):
        """安装默认工具列表"""
        console.print(Panel("开始安装默认渗透测试工具列表", style="green"))
        
        # 按优先级分组显示工具
        self._display_tool_categories()
        
        success_count = 0
        total_count = len(Config.DEFAULT_TOOLS)
        failed_tools = []
        skipped_tools = []
        
        for i, tool_name in enumerate(Config.DEFAULT_TOOLS, 1):
            console.print(f"\n[blue]进度: {i}/{total_count} - 安装 {tool_name}[/blue]")
            
            if self.install_single_tool(tool_name):
                success_count += 1
            else:
                failed_tools.append(tool_name)
                
                # 询问用户是否继续
                if not self._ask_continue_installation():
                    console.print("[yellow]用户选择停止安装[/yellow]")
                    # 将剩余工具标记为跳过
                    remaining_tools = Config.DEFAULT_TOOLS[i:]
                    skipped_tools.extend(remaining_tools)
                    break
        
        # 显示安装结果
        self._display_installation_summary(success_count, total_count, failed_tools, skipped_tools)
        return success_count, total_count
    
    def install_from_file(self, file_path):
        """从文件读取工具列表进行安装"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                tools = [line.strip() for line in f if line.strip() and not line.startswith('#')]
            
            if not tools:
                console.print("[red]文件中没有找到有效的工具名称[/red]")
                return 0, 0
            
            console.print(Panel(f"从文件读取到 {len(tools)} 个工具", style="blue"))
            
            success_count = 0
            failed_tools = []
            skipped_tools = []
            
            for i, tool_name in enumerate(tools, 1):
                console.print(f"\n[blue]进度: {i}/{len(tools)}[/blue]")
                if self.install_single_tool(tool_name):
                    success_count += 1
                else:
                    failed_tools.append(tool_name)
                    
                    # 询问用户是否继续
                    if not self._ask_continue_installation():
                        console.print("[yellow]用户选择停止安装[/yellow]")
                        # 将剩余工具标记为跳过
                        remaining_tools = tools[i:]
                        skipped_tools.extend(remaining_tools)
                        break
            
            # 显示安装结果
            self._display_installation_summary(success_count, len(tools), failed_tools, skipped_tools)
            return success_count, len(tools)
            
        except FileNotFoundError:
            console.print(f"[red]文件不存在: {file_path}[/red]")
            return 0, 0
        except Exception as e:
            console.print(f"[red]读取文件失败: {e}[/red]")
            return 0, 0
    
    def _display_tool_categories(self):
        """显示工具分类信息"""
        categories = {}
        for tool_name in Config.DEFAULT_TOOLS:
            if tool_name in Config.TOOLS_INFO:
                category = Config.TOOLS_INFO[tool_name].get("category", "其他")
                if category not in categories:
                    categories[category] = []
                categories[category].append(tool_name)
        
        console.print("\n[bold]工具分类:[/bold]")
        for category, tools in categories.items():
            console.print(f"  [cyan]{category}:[/cyan] {', '.join(tools)}")
    
    def _display_installation_summary(self, success_count, total_count, failed_tools, skipped_tools=None):
        """显示安装结果摘要"""
        if skipped_tools is None:
            skipped_tools = []
        
        console.print(f"\n[bold]安装完成！[/bold]")
        console.print(f"[green]成功: {success_count}/{total_count}[/green]")
        
        if failed_tools:
            console.print(f"[red]失败: {', '.join(failed_tools)}[/red]")
        
        if skipped_tools:
            console.print(f"[yellow]跳过: {', '.join(skipped_tools)}[/yellow]")
        
        if failed_tools or skipped_tools:
            console.print("\n[yellow]建议:[/yellow]")
            console.print("1. 检查网络连接")
            console.print("2. 确认系统权限")
            console.print("3. 手动安装失败的工具")
            console.print("4. 查看日志文件了解详细错误信息")
            console.print("5. 检查OpenAI API配置")
    
    def _ask_continue_installation(self):
        """询问用户是否继续安装"""
        console.print("\n[yellow]是否继续安装下一个工具？(y/n):[/yellow]")
        try:
            user_input = input().lower().strip()
            return user_input in ['y', 'yes', '是', '']
        except KeyboardInterrupt:
            return False
    
    def _ask_continue_after_failure(self, tool_name):
        """询问用户安装失败后是否继续"""
        console.print(f"\n[yellow]工具 {tool_name} 安装失败，是否继续安装下一个工具？(y/n):[/yellow]")
        try:
            user_input = input().lower().strip()
            return user_input in ['y', 'yes', '是']
        except KeyboardInterrupt:
            console.print("\n[yellow]用户中断操作[/yellow]")
            return False
    
    def _display_install_plan(self, tool_name, install_plan):
        """显示安装计划"""
        tool_info = Config.TOOLS_INFO.get(tool_name, {})
        
        table = Table(title=f"{tool_name} 安装计划")
        table.add_column("项目", style="cyan")
        table.add_column("内容", style="white")
        
        table.add_row("工具名称", tool_name)
        table.add_row("分类", tool_info.get("category", "未知"))
        table.add_row("描述", install_plan.get("description", tool_info.get("description", "无描述")))
        table.add_row("依赖", ", ".join(install_plan.get("dependencies", [])) or "无")
        table.add_row("注意事项", install_plan.get("notes", "无"))
        
        console.print(table)
        
        if install_plan.get("install_commands"):
            console.print("\n[bold]安装命令:[/bold]")
            for i, cmd in enumerate(install_plan["install_commands"], 1):
                console.print(f"  {i}. [yellow]{cmd}[/yellow]")
        
        if install_plan.get("fallback_commands"):
            console.print("\n[bold]备用命令:[/bold]")
            for i, cmd in enumerate(install_plan["fallback_commands"], 1):
                console.print(f"  {i}. [blue]{cmd}[/blue]")
    
    def _try_install_commands(self, tool_name, commands, command_type):
        """尝试执行安装命令"""
        self.logger.info(f"开始尝试{command_type}安装命令: {commands}")
        console.print(f"\n[blue]尝试{command_type}安装命令:[/blue]")
        
        for i, command in enumerate(commands, 1):
            self.logger.info(f"执行{command_type}命令 {i}/{len(commands)}: {command}")
            console.print(f"\n[blue]执行命令 {i}/{len(commands)}:[/blue]")
            console.print(f"[yellow]$ {command}[/yellow]")
            
            try:
                # 执行命令
                result = subprocess.run(
                    command,
                    shell=True,
                    capture_output=True,
                    text=True,
                    timeout=300  # 5分钟超时
                )
                
                # 记录命令输出到日志
                self.logger.info(f"命令返回码: {result.returncode}")
                if result.stdout:
                    self.logger.info(f"标准输出: {result.stdout}")
                if result.stderr:
                    self.logger.warning(f"错误输出: {result.stderr}")
                
                # 显示输出
                if result.stdout:
                    console.print("[green]标准输出:[/green]")
                    console.print(result.stdout)
                
                if result.stderr:
                    console.print("[yellow]错误输出:[/yellow]")
                    console.print(result.stderr)
                
                # 检查结果
                if result.returncode == 0:
                    success_msg = f"{command_type}命令 {i} 执行成功"
                    self.logger.info(success_msg)
                    console.print(f"[green]✓ {success_msg}[/green]")
                    return True
                else:
                    error_msg = f"{command_type}命令 {i} 执行失败 (返回码: {result.returncode})"
                    self.logger.error(error_msg)
                    console.print(f"[red]✗ {error_msg}[/red]")
                    
                    # 尝试AI分析错误
                    error_msg = result.stderr or result.stdout or f"命令执行失败，返回码: {result.returncode}"
                    if self._handle_install_error(tool_name, error_msg, None):
                        continue
                    else:
                        return False
                        
            except subprocess.TimeoutExpired:
                timeout_msg = f"{command_type}命令 {i} 执行超时"
                self.logger.error(timeout_msg)
                console.print(f"[red]✗ {timeout_msg}[/red]")
                return False
            except Exception as e:
                exception_msg = f"{command_type}命令 {i} 执行异常: {e}"
                self.logger.error(exception_msg)
                console.print(f"[red]✗ {exception_msg}[/red]")
                return False
        
        return False
    
    def _ask_use_fallback_commands(self):
        """询问用户是否使用备用命令"""
        console.print("\n[yellow]主要安装命令失败，是否尝试备用命令？(y/n):[/yellow]")
        try:
            user_input = input().lower().strip()
            return user_input in ['y', 'yes', '是']
        except KeyboardInterrupt:
            return False
    
    def _handle_install_error(self, tool_name, error_message, original_plan):
        """处理安装错误"""
        console.print(f"\n[red]安装 {tool_name} 时遇到错误，正在分析...[/red]")
        
        # 使用AI分析错误
        error_analysis = self.ai_agent.analyze_error(tool_name, error_message)
        if not error_analysis:
            console.print("[red]无法分析错误，安装失败[/red]")
            return False
        
        # 显示错误分析
        console.print(f"\n[bold]错误分析:[/bold] {error_analysis.get('error_analysis', '未知错误')}")
        console.print(f"[bold]解决方案:[/bold] {error_analysis.get('solution', '无解决方案')}")
        
        if error_analysis.get("manual_installation"):
            console.print(f"\n[bold]手动安装说明:[/bold] {error_analysis['manual_installation']}")
        
        # 询问用户是否继续
        console.print("\n[yellow]是否尝试新的安装方案？(y/n):[/yellow]")
        try:
            user_input = input().lower().strip()
            if user_input not in ['y', 'yes', '是']:
                return False
        except KeyboardInterrupt:
            return False
        
        # 执行新的安装命令
        new_commands = error_analysis.get("new_install_commands", [])
        if not new_commands:
            console.print("[red]没有提供新的安装命令[/red]")
            return False
        
        console.print(f"\n[blue]尝试新的安装方案:[/blue]")
        for i, cmd in enumerate(new_commands, 1):
            console.print(f"[yellow]$ {cmd}[/yellow]")
            
            try:
                result = subprocess.run(
                    cmd,
                    shell=True,
                    capture_output=True,
                    text=True,
                    timeout=300
                )
                
                if result.stdout:
                    console.print("[green]标准输出:[/green]")
                    console.print(result.stdout)
                
                if result.stderr:
                    console.print("[yellow]错误输出:[/yellow]")
                    console.print(result.stderr)
                
                if result.returncode == 0:
                    console.print(f"[green]✓ 新命令 {i} 执行成功[/green]")
                else:
                    console.print(f"[red]✗ 新命令 {i} 仍然失败[/red]")
                    return False
                    
            except Exception as e:
                console.print(f"[red]✗ 新命令 {i} 执行异常: {e}[/red]")
                return False
        
        return True
    
    def _handle_default_install_failure(self, tool_name, install_plan):
        """处理默认安装失败的情况"""
        console.print(f"\n[red]✗ {tool_name} 的默认安装命令也失败了[/red]")
        
        if install_plan and install_plan.get("is_default_plan"):
            console.print(f"[yellow]工具 {tool_name} 的默认安装命令:[/yellow]")
            for i, cmd in enumerate(install_plan.get("install_commands", []), 1):
                console.print(f"  {i}. [yellow]{cmd}[/yellow]")
        
        console.print(f"\n[bold]可能的解决方案:[/bold]")
        console.print("1. 检查网络连接")
        console.print("2. 确认系统权限")
        console.print("3. 手动安装工具")
        console.print("4. 检查系统依赖")
        
        # 询问用户是否继续安装下一个工具
        console.print(f"\n[yellow]是否继续安装下一个工具？(y/n):[/yellow]")
        try:
            user_input = input().lower().strip()
            return user_input in ['y', 'yes', '是']
        except KeyboardInterrupt:
            return False
    
    def _execute_install_commands(self, tool_name, install_plan):
        """执行安装命令"""
        self.logger.info(f"开始执行 {tool_name} 的安装命令")
        install_commands = install_plan.get("install_commands", [])
        fallback_commands = install_plan.get("fallback_commands", [])
        
        self.logger.info(f"主要安装命令: {install_commands}")
        self.logger.info(f"备用安装命令: {fallback_commands}")
        
        if not install_commands:
            error_msg = "没有找到安装命令"
            self.logger.error(error_msg)
            console.print(f"[red]{error_msg}[/red]")
            return False
        
        # 首先尝试主要安装命令
        if self._try_install_commands(tool_name, install_commands, "主要"):
            return True
        
        # 如果主要命令失败，尝试备用命令
        if fallback_commands and self._ask_use_fallback_commands():
            if self._try_install_commands(tool_name, fallback_commands, "备用"):
                return True
        
        # 如果所有命令都失败，且是默认安装方案，询问用户是否继续
        if install_plan and install_plan.get("is_default_plan"):
            if not self._handle_default_install_failure(tool_name, install_plan):
                return False
        
        return False
    
    def _verify_installation(self, tool_name, verify_command):
        """验证工具安装"""
        tool_info = Config.TOOLS_INFO.get(tool_name, {})
        
        if not verify_command:
            verify_command = tool_info.get("verify_command", f"{tool_name} --version")
        
        # 尝试常见的验证命令
        verify_commands = [
            verify_command,
            f"{tool_name} --version",
            f"{tool_name} -v",
            f"{tool_name} -h",
            f"which {tool_name}",
            f"where {tool_name}" if Config.OS_TYPE == "windows" else f"which {tool_name}"
        ]
        
        for cmd in verify_commands:
            try:
                result = subprocess.run(
                    cmd,
                    shell=True,
                    capture_output=True,
                    text=True,
                    timeout=30
                )
                
                if result.returncode == 0:
                    console.print(f"[green]✓ 验证成功: {cmd}[/green]")
                    if result.stdout:
                        console.print(f"输出: {result.stdout.strip()}")
                    return True
                    
            except Exception:
                continue
        
        console.print(f"[yellow]⚠ 无法验证 {tool_name} 的安装[/yellow]")
        return False
    
    def _save_tool_config(self, tool_name, install_plan):
        """保存工具配置"""
        tool_info = Config.TOOLS_INFO.get(tool_name, {})
        
        tool_config = {
            "name": tool_name,
            "path": self._get_tool_path(tool_name),
            "command": tool_name,
            "describe": install_plan.get("description", tool_info.get("description", "渗透测试工具")),
            "category": tool_info.get("category", "其他"),
            "install_time": time.strftime("%Y-%m-%d %H:%M:%S")
        }
        
        self.installed_tools.append(tool_config)
        
        # 保存到配置文件
        config_data = {"tools": self.installed_tools}
        try:
            with open(Config.CONFIG_FILE, 'w', encoding='utf-8') as f:
                json.dump(config_data, f, ensure_ascii=False, indent=4)
            console.print(f"[green]✓ 工具配置已保存到 {Config.CONFIG_FILE}[/green]")
        except Exception as e:
            console.print(f"[yellow]⚠ 保存配置失败: {e}[/yellow]")
    
    def _get_tool_path(self, tool_name):
        """获取工具路径"""
        try:
            if Config.OS_TYPE == "windows":
                result = subprocess.run(f"where {tool_name}", shell=True, capture_output=True, text=True)
            else:
                result = subprocess.run(f"which {tool_name}", shell=True, capture_output=True, text=True)
            
            if result.returncode == 0:
                return result.stdout.strip().split('\n')[0]
        except:
            pass
        
        return f"未知路径 ({tool_name})"
    
    def show_installed_tools(self):
        """显示已安装的工具"""
        if not self.installed_tools:
            console.print("[yellow]还没有安装任何工具[/yellow]")
            return
        
        # 按分类显示工具
        categories = {}
        for tool in self.installed_tools:
            category = tool.get("category", "其他")
            if category not in categories:
                categories[category] = []
            categories[category].append(tool)
        
        for category, tools in categories.items():
            table = Table(title=f"已安装的工具 - {category}")
            table.add_column("工具名称", style="cyan")
            table.add_column("路径", style="white")
            table.add_column("命令", style="yellow")
            table.add_column("描述", style="green")
            table.add_column("安装时间", style="blue")
            
            for tool in tools:
                table.add_row(
                    tool["name"],
                    tool["path"],
                    tool["command"],
                    tool["describe"],
                    tool.get("install_time", "未知")
                )
            
            console.print(table)
            console.print("")  # 空行分隔

