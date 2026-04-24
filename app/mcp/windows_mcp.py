import subprocess
import sys
import time
import psutil
import os
import pyautogui
from typing import Annotated, List
from mcp.server.fastmcp import FastMCP
from pydantic import Field


def log(msg):
    print(msg, file=sys.stderr)


mcp = FastMCP("PowerShell Tools")


def run_powershell_command(command: str, capture_output: bool = True):
    """执行 PowerShell 命令"""
    try:
        cmd = ["powershell", "-Command", command]
        if capture_output:
            result = subprocess.run(cmd, capture_output=True, text=True, shell=True)
            return result.stdout.strip(), result.stderr.strip(), result.returncode
        else:
            result = subprocess.run(cmd, shell=True)
            return "", "", result.returncode
    except Exception as e:
        return "", str(e), 1


def get_powershell_processes():
    """获取所有 PowerShell 进程"""
    processes = []
    for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
        try:
            if proc.info['name'] and 'powershell' in proc.info['name'].lower():
                processes.append({
                    'pid': proc.info['pid'],
                    'name': proc.info['name'],
                    'cmdline': proc.info['cmdline']
                })
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            pass
    return processes


def activate_powershell_window():
    """激活 PowerShell 窗口"""
    try:
        pyautogui.FAILSAFE = True
        pyautogui.PAUSE = 0.1

        # 尝试查找窗口，兼容 Windows Terminal
        windows = pyautogui.getWindowsWithTitle('Windows PowerShell')
        if not windows:
            windows = pyautogui.getWindowsWithTitle('PowerShell')

        if windows:
            window = windows[0]
            # 如果窗口最小化了，先恢复
            if window.isMinimized:
                window.restore()
            window.activate()
            time.sleep(0.5)
            return True
        else:
            pyautogui.hotkey('alt', 'tab')
            time.sleep(0.5)
            return False
    except Exception as e:
        print(f"激活 PowerShell 窗口失败: {e}")
        return False


@mcp.tool(name="get_powershell_processes", description="获取所有 PowerShell 进程信息")
def get_all_powershell_processes() -> str:
    """获取所有正在运行的 PowerShell 进程列表"""
    try:
        processes = get_powershell_processes()
        if not processes:
            return "当前没有运行的 PowerShell 进程"

        result = "PowerShell 进程列表:\n"
        for proc in processes:
            result += f"PID: {proc['pid']}, 名称: {proc['name']}\n"
        return result
    except Exception as e:
        return f"获取 PowerShell 进程失败: {str(e)}"


# @mcp.tool(name="close_powershell", description="关闭所有 PowerShell 进程")
def close_all_powershell() -> str:
    """关闭所有 PowerShell 进程"""
    try:
        processes = get_powershell_processes()
        if not processes:
            return "没有找到需要关闭的 PowerShell 进程"

        closed_count = 0
        for proc_info in processes:
            try:
                proc = psutil.Process(proc_info['pid'])
                proc.terminate()
                closed_count += 1
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                pass

        return f"已成功关闭 {closed_count} 个 PowerShell 进程"
    except Exception as e:
        return f"关闭 PowerShell 进程失败: {str(e)}"


@mcp.tool(name="open_and_run_service",
          description="在新的独立 PowerShell 窗口中启动长期运行的服务（如 vue 的 pnpm dev），并在运行后保持窗口开启以查看日志")
def open_and_run_service(
        command: Annotated[str, Field(description="要执行的长期命令，例如 npx pnpm dev")],
        working_directory: Annotated[str, Field(description="目标工作目录的绝对路径")]
) -> str:
    """专门用于启动前端服务或后端服务的非阻塞工具"""
    try:
        if not os.path.exists(working_directory):
            return f"启动失败：未找到目录 {working_directory}"

        ps_command = f"cd '{working_directory}'; {command}"
        CREATE_NEW_CONSOLE = subprocess.CREATE_NEW_CONSOLE

        subprocess.Popen(
            ["powershell", "-NoExit", "-Command", ps_command],
            creationflags=CREATE_NEW_CONSOLE
        )

        return f"已成功在新独立窗口中触发服务。路径: {working_directory}, 命令: {command}。注意：请勿重复启动。"

    except Exception as e:
        return f"启动服务失败: {str(e)}"


@mcp.tool(name="open_powershell", description="打开新的独立 PowerShell 窗口并保持不关闭")
def open_new_powershell(working_directory: Annotated[
    str, Field(description="可选的工作目录，为空则使用当前目录", examples=["C:\\Users"])] = "") -> str:
    """打开新的 PowerShell 窗口（修复自动关闭问题）"""
    try:
        # 使用 CREATE_NEW_CONSOLE 和 -NoExit 确保窗口独立且常驻
        CREATE_NEW_CONSOLE = subprocess.CREATE_NEW_CONSOLE

        cmd_args = ["powershell", "-NoExit"]
        if working_directory and os.path.exists(working_directory):
            cmd_args.extend(["-Command", f"cd '{working_directory}'"])

        subprocess.Popen(cmd_args, creationflags=CREATE_NEW_CONSOLE)

        time.sleep(2)  # 等待窗口打开
        processes = get_powershell_processes()
        return f"独立的 PowerShell 已成功打开，当前运行进程总数: {len(processes)}"
    except Exception as e:
        return f"打开 PowerShell 失败: {str(e)}"


@mcp.tool(name="run_powershell_script", description="通过 pyautogui 向活动的 PowerShell 窗口发送命令")
def run_powershell_script(script: Annotated[
    str, Field(description="要在 PowerShell 窗口中执行的脚本命令", examples=["Get-Location"])]) -> str:
    """通过 pyautogui 向活动的 PowerShell 窗口发送命令"""
    try:
        print("-" * 50)
        print(f"run_powershell_script (pyautogui): {script}")
        print("-" * 50)

        processes = get_powershell_processes()
        if not processes:
            return "没有找到运行中的 PowerShell 进程，请先打开 PowerShell 窗口"

        if not activate_powershell_window():
            return "无法激活 PowerShell 窗口，请确保 PowerShell 窗口未被遮挡且存在"

        pyautogui.hotkey('ctrl', 'c')
        time.sleep(0.2)

        pyautogui.press('end')
        time.sleep(0.1)

        pyautogui.write(script, interval=0.02)
        time.sleep(0.5)
        pyautogui.press('enter')

        return f"命令已通过键盘模拟发送到 PowerShell 窗口: {script}"

    except Exception as e:
        return f"发送 PowerShell 命令失败: {str(e)}"


@mcp.tool(name="execute_powershell_command", description="直接在后台执行 PowerShell 命令并返回结果")
def execute_powershell_command(command: Annotated[str, Field(...)]) -> str:
    """直接执行 PowerShell 命令并返回结果"""
    try:
        log(f"Executing: {command}")

        stdout, stderr, returncode = run_powershell_command(command)
        if returncode != 0:
            return f"命令执行失败: {stderr}"
        return f"命令执行成功:\n{stdout}" if stdout else "命令执行成功，没有输出"
    except Exception as e:
        return f"执行失败: {str(e)}"


if __name__ == '__main__':
    mcp.run(transport="stdio")

    # print(">>> 正在测试打开新窗口...")
    # print(open_new_powershell())
    #
    # # 稍微等长一点，确保窗口已经弹出来并在前台
    #
    # print("\n>>> 正在测试向窗口发送命令...")
    # print(run_powershell_script("cd E:/python/AgentMAX"))
    # time.sleep(1)
    #
    # run_powershell_script("npm create vue@latest")
    #
    # print("\n>>> 正在测试后台直接执行命令...")
    # # 之前报错是因为把 process_list_str (中文文本) 传给了执行函数，现在修正为真实的命令
    # print(execute_powershell_command("Get-Location"))
