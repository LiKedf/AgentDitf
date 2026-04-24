# 发送命令行指令
import subprocess
import os
import sys
from mcp.server.fastmcp import FastMCP
from typing import Annotated
from pydantic import Field

mcp = FastMCP("Shell Tools")


def log_error(msg: str):
    """
    重要：将内部日志或报错打印到标准错误 (stderr)。
    绝对不能用普通的 print()，否则会破坏 MCP 基于 stdout 的 JSON 协议！
    """
    print(msg, file=sys.stderr)


@mcp.tool(name="shell", description="执行命令行指令")
def run_shell(command: Annotated[str, Field(description="命令行指令", examples=["dir -al", "npm run dev"])]) -> str:
    try:
        if "rm" in command:
            return "错误：安全限制，禁止使用 rm 命令。"

        # 1. 设置环境变量
        env = os.environ.copy()
        env["GIT_TERMINAL_PROMPT"] = "0"  # 禁用 Git 凭证输入提示
        env["PYTHONIOENCODING"] = "utf-8"  # 强制 Python 子进程输出 UTF-8
        env["NODE_NO_WARNINGS"] = "1"  # 减少 Node.js 无关警告

        # 2. 执行命令 (核心修复区)
        res = subprocess.run(
            command,
            shell=True,
            capture_output=True,
            timeout=60,  # 超过 60 秒强行终止
            env=env,
            encoding='utf-8',  # 强制要求以 utf-8 解码终端输出
            errors='replace'  # 遇到无法解码的奇葩字符直接替换为 ?，绝不崩溃报错
        )

        if res.returncode != 0:
            # 如果出错但 stderr 为空，返回 stdout 或兜底提示
            error_output = res.stderr if res.stderr else res.stdout
            return error_output if error_output else f"命令执行失败，退出码: {res.returncode}"

        # 如果命令成功但没有输出，给 Agent 一个明确的反馈
        return res.stdout if res.stdout.strip() else "命令执行成功，无输出信息。"

    except subprocess.TimeoutExpired as e:
        error_msg = f"命令执行超时 (超过 {e.timeout} 秒被强行终止): {command}\n可能是因为命令卡死或需要用户输入。"
        log_error(error_msg)
        return error_msg
    except Exception as e:
        error_msg = f"执行异常: {str(e)}"
        log_error(error_msg)
        return error_msg


# 注：移除了没加防护的 run_shell_by_poppen，统一使用高鲁棒性的 run_shell

if __name__ == '__main__':
    mcp.run(transport="stdio")