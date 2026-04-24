from langchain_community.embeddings import DashScopeEmbeddings
from langchain_openai import ChatOpenAI
from openai.types import Embedding
from pydantic import SecretStr

llm_qwen = ChatOpenAI(
    model="qwen3.6-plus",
    base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
    api_key=SecretStr(""),
    temperature=0,
)
embedding_model=DashScopeEmbeddings(model="text-embedding-v4",dashscope_api_key="")