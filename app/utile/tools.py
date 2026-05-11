from app.tools.browser_tools import get_stdio_browser_tools
from app.tools.mysql_tools import get_stdio_mysql_tools
from app.tools.powshell_tools import get_stdio_powershell_tools
from app.tools.shell_tools import get_stdio_terminal_tools
from app.tools.vm_tools import get_stdio_vm_tools

class Tools:
    def __init__(self):
        # 先定义属性占位
        self.shell = []
        self.browser_tools = []
        self.mysql_tools = []
        self.vm_tools = []
        self.powershell_tools = []
        self.rag_tools = []

    @classmethod
    async def create(cls):
        """异步工厂方法：负责 await 所有的异步工具并返回实例"""
        instance = cls()
        instance.shell = await get_stdio_terminal_tools()
        instance.browser_tools = await get_stdio_browser_tools()
        instance.mysql_tools = await get_stdio_mysql_tools()
        instance.vm_tools = await get_stdio_vm_tools()
        instance.powershell_tools = await get_stdio_powershell_tools()
        from app.tools.rag_tolls import get_stdio_rag_tools
        instance.rag_tools = await get_stdio_rag_tools()
        return instance