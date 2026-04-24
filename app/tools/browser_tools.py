import psutil

from app.utile.mcp import create_mcp_stdio_client

async def get_stdio_browser_tools():
    params={
        "command":"python",
        "args":[
            "E:/python/AgentMAX/app/mcp/brower.py"
        ],
    }
    client,tools=await create_mcp_stdio_client("brower.py",params)
    return tools
