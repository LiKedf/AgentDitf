import asyncio

from langchain.agents import create_agent
from langchain_core.messages import AIMessage, ToolMessage
from langchain_core.prompts import PromptTemplate
from langchain_core.runnables import RunnableConfig
# 必须使用 aio 下的 AsyncRedisSaver
from langgraph.checkpoint.redis.aio import AsyncRedisSaver

from app.model.qwen import llm_qwen
from app.tools.mysql_tools import get_stdio_mysql_tools
from app.tools.powshell_tools import get_stdio_powershell_tools
from app.tools.shell_tools import get_stdio_terminal_tools
from app.tools.vm_tools import get_stdio_vm_tools
from app.tools.file_tools import file_tools


def format_debug_output(step:str,content:str)->None:
    print(f"【{step}】")
    print("="*40)
    print(content)
    print("="*40)

async def run_agent():
    # 需要使用 async with 建立异步 Redis 连接
    # 这里的 redis_url 请替换为你真实的 Redis 地址
    async with AsyncRedisSaver.from_conn_string("redis://localhost:6379") as memory:

        prompt =PromptTemplate.from_template(template="""
        你是一个专业的优秀工程师每次回答问题都是简洁的，你的名字是{name}
        
        #规范
        #如何使用终端工具Shell命令
        1. 打开终端
        2. 关闭终端
        3. 向终端输入命令 然后回车执行
        #注意打开终端后没有发送关闭终端指令，需要手动关闭终端命令
        #如何使用浏览器工具 在用户询问的问题中包含浏览器查询信息
        1，打开浏览器查询信息
        2，获得浏览器查询信息进行思考返回用户的问题
        #在虚拟机中执行命令
        ##核心
        简洁回答用户问题不说废话限制最多最多在100字以内
        """)


        shell_tools = await get_stdio_terminal_tools()
        powershell_tools=await get_stdio_powershell_tools()
        #browser_tools=await get_stdio_browser_tools()
        mysql_tools=await get_stdio_mysql_tools()
        vm_tools=await get_stdio_vm_tools()
        tools = file_tools + shell_tools+powershell_tools+vm_tools+mysql_tools
        config = RunnableConfig(configurable={"thread_id": "9"})

        agent = create_agent(
            model=llm_qwen,
            tools=tools,
            checkpointer=memory,
            debug=True,
            system_prompt=prompt.format(name="牧羊人"),
        )

        while True:
            msg = input("user:")
            if msg == "exit":
                break
            iteration_count=0

            #从 RAG阿里云百炼知识库中读取知识

            async for chunk in agent.astream(input={"messages": [("user", msg)]}, config=config):
                iteration_count+=1
                print(f"\n第{iteration_count}步执行：")
                print("="*30)
                item=chunk.items()
                for node_name,node_out_output in item:
                    if "messages" in node_out_output:
                        for msg in node_out_output["messages"]:
                            if isinstance(msg,AIMessage):
                                if msg.content:
                                    format_debug_output("AI思考",msg.content)
                                else:
                                    for tool in msg.tool_calls:
                                        format_debug_output("工具调用",f"{tool['name']}:{tool['args']}")
                            elif isinstance(msg,ToolMessage):
                                tool_name=getattr(msg,"name","unknown")
                                print(f"{tool_name}:{msg.content}")


                print("\n")




if __name__ == "__main__":
    asyncio.run(run_agent())