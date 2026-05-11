from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import PromptTemplate
from mcp.server.fastmcp import FastMCP
from typing import Annotated
from pydantic import Field
from app.model.qwen import llm_qwen
from app.rag.vector_store import VectorStore

mcp=FastMCP()

@mcp.tool(name="create_RagSummary",description="创建 RAG 摘要向量库检索文档")
def create_RagSummary(query:Annotated[str,Field(description="用户问题",example="你好,前端页面有哪些知识体系")]):
    """创建 RAG 摘要"""
    models=llm_qwen
    retriever=VectorStore().get_retriever()     #检索器初始化
    #提示词模板
    prompt=PromptTemplate.from_template(
        "请根据以下文档简洁回答问题：{context}\n问题：{query}"
    )
    content=""
    counter=0
    for doc in retriever.invoke(query):
        counter+=1
        content += f"【参考资料{counter}】:参考资料:{doc.page_content}|参考元数据:{doc.metadata}\n"

    chain=prompt|models|StrOutputParser()
    return chain.invoke({"context":content,"query":query})


if __name__=="__main__":
    mcp.run(transport="stdio")
    # res=create_RagSummary("你好,前端页面有哪些知识体系")
    # print(res)
