from __future__ import annotations

import asyncio
import logging
import re
import time
import uuid
from typing import Any

import uvicorn
from fastapi import FastAPI, HTTPException
from langchain.agents import create_agent
from langgraph.checkpoint.redis import AsyncRedisSaver
from pydantic import BaseModel, Field, field_validator

from app.Agnet.coding_agent import CodingAgentExecutor, CodingExecutionResult
from app.Agnet.chat_agent import ChatMode, SimpleChatAgent, resolve_chat_mode
from app.controller.upload import router as upload_router
from app.model.qwen import llm_backend, llm_frontend, llm_qwen
from app.rag.vector_store import VectorStore
from app.utile.tools import Tools


DESIGNER_PROMPT = """
你是资深全栈产品架构师和 UI/UX 设计智能体。把用户需求和上传资料转化为 Coding Agent 可直接执行的完整项目开发蓝图。

规则：
1. 上传资料是主要事实来源，不臆造品牌、功能和数据。
2. 区分资料明确要求、合理推断、冲突和待确认项。
3. 方案具体到页面、模块、组件、状态、响应式行为、数据库、后端接口、技术约束和验收标准。
4. 不编写业务代码，只输出设计与开发蓝图。
5. 第一行必须输出 PROJECT_SLUG: lowercase-kebab-case；名称要稳定描述项目，同一项目的后续请求必须使用相同名称。

输出控制在 3000 字以内，包含：PROJECT_SLUG、项目理解、资料依据、页面模块、视觉与交互、MySQL 数据模型、Spring Boot API/DTO 共享契约、验收清单。
"""


class ChatRequest(BaseModel):
    message: str
    thread_id: str = Field(min_length=1)
    mode: ChatMode = "auto"

    @field_validator("thread_id")
    @classmethod
    def validate_thread_id(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("thread_id cannot be empty; call /newConfig first")
        return value


class Agent:
    def __init__(self, tools: Tools, checkpointer: AsyncRedisSaver):
        self.designer = create_agent(
            model=llm_qwen,
            tools=[],
            system_prompt=DESIGNER_PROMPT,
            checkpointer=checkpointer,
            name="web_design_agent",
        )
        self.coding_executor = CodingAgentExecutor(
            model=llm_qwen,
            frontend_model=llm_frontend,
            backend_model=llm_backend,
            tools=tools,
            checkpointer=checkpointer,
            max_attempts=2,
        )

    @classmethod
    async def create(cls, checkpointer: AsyncRedisSaver):
        return cls(await Tools.create(), checkpointer)

    async def run(
        self,
        request: ChatRequest,
        design_context: str,
    ) -> tuple[str, CodingExecutionResult]:
        designer_input = f"""
用户需求：
{request.message}

当前会话上传资料的检索内容：
{design_context}

请输出可直接交给 Coding Agent 执行的网页开发蓝图。
"""
        started = time.perf_counter()
        logging.info(
            "[agent:designer] start thread_id=%s user_chars=%d context_chars=%d",
            request.thread_id,
            len(request.message),
            len(design_context),
        )
        try:
            design_result = await asyncio.wait_for(
                self.designer.ainvoke(
                    {"messages": [("user", designer_input)]},
                    config={"configurable": {"thread_id": f"{request.thread_id}:designer"}},
                ),
                timeout=120,
            )
            design_brief = _message_text(design_result["messages"][-1].content)
        except Exception as exc:
            logging.exception(
                "[agent:designer] failed thread_id=%s error_type=%s; continuing with uploaded context",
                request.thread_id,
                type(exc).__name__,
            )
            design_brief = (
                f"设计智能体未完成（{type(exc).__name__}）。编码智能体必须直接依据用户需求和上传资料，"
                "先确定共享 API/DTO/数据库契约，再实现项目。"
            )
        logging.info(
            "[agent:designer] complete thread_id=%s elapsed=%.2fs output_chars=%d",
            request.thread_id,
            time.perf_counter() - started,
            len(design_brief),
        )
        logging.info("[agent:coding] start thread_id=%s", request.thread_id)
        started = time.perf_counter()
        coding_result = await self.coding_executor.execute(
            user_request=request.message,
            design_context=design_context,
            design_brief=design_brief,
            thread_id=request.thread_id,
        )
        logging.info(
            "[agent:coding] complete thread_id=%s elapsed=%.2fs succeeded=%s attempts=%d",
            request.thread_id,
            time.perf_counter() - started,
            coding_result.succeeded,
            coding_result.attempts,
        )
        return design_brief, coding_result


def _message_text(content: Any) -> str:
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts = []
        for item in content:
            if isinstance(item, str):
                parts.append(item)
            elif isinstance(item, dict) and item.get("text"):
                parts.append(str(item["text"]))
        return "\n".join(parts)
    return str(content)


app = FastAPI(title="AgentMAX Web Design Agent")
app.include_router(upload_router)
active_build_threads: set[str] = set()
logging.getLogger("mcp").setLevel(logging.WARNING)


@app.post("/chat")
async def chat_endpoint(request: ChatRequest):
    request_started = time.perf_counter()
    logging.info(
        "[chat] received thread_id=%s requested_mode=%s message_chars=%d message=%r",
        request.thread_id,
        request.mode,
        len(request.message),
        request.message[:200],
    )
    if request.mode == "auto" and request.thread_id in active_build_threads:
        selected_mode = "build"
    else:
        selected_mode = resolve_chat_mode(request.message, request.mode)
    if selected_mode == "build":
        active_build_threads.add(request.thread_id)
    logging.info(
        "[router] selected thread_id=%s mode=%s sticky_build=%s",
        request.thread_id,
        selected_mode,
        request.thread_id in active_build_threads,
    )
    try:
        async with AsyncRedisSaver.from_conn_string("redis://localhost:6379") as memory:
            await memory.setup()
            logging.info("[memory] ready thread_id=%s", request.thread_id)
            retrieval_started = time.perf_counter()
            context_strategy = "full_project" if selected_mode == "build" else "relevant_chat"
            logging.info(
                "[rag] retrieval start thread_id=%s strategy=%s",
                request.thread_id,
                context_strategy,
            )
            vector_store = VectorStore()
            if selected_mode == "build":
                design_context = await asyncio.to_thread(
                    vector_store.build_project_context,
                    request.message,
                    thread_id=request.thread_id,
                )
            else:
                design_context = await asyncio.to_thread(
                    vector_store.build_design_context,
                    request.message,
                    thread_id=request.thread_id,
                )
            sources = sorted(set(re.findall(r"来源：([^；\n]+)", design_context)))
            logging.info(
                "[rag] retrieval complete thread_id=%s strategy=%s elapsed=%.2fs context_chars=%d sources=%s summary=%r",
                request.thread_id,
                context_strategy,
                time.perf_counter() - retrieval_started,
                len(design_context),
                sources or ["none"],
                design_context.splitlines()[0] if design_context else "empty",
            )
            if selected_mode == "chat":
                logging.info("[agent:chat] start thread_id=%s", request.thread_id)
                agent_started = time.perf_counter()
                message = await SimpleChatAgent(llm_qwen, memory).run(
                    request.message,
                    request.thread_id,
                    design_context,
                )
                logging.info(
                    "[agent:chat] complete thread_id=%s elapsed=%.2fs output_chars=%d total_elapsed=%.2fs",
                    request.thread_id,
                    time.perf_counter() - agent_started,
                    len(message),
                    time.perf_counter() - request_started,
                )
                return {
                    "status": "success",
                    "mode": "chat",
                    "message": message,
                    "design_brief": "",
                    "coding_plan": "",
                    "review_report": "",
                    "test_report": "",
                    "test_snippet_comment": "",
                    "attempts": 0,
                    "preview_url": "",
                }

            tools_started = time.perf_counter()
            logging.info("[tools] loading MCP tools thread_id=%s", request.thread_id)
            agent = await Agent.create(memory)
            logging.info(
                "[tools] MCP tools ready thread_id=%s elapsed=%.2fs",
                request.thread_id,
                time.perf_counter() - tools_started,
            )
            design_brief, coding_result = await agent.run(request, design_context)
    except Exception as exc:
        logging.exception(
            "[workflow] failed thread_id=%s elapsed=%.2fs",
            request.thread_id,
            time.perf_counter() - request_started,
        )
        raise HTTPException(status_code=500, detail=f"Agent workflow failed: {exc}") from exc

    preview_url = ""
    match = re.search(r"PREVIEW_URL:\s*(https?://[^\s>\]]+)", coding_result.final_report)
    message = coding_result.final_report
    if match:
        preview_url = match.group(1)
        message = message.replace(match.group(0), "").strip()

    logging.info(
        "[chat] complete thread_id=%s mode=build status=%s elapsed=%.2fs output_chars=%d",
        request.thread_id,
        "success" if coding_result.succeeded else "blocked",
        time.perf_counter() - request_started,
        len(message),
    )
    return {
        "status": "success" if coding_result.succeeded else "blocked",
        "mode": "build",
        "message": message,
        "design_brief": design_brief,
        "coding_plan": coding_result.plan,
        "review_report": coding_result.review_report,
        "test_report": coding_result.test_report,
        "test_snippet_comment": coding_result.test_snippet_comment,
        "attempts": coding_result.attempts,
        "preview_url": preview_url,
    }


@app.get("/newConfig")
def new_config():
    thread_id = str(uuid.uuid4())
    return {"status": "success", "thread_id": thread_id, "message": thread_id}


if __name__ == "__main__":
    uvicorn.run(app, host="localhost", port=7083)
