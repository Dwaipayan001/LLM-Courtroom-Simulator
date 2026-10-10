from __future__ import annotations

import asyncio
from dataclasses import dataclass
from pathlib import Path

from langchain_community.document_loaders import PyPDFLoader
from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document
from langchain_openai import OpenAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter


@dataclass(frozen=True, slots=True)
class RetrievedPassage:
    source: str
    page: int | None
    content: str

    def render(self) -> str:
        page_label = "unknown" if self.page is None else str(self.page)
        return f"Source: {self.source}; page: {page_label}\n{self.content}"


class LegalResearchService:
    """Lazily builds one immutable vector index for the configured legal record."""

    def __init__(self, document_path: Path) -> None:
        self._document_path = document_path
        self._vectorstore: FAISS | None = None
        self._initialization_lock = asyncio.Lock()

    async def initialize(self) -> None:
        if self._vectorstore is not None:
            return
        async with self._initialization_lock:
            if self._vectorstore is None:
                self._vectorstore = await asyncio.to_thread(self._build_index)

    def _build_index(self) -> FAISS:
        if not self._document_path.exists():
            raise FileNotFoundError(f"Legal document not found: {self._document_path}")
        pages = PyPDFLoader(str(self._document_path)).load()
        chunks = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200,
            length_function=len,
        ).split_documents(pages)
        return FAISS.from_documents(
            chunks,
            OpenAIEmbeddings(model="text-embedding-3-large"),
        )

    async def search(self, query: str, limit: int = 4) -> list[RetrievedPassage]:
        await self.initialize()
        assert self._vectorstore is not None
        documents = await asyncio.to_thread(
            self._vectorstore.similarity_search,
            query,
            limit,
        )
        return [self._to_passage(document) for document in documents]

    def _to_passage(self, document: Document) -> RetrievedPassage:
        raw_page = document.metadata.get("page")
        page = int(raw_page) + 1 if raw_page is not None else None
        source = Path(str(document.metadata.get("source", self._document_path.name))).name
        return RetrievedPassage(source=source, page=page, content=document.page_content)
