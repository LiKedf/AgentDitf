from __future__ import annotations

import json
import os
import re
import subprocess
from pathlib import Path
from typing import Annotated

from mcp.server.fastmcp import FastMCP
from pydantic import Field


mcp = FastMCP("Workspace Shell Tools")
WORKSPACE_ROOT = Path(__file__).resolve().parents[2]
BLOCKED_PATTERNS = (
    r"(^|[;&|]\s*)rm\s",
    r"\bremove-item\b",
    r"\bdel\s+/[sq]",
    r"\bformat\s+[a-z]:",
    r"\bshutdown\b",
    r"git\s+reset\s+--hard",
    r"git\s+clean\s+-[a-z]*f",
)


def _resolve_working_directory(value: str) -> Path:
    path = Path(value) if value else WORKSPACE_ROOT
    if not path.is_absolute():
        path = WORKSPACE_ROOT / path
    path = path.resolve()
    if not path.is_relative_to(WORKSPACE_ROOT):
        raise ValueError(f"Working directory must stay inside: {WORKSPACE_ROOT}")
    if not path.is_dir():
        raise ValueError(f"Working directory does not exist: {path}")
    return path


@mcp.tool(name="shell", description="在工作区目录内执行一次性 PowerShell 命令并返回退出码、stdout 和 stderr。")
def run_shell(
    command: Annotated[str, Field(description="一次性命令；长期服务请使用 start_project_service")],
    working_directory: Annotated[str, Field(description="工作区内的执行目录")] = ".",
    timeout_seconds: Annotated[int, Field(ge=1, le=600, description="命令超时秒数")] = 120,
) -> str:
    if any(re.search(pattern, command, flags=re.IGNORECASE) for pattern in BLOCKED_PATTERNS):
        raise ValueError("Command is blocked by workspace safety policy")
    cwd = _resolve_working_directory(working_directory)
    env = os.environ.copy()
    env.update(
        {
            "GIT_TERMINAL_PROMPT": "0",
            "PYTHONIOENCODING": "utf-8",
            "NODE_NO_WARNINGS": "1",
        }
    )
    try:
        completed = subprocess.run(
            ["powershell", "-NoProfile", "-NonInteractive", "-Command", command],
            cwd=cwd,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout_seconds,
            env=env,
            shell=False,
        )
        result = {
            "command": command,
            "cwd": str(cwd),
            "exit_code": completed.returncode,
            "stdout": completed.stdout[-12000:],
            "stderr": completed.stderr[-12000:],
        }
    except subprocess.TimeoutExpired as exc:
        result = {
            "command": command,
            "cwd": str(cwd),
            "exit_code": None,
            "timed_out": True,
            "timeout_seconds": exc.timeout,
        }
    return json.dumps(result, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    mcp.run(transport="stdio")
