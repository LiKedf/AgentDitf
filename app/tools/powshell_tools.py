from app.tools.mcp_loader import load_mcp_tools


async def get_stdio_powershell_tools():
    return await load_mcp_tools("windows_mcp.py", "app.mcp.windows_mcp")
