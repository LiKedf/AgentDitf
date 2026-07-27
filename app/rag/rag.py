from typing import Annotated

from mcp.server.fastmcp import FastMCP
from pydantic import Field

from app.rag.vector_store import VectorStore


mcp = FastMCP()


@mcp.tool(
    name="create_RagSummary",
    description="检索当前会话上传的网页设计资料，并返回带来源的设计上下文。",
)
def create_rag_summary(
    query: Annotated[str, Field(description="用户的网页设计或开发需求")],
    thread_id: Annotated[str, Field(description="当前会话 ID")] = "global",
) -> str:
    return VectorStore().build_design_context(query, thread_id=thread_id)


if __name__ == "__main__":
    mcp.run(transport="stdio")
