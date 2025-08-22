#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AI自动化安装渗透测试工具
支持三种安装模式：单个工具、默认工具列表、自定义工具列表
"""

import sys
import argparse
from pathlib import Path
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from config import Config
from tool_installer import ToolInstaller

console = Console()

def print_banner():
    """打印程序横幅"""
    banner = """
[bold blue]╔══════════════════════════════════════════════════════════════╗[/bold blue]
[bold blue]║                AI渗透测试工具自动安装器                      ║[/bold blue]
[bold blue]║              AI Penetration Tools Auto Installer            ║[/bold blue]
[bold blue]╚══════════════════════════════════════════════════════════════╝[/bold blue]
    """
    console.print(banner)

def print_help():
    """打印帮助信息"""
    help_text = """
[bold]使用方法:[/bold]

1. 安装单个工具:
   python main.py install <工具名称>
   例如: python main.py install nmap

2. 安装默认工具列表:
   python main.py install-default

3. 从文件安装工具:
   python main.py install-file <文件路径>
   例如: python main.py install-file tools.txt

4. 显示已安装的工具:
   python main.py list

5. 显示支持的工具:
   python main.py show-tools

6. 显示帮助信息:
   python main.py --help

[bold]支持的工具:[/bold]
nmap, masscan, gobuster, sqlmap, dirsearch, wfuzz, whois, 
dig, traceroute, netcat, curl, amass, theHarvester, 
nikto, sslyze

