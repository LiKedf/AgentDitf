import psutil

from app.utile.mcp import create_mcp_stdio_client


async def get_stdio_terminal_tools():
    params={
        "command":"python",
        "args":[
            "E:/python/AgentMAX/app/mcp/shell_tools.py"
        ],
    }
    client,tools=await create_mcp_stdio_client("shell_tools.py",params)
    return tools


