from app.tools.mcp_loader import load_mcp_tools


async def get_stdio_vm_tools():
    return await load_mcp_tools("vm.py", "app.mcp.vm")
