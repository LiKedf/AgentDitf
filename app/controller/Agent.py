import asyncio
import uuid

import uvicorn
from fastapi import FastAPI
from pydantic import BaseModel

from langchain.agents import create_agent
from langgraph.checkpoint.redis import AsyncRedisSaver
from langgraph_supervisor import create_supervisor
from langchain_core.runnables import RunnableConfig

from app.mcp.windows_mcp import log
from app.model.qwen import llm_qwen
from app.rag.rag import create_RagSummary
from app.tools.file_tools import file_tools
from app.utile.tools import Tools

app = FastAPI()


class Agent:
    def __init__(self, tools: Tools):
        self.research_agent = create_agent(
            model=llm_qwen,
            tools=tools.shell + tools.vm_tools,
            system_prompt="""你是一位资深的技术架构师和UI/UX设计专家（设计智能体）。你的核心任务是深入理解用户的需求，并将其转化为结构化的技术方案。

        **你的核心职责与规则：**
        1. **需求拆解**：分析用户提出的网页设计或软件需求，规划出清晰的模块化架构。
        2. **蓝图输出**：提供详细的技术栈建议、文件目录树结构、API接口定义以及核心逻辑流程。
        3. **协作指导**：**绝对不要直接编写具体的业务代码**。你需要为编程智能体（Coder_Agent）输出一份清晰、分步的《开发指导说明书》，明确指出它需要创建哪些文件、写什么逻辑。
        4. **系统性思考**：在设计方案中充分考虑代码的可扩展性、安全性和用户体验。""",
            name="设计智能体"
        )

        # 4. 编码智能体
        self.Coder_Agent = create_agent(
            model=llm_qwen,
            tools=tools.shell + file_tools + tools.browser_tools + tools.mysql_tools + tools.vm_tools + tools.powershell_tools,
            system_prompt="""你是一个专业的编程专家，负责根据设计方案进行代码相关的文件操作。
                1、运行项目的相关问题你就打开终端使用powershell_tools工具进行操作。
                2、如果用户问题与项目相关，你就打开项目目录进行操作。
                3、如果用户问题与数据库相关，你就打开mysql_tools工具进行操作。
                4、编写的网页代码你需要上传到虚拟机中。
                5、**【重要规则】**：使用vm的mcp工具把前端文件写进虚拟器当你成功将网页上传到虚拟机后，必须在回复内容的最后，按照以下精确格式提供网页的访问地址：
                PREVIEW_URL: http://192.168.30.128/agent/你的具体路径/index.html""",
            name="编程智能体"
        )

        # 5. 路由/主管智能体
        self.Router_Agent = create_supervisor(
            [self.Coder_Agent, self.research_agent],
            model=llm_qwen,
            prompt="""
                你是路由智能体，负责根据用户的需求和当前状态，将任务分配给合适的智能体。
                1. 如果用户的需求与设计智能体相关，分配给设计智能体。
                2. 如果用户的需求与编程项目相关，分配给编程智能体。
                """
        )

    @classmethod
    async def create(cls):
        tools_instance = await Tools.create()
        return cls(tools_instance)


class ChatRequest(BaseModel):
    message: str
    thread_id: str


import re  # 顶部记得导入 re


@app.post("/chat")
async def chat_endpoint(request: ChatRequest):
    agent = await Agent.create()

    async with AsyncRedisSaver.from_conn_string("redis://localhost:6379") as memory:
        await memory.setup()
        compiled_graph = agent.Router_Agent.compile(checkpointer=memory)

        run_config = {"configurable": {"thread_id": request.thread_id}}

        final_message = ""
        # rag_summary = create_RagSummary(request.message) # 视你的需求而定

        async for chunk in compiled_graph.astream(
                input={"messages": [("user", request.message)]},
                config=run_config
        ):
            print("当前收到数据包：", chunk)

            for node_name, node_state in chunk.items():
                if "messages" in node_state and len(node_state["messages"]) > 0:
                    final_message = node_state["messages"][-1].content
                    final_message=re.sub(r'[\U00010000-\U0010ffff]', '', final_message)
                    final_message=re.sub(r'\s+', '', final_message)



        # === 新增逻辑：提取大模型返回的 URL ===
        preview_url = ""
        # 匹配 PREVIEW_URL: 后面跟着的 http/https 链接
        match = re.search(r"PREVIEW_URL:\s*(https?://[^\s>\]]+)", final_message)
        if match:
            preview_url = match.group(1)
            # 可选：把这一行标记从给用户看的文本中删掉，让聊天界面更干净
            final_message = final_message.replace(match.group(0), "").strip()

        # 返回 JSON 时，带上 preview_url
        return {
            "status": "success",
            "message": final_message,
            "preview_url": preview_url  # 传给前端的独立字段
        }
@app.get("/newConfig")
def new_config():
    thread_id = uuid.uuid4()
    print(thread_id)
    return {"status": "success", "message": thread_id}


if __name__ == "__main__":
    # 使用 uvicorn 启动 FastAPI 实例
    uvicorn.run(app, host="localhost", port=7082)
