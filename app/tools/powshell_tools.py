import psutil

from app.utile.mcp import create_mcp_stdio_client

async def get_stdio_powershell_tools():
    params={
        "command":"python",
        "args":[
            "E:/python/AgentMAX/app/mcp/windows_mcp.py"
        ],
    }
    client,tools=await create_mcp_stdio_client("windows_mcp.py",params)
    return tools
