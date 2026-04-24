import asyncio
import uvicorn
from fastapi import FastAPI
from pydantic import BaseModel

from langchain.agents import create_agent
from langgraph.checkpoint.redis import AsyncRedisSaver
from langgraph_supervisor import create_supervisor
from langchain_core.runnables import RunnableConfig

from app.model.qwen import llm_qwen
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
            tools=tools.shell+file_tools+ tools.browser_tools + tools.mysql_tools + tools.vm_tools + tools.powershell_tools,
            system_prompt="你是一个专业的编程专家，负责根据research_agent的设计方案或执行进行代码相关的文件操作，对用户问题进行调用工具进行处理和回答用户问到"
                          "1、运行项目的相关问题你就打开终端使用powershell_tools工具进行操作"
                          "2、如果用户问题与项目相关，你就打开项目目录进行操作"
                          "3、如果用户问题与数据库相关，你就打开mysql_tools工具进行操作",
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
    thread_id: str = "4"


@app.post("/chat")
async def chat_endpoint(request: ChatRequest):
    # 1. 创建 Agent
    agent = await Agent.create()

    async with AsyncRedisSaver.from_conn_string("redis://localhost:6379") as memory:
        await memory.setup()
        compiled_graph = agent.Router_Agent.compile(checkpointer=memory)

        # 2. config 必须传标准的字典格式
        run_config = {"configurable": {"thread_id": request.thread_id}}

        # 3. 收集最终的大模型回复
        final_message = ""

        async for chunk in compiled_graph.astream(
                input={"messages": [("user", request.message)]},
                config=run_config
        ):
            print("当前收到数据包：", chunk)  # 在控制台打印，方便调试

            for node_name, node_state in chunk.items():
                if "messages" in node_state and len(node_state["messages"]) > 0:
                    # 提取最后一条消息的内容
                    final_message = node_state["messages"][-1].content.strip()

        # 4. 返回给前端 JSON 数据
        return {"status": "success", "message": final_message}

if __name__ == "__main__":
    # 使用 uvicorn 启动 FastAPI 实例
    uvicorn.run(app, host="localhost", port=7082)
