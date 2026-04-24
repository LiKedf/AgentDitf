import psutil

from app.utile.mcp import create_mcp_stdio_client


async def get_stdio_vm_tools():
    params={
        "command":"python",
        "args":[
            "E:/python/AgentMAX/app/mcp/vm.py"
        ],
    }
    client,tools=await create_mcp_stdio_client("vm.py",params)
    return tools