[bold]注意事项:[/bold]
- 需要设置 OPENAI_API_KEY 环境变量
- 某些工具可能需要管理员权限
- 安装过程会显示详细的命令执行信息
- 支持错误自动分析和解决方案
    """
    console.print(Panel(help_text, title="帮助信息", style="blue"))

def show_supported_tools():
    """显示支持的工具信息"""
    console.print(Panel("支持的工具列表", style="green"))
    
    # 按分类显示工具
    categories = {}
    for tool_name, tool_info in Config.TOOLS_INFO.items():
        category = tool_info.get("category", "其他")
        if category not in categories:
            categories[category] = []
        categories[category].append((tool_name, tool_info))
    
    for category, tools in categories.items():
        console.print(f"\n[bold cyan]{category}:[/bold cyan]")
        
        table = Table(show_header=True, header_style="bold magenta")
        table.add_column("工具名称", style="cyan", width=15)
        table.add_column("描述", style="white", width=40)
        table.add_column("安装方式", style="yellow", width=30)
        
        for tool_name, tool_info in tools:
            # 获取当前系统的安装方式
            if Config.OS_TYPE == "darwin":
                install_cmd = tool_info.get("macos", "手动安装")
            elif Config.OS_TYPE == "linux":
                install_cmd = tool_info.get("linux", "手动安装")
            elif Config.OS_TYPE == "windows":
                install_cmd = tool_info.get("windows", "手动安装")
            else:
                install_cmd = "手动安装"
            
            table.add_row(
                tool_name,
                tool_info.get("description", "无描述"),
                install_cmd
            )
        
        console.print(table)

def check_environment():
    """检查环境配置"""
    console.print(Panel("检查环境配置", style="blue"))
    
    # 检查OpenAI API Key
    if not Config.OPENAI_API_KEY:
        console.print("[yellow]⚠ 未设置 OPENAI_API_KEY 环境变量[/yellow]")
        console.print("[yellow]将使用预定义的默认安装方案[/yellow]")
        console.print("建议设置环境变量以获得最佳体验: export OPENAI_API_KEY='your-api-key'")
    else:
        console.print("[green]✓ OpenAI API密钥已设置[/green]")
    
    # 检查操作系统
    console.print(f"[green]✓ 操作系统: {Config.OS_TYPE} {Config.OS_VERSION}[/green]")
    
    # 检查包管理器
    package_manager = Config.PACKAGE_MANAGERS.get(Config.OS_TYPE, "unknown")
    console.print(f"[green]✓ 包管理器: {package_manager}[/green]")
    
    # 检查安装目录
    install_dir = Path(Config.INSTALL_DIR)
    if install_dir.exists():
        console.print(f"[green]✓ 安装目录: {install_dir} (已存在)[/green]")
    else:
        console.print(f"[yellow]⚠ 安装目录: {install_dir} (将自动创建)[/yellow]")
    
    # 显示支持的工具数量
    console.print(f"[green]✓ 支持的工具数量: {len(Config.TOOLS_INFO)}[/green]")
    
    return True

def install_single_tool(tool_name):
    """安装单个工具"""
    if not check_environment():
        return False
    
    # 检查工具是否支持
    if tool_name not in Config.TOOLS_INFO:
        console.print(f"[red]错误: 工具 {tool_name} 不在支持列表中[/red]")
        console.print(f"支持的工具: {', '.join(Config.TOOLS_INFO.keys())}")
        return False
    
    installer = ToolInstaller()
    return installer.install_single_tool(tool_name)

def install_default_tools():
    """安装默认工具列表"""
    if not check_environment():
        return False
    
    # 显示将要安装的工具
    console.print(f"\n[bold]将要安装 {len(Config.DEFAULT_TOOLS)} 个工具:[/bold]")
    for i, tool_name in enumerate(Config.DEFAULT_TOOLS, 1):
        tool_info = Config.TOOLS_INFO.get(tool_name, {})
        category = tool_info.get("category", "其他")
        console.print(f"  {i:2d}. [cyan]{tool_name}[/cyan] - [yellow]{category}[/yellow]")
    
    # 询问用户确认
    console.print("\n[yellow]是否开始安装？(y/n):[/yellow]")
    try:
        user_input = input().lower().strip()
        if user_input not in ['y', 'yes', '是', '']:
            console.print("[yellow]用户取消安装[/yellow]")
            return False
    except KeyboardInterrupt:
        console.print("\n[yellow]用户取消安装[/yellow]")
        return False
    
    installer = ToolInstaller()
    return installer.install_default_tools()

def install_from_file(file_path):
    """从文件安装工具"""
    if not check_environment():
        return False
    
    # 检查文件是否存在
    if not Path(file_path).exists():
        console.print(f"[red]错误: 文件不存在 {file_path}[/red]")
        return False
    
    installer = ToolInstaller()
    return installer.install_from_file(file_path)

def list_installed_tools():
    """显示已安装的工具"""
    installer = ToolInstaller()
    installer.show_installed_tools()

def main():
    """主函数"""
    parser = argparse.ArgumentParser(
        description="AI自动化安装渗透测试工具",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  python main.py install nmap                    # 安装nmap
  python main.py install-default                 # 安装默认工具列表
  python main.py install-file tools.txt          # 从文件安装工具
  python main.py list                            # 显示已安装的工具
  python main.py show-tools                      # 显示支持的工具
        """
    )
    
    subparsers = parser.add_subparsers(dest='command', help='可用命令')
    
    # 安装单个工具
    install_parser = subparsers.add_parser('install', help='安装单个工具')
    install_parser.add_argument('tool_name', help='工具名称')
    
    # 安装默认工具
    subparsers.add_parser('install-default', help='安装默认工具列表')
    
    # 从文件安装
    file_parser = subparsers.add_parser('install-file', help='从文件安装工具')
    file_parser.add_argument('file_path', help='工具列表文件路径')
    
    # 显示已安装工具
    subparsers.add_parser('list', help='显示已安装的工具')
    
    # 显示支持的工具
    subparsers.add_parser('show-tools', help='显示支持的工具列表')
    
    args = parser.parse_args()
    
    if not args.command:
        print_banner()
        print_help()
        return
    
    try:
        if args.command == 'install':
            success = install_single_tool(args.tool_name)
            if success:
                console.print(f"\n[green]✓ {args.tool_name} 安装完成！[/green]")
            else:
                console.print(f"\n[red]✗ {args.tool_name} 安装失败！[/red]")
                sys.exit(1)
        
        elif args.command == 'install-default':
            success_count, total_count = install_default_tools()
            if success_count > 0:
                console.print(f"\n[green]✓ 批量安装完成！成功: {success_count}/{total_count}[/green]")
            else:
                console.print("\n[red]✗ 批量安装失败！[/red]")
                sys.exit(1)
        
        elif args.command == 'install-file':
            success_count, total_count = install_from_file(args.file_path)
            if success_count > 0:
                console.print(f"\n[green]✓ 文件安装完成！成功: {success_count}/{total_count}[/green]")
            else:
                console.print("\n[red]✗ 文件安装失败！[/red]")
                sys.exit(1)
        
        elif args.command == 'list':
            list_installed_tools()
        
        elif args.command == 'show-tools':
            show_supported_tools()
        
    except KeyboardInterrupt:
        console.print("\n[yellow]用户中断操作[/yellow]")
        sys.exit(1)
    except Exception as e:
        console.print(f"\n[red]程序执行异常: {e}[/red]")
        sys.exit(1)

if __name__ == "__main__":
    main()

