from app.tools.mcp_loader import load_mcp_tools


async def get_stdio_browser_tools():
    return await load_mcp_tools("browser.py", "app.mcp.brower")
