import asyncio

from app.tools.browser_tools import get_stdio_browser_tools
from app.tools.project_tools import get_stdio_project_tools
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
        self.project_tools = []
        self.rag_tools = []

    @classmethod
    async def create(cls):
        """异步工厂方法：负责 await 所有的异步工具并返回实例"""
        instance = cls()
        (
            instance.shell,
            instance.browser_tools,
            instance.vm_tools,
            instance.project_tools,
        ) = await asyncio.gather(
            get_stdio_terminal_tools(),
            get_stdio_browser_tools(),
            get_stdio_vm_tools(),
            get_stdio_project_tools(),
        )
        # Coding workflow writes SQL files and does not connect to a live DB.
        instance.mysql_tools = []
        return instance
