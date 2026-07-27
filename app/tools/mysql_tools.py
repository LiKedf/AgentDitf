from app.tools.mcp_loader import load_mcp_tools


async def get_stdio_mysql_tools():
    return await load_mcp_tools("mysql_tools.py", "app.mcp.mysql_tools")
