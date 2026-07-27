from __future__ import annotations

from pathlib import Path

from langchain_chroma import Chroma
from langchain_core.documents import Document

from app.model.qwen import embedding_model
from app.rag.design_knowledge import build_design_queries, format_design_context, prepare_design_chunks
from app.utile.congfig_handler import chroma_config
from app.utile.file_handler import get_file_md5_hex, listdir_with_allowed_type, pdf_loader, txt_loader, word_loader
from app.utile.path_tool import get_abs_path


class VectorStore:
    def __init__(self, chroma: Chroma | None = None):
        persist_directory = get_abs_path(chroma_config["prompt_path"])
        Path(persist_directory).mkdir(parents=True, exist_ok=True)
        self.chroma = chroma or Chroma(
            collection_name=chroma_config["collection_name"],
            persist_directory=persist_directory,
            embedding_function=embedding_model,
        )

    def get_retriever(self, thread_id: str | None = None):
        search_kwargs: dict = {"k": chroma_config.get("k", 8)}
        if thread_id:
            search_kwargs["filter"] = {"thread_id": thread_id}
        return self.chroma.as_retriever(search_type="mmr", search_kwargs=search_kwargs)

    def add_design_documents(self, documents: list[Document], *, thread_id: str, document_id: str, filename: str) -> int:
        chunks, ids = prepare_design_chunks(
            documents,
            thread_id=thread_id,
            document_id=document_id,
            filename=filename,
            chunk_size=chroma_config.get("chunk_size", 800),
            chunk_overlap=chroma_config.get("chunk_overlap", 120),
        )
        if chunks:
            self.chroma.add_documents(chunks, ids=ids)
        return len(chunks)

    def search_design_documents(self, query: str, *, thread_id: str | None = None, k: int | None = None) -> list[Document]:
        limit = k or chroma_config.get("k", 8)
        queries = build_design_queries(query)
        per_query = max(2, limit // len(queries) + 1)
        scoped: list[Document] = []
        shared: list[Document] = []
        for retrieval_query in queries:
            if thread_id:
                scoped.extend(
                    self.chroma.similarity_search(
                        retrieval_query,
                        k=per_query,
                        filter={"thread_id": thread_id},
                    )
                )
            shared.extend(
                self.chroma.similarity_search(
                    retrieval_query,
                    k=per_query,
                    filter={"thread_id": "global"},
                )
            )
        combined: list[Document] = []
        seen: set[tuple] = set()
        for document in [*scoped, *shared]:
            key = (
                document.metadata.get("document_id"),
                document.metadata.get("chunk_index"),
                document.page_content,
            )
            if key not in seen:
                seen.add(key)
                combined.append(document)
            if len(combined) >= limit:
                break
        return combined

    def build_design_context(self, query: str, *, thread_id: str | None = None, k: int | None = None) -> str:
        return format_design_context(self.search_design_documents(query, thread_id=thread_id, k=k))

    def get_session_documents(self, thread_id: str) -> list[Document]:
        result = self.chroma.get(
            where={"thread_id": thread_id},
            include=["documents", "metadatas"],
        )
        texts = result.get("documents") or []
        metadatas = result.get("metadatas") or []
        documents = [
            Document(page_content=text, metadata=metadata or {})
            for text, metadata in zip(texts, metadatas)
            if text
        ]
        return sorted(
            documents,
            key=lambda item: (
                str(item.metadata.get("filename", "")),
                int(item.metadata.get("chunk_index", 0)),
            ),
        )

    def build_project_context(
        self,
        query: str,
        *,
        thread_id: str,
        max_characters: int | None = None,
    ) -> str:
        budget = max_characters or chroma_config.get("build_context_max_characters", 60000)
        session_documents = self.get_session_documents(thread_id)
        if not session_documents:
            return "[开发上下文] strategy=empty files=0 chunks=0 included=0 truncated=false\n未找到当前会话上传资料。"

        filenames = list(dict.fromkeys(
            str(item.metadata.get("filename") or item.metadata.get("source") or "未知来源")
            for item in session_documents
        ))
        total_characters = sum(len(item.page_content) for item in session_documents)
        truncated = total_characters > budget
        if truncated:
            relevant = self.search_design_documents(
                query,
                thread_id=thread_id,
                k=min(24, max(8, len(session_documents))),
            )
            relevant_keys = {
                (item.metadata.get("document_id"), item.metadata.get("chunk_index"))
                for item in relevant
                if item.metadata.get("thread_id") in {None, thread_id}
            }
            prioritized = sorted(
                session_documents,
                key=lambda item: (
                    (item.metadata.get("document_id"), item.metadata.get("chunk_index"))
                    not in relevant_keys,
                    str(item.metadata.get("filename", "")),
                    int(item.metadata.get("chunk_index", 0)),
                ),
            )
        else:
            prioritized = session_documents

        manifest = "\n".join(f"- {filename}" for filename in filenames)
        header = (
            f"[开发上下文] strategy={'relevance_then_full' if truncated else 'full_session'} "
            f"files={len(filenames)} chunks={len(session_documents)} "
            f"source_chars={total_characters} truncated={str(truncated).lower()}\n"
            f"[文件清单]\n{manifest}\n\n[文件内容]\n"
        )
        content_budget = max(1000, budget - len(header))
        content = format_design_context(prioritized, max_characters=content_budget)
        included = content.count("[资料 ")
        return header.replace(
            "\n[文件清单]",
            f" included={included}\n[文件清单]",
            1,
        ) + content

    def load_documents(self, path: str, thread_id: str = "global") -> int:
        total = 0
        allowed = tuple(f".{item.lstrip('.')}" for item in chroma_config["allow_duplicate_file_type"])
        for file_path in listdir_with_allowed_type(get_abs_path(path), allowed):
            extension = Path(file_path).suffix.lower()
            if extension == ".pdf":
                documents = pdf_loader(file_path)
            elif extension == ".docx":
                documents = word_loader(file_path)
            elif extension == ".txt":
                documents = txt_loader(file_path)
            else:
                continue
            document_id = get_file_md5_hex(file_path) or Path(file_path).name
            total += self.add_design_documents(
                documents,
                thread_id=thread_id,
                document_id=document_id,
                filename=Path(file_path).name,
            )
        return total
