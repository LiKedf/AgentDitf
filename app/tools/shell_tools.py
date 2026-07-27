from app.tools.mcp_loader import load_mcp_tools


async def get_stdio_terminal_tools():
    return await load_mcp_tools("shell_tools.py", "app.mcp.shell_tools")
