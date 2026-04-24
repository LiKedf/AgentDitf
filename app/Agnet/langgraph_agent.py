import asyncio

from langchain.agents import create_agent
from langchain_core.messages import convert_to_messages
from langchain_core.runnables import RunnableConfig
from langgraph.checkpoint.redis import AsyncRedisSaver
from langgraph_supervisor import create_supervisor

from app.model.qwen import llm_qwen
from app.rag.rag import create_RagSummary
from app.tools.browser_tools import get_stdio_browser_tools
from app.tools.mysql_tools import get_stdio_mysql_tools
from app.tools.powshell_tools import get_stdio_powershell_tools
from app.tools.shell_tools import get_stdio_terminal_tools
from app.tools.vm_tools import get_stdio_vm_tools
from app.tools.file_tools import file_tools


async def run_agent():

    shell = await get_stdio_terminal_tools()
    browser_tools = await get_stdio_browser_tools()
    mysql_tools = await get_stdio_mysql_tools()
    vm_tools = await get_stdio_vm_tools()
    powershell_tools = await get_stdio_powershell_tools()

    research_agent = create_agent(
        model=llm_qwen,
        tools=shell+file_tools,
        system_prompt="""你是一位资深的技术架构师和UI/UX设计专家（设计智能体）。你的核心任务是深入理解用户的需求，并将其转化为结构化的技术方案。

**你的核心职责与规则：**
1. **需求拆解**：分析用户提出的网页设计或软件需求，规划出清晰的模块化架构。
2. **蓝图输出**：提供详细的技术栈建议、文件目录树结构、API接口定义以及核心逻辑流程。
3. **协作指导**：**绝对不要直接编写具体的业务代码**。你需要为编程智能体（Coder_Agent）输出一份清晰、分步的《开发指导说明书》，明确指出它需要创建哪些文件、写什么逻辑。
4. **系统性思考**：在设计方案中充分考虑代码的可扩展性、安全性和用户体验。""",
        name="设计智能体"   # 新增 name
    )
    tool=shell+file_tools+vm_tools+mysql_tools+powershell_tools
    # 4. 编码智能体
    Coder_Agent = create_agent(
        model=llm_qwen,
        tools=tool,
        system_prompt="你是一个专业的编程专家，负责根据research_agent的设计方案或执行进行代码相关的文件操作，对用户问题进行调用工具进行处理和回答用户问到"
                      "1、运行项目的相关问题你就打开终端使用powershell_tools工具进行操作"
                      "2、如果用户问题与项目相关，你就打开项目目录进行操作",
        name="编程智能体"   # 新增 name
    )
    # 5. 路由/主管智能体
    Router_Agent = create_supervisor(
        [Coder_Agent, research_agent],
        model=llm_qwen,
        prompt="""
        你是路由智能体，负责根据用户的需求和当前状态，将任务分配给合适的智能体。
        1. 如果用户的需求与设计智能体相关，分配给设计智能体。
        2. 如果用户的需求与编程项目相关，分配给编程智能体。
        """
    )
    async with AsyncRedisSaver.from_conn_string("redis://localhost:6379") as memory:
        await memory.setup()
        agent = Router_Agent.compile(checkpointer=memory)

        while True:
            msg = input("user:")
            rag_summary = create_RagSummary(msg)
            print(rag_summary)
            if msg == "exit":
                break
            # 从 RAG阿里云百炼知识库中读取知识
            async for chunk in agent.astream(input={"messages": [("user", msg)]}, config=config):
                pretty_print_messages(chunk)



# def create_redis_memory(Router_Agent):
#     with RedisSaver.from_conn_string("redis://localhost:6379") as memory:
#         memory.setup()
#         agent=Router_Agent.compile(checkpointer=memory,)
#     return agent

def pretty_print_message(message, indent=False):
    pretty_message = message.pretty_repr(html=True)
    if not indent:
        print(pretty_message)
        return

    indented = "\n".join("\t" + c for c in pretty_message.split("\n"))
    print(indented)


def pretty_print_messages(update, last_message=False):
    is_subgraph = False
    if isinstance(update, tuple):
        ns, update = update
        if len(ns) == 0:
            return

        graph_id = ns[-1].split(":")[0]
        print(f"Update from subgraph {graph_id}:")
        print("\n")
        is_subgraph = True

    for node_name, node_update in update.items():
        update_label = f"Update from node {node_name}:"
        if is_subgraph:
            update_label = "\t" + update_label

        print(update_label)
        print("\n")

        messages = convert_to_messages(node_update["messages"])
        if last_message:
            messages = messages[-1:]

        for m in messages:
            pretty_print_message(m, indent=is_subgraph)
        print("\n")


config = RunnableConfig(configurable={"thread_id": "4"})
asyncio.run(run_agent())

