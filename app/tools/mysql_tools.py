import psutil

from app.utile.mcp import create_mcp_stdio_client

async def get_stdio_mysql_tools():
    params={
        "command":"python",
        "args":[
            "E:/python/AgentMAX/app/mcp/mysql_tools.py"
        ],
    }
    client,tools=await create_mcp_stdio_client("mysql_tools.py",params)
    return tools
