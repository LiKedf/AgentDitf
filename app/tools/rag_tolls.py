from app.utile.mcp import create_mcp_stdio_client
import os


async def get_stdio_rag_tools():
    # 获取项目根目录 (E:/python/AgentMAX)
    # 假设当前文件在 app/utile/ 下，向上退两级就是根目录
    project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

    # 复制当前环境变量，并加入 PYTHONPATH
    env = os.environ.copy()
    env["PYTHONPATH"] = project_root

    params = {
        "command": "python",
        "args": [
            "-m", "app.rag.rag"  # 改为模块化启动
        ],
        "env": env  # 传递环境变量 (注意：需要你的 create_mcp_stdio_client 底层支持透传 env 参数)
    }
    client, tools = await create_mcp_stdio_client("rag.py", params)
    return tools