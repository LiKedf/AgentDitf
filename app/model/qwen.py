from langchain_community.embeddings import DashScopeEmbeddings
from langchain_openai import ChatOpenAI
from openai.types import Embedding
from pydantic import SecretStr

llm_qwen = ChatOpenAI(
    model="qwen3.7-flash",
    base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
    api_key=SecretStr("sk-3d4338ce1a0f48f691b316a9e61c4a20"),
    temperature=0,
)
qian_qwen = ChatOpenAI(
    model="qwen3.7-flash",
    base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
    api_key=SecretStr("sk-3d4338ce1a0f48f691b316a9e61c4a20"),
    temperature=0,
)
def create_coding_model() -> ChatOpenAI:
    return ChatOpenAI(
        model="qwen3.7-flash",
        base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
        api_key=qian_qwen.openai_api_key,
        temperature=0,
    )


llm_frontend = create_coding_model()
llm_backend = create_coding_model()
embedding_model=DashScopeEmbeddings(model="text-embedding-v4",dashscope_api_key="sk-3d4338ce1a0f48f691b316a9e61c4a20")
