from __future__ import annotations

import shutil
from typing import Iterable, List

from chromadb import PersistentClient
from chromadb.config import Settings
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma
from langchain_core.documents import Document

from .config import CHROMA_DIR, EMBEDDING_MODEL, TOP_K

_VECTORSTORE: Chroma | None = None


def _ensure_dirs() -> None:
    CHROMA_DIR.mkdir(parents=True, exist_ok=True)


def clear_vectorstore(reset_disk: bool = True) -> None:
    global _VECTORSTORE
    _VECTORSTORE = None
    if reset_disk and CHROMA_DIR.exists():
        shutil.rmtree(CHROMA_DIR, ignore_errors=True)


def get_vectorstore() -> Chroma:
    global _VECTORSTORE
    if _VECTORSTORE is None:
        _ensure_dirs()
        embeddings = HuggingFaceEmbeddings(
            model_name=EMBEDDING_MODEL,
            model_kwargs={
                "device": "cpu",
            },
        )
        client = PersistentClient(
            path=str(CHROMA_DIR),
            settings=Settings(
                anonymized_telemetry=False,
                allow_reset=True,
            ),
        )
        _VECTORSTORE = Chroma(
            collection_name="rag",
            embedding_function=embeddings,
            client=client,
        )
    return _VECTORSTORE


def add_documents(documents: Iterable[Document]) -> int:
    vectorstore = get_vectorstore()
    doc_list = list(documents)
    if not doc_list:
        return 0
    vectorstore.add_documents(doc_list)
    return len(doc_list)


def retrieve_documents(question: str) -> List[Document]:
    vectorstore = get_vectorstore()
    retriever = vectorstore.as_retriever(search_kwargs={"k": TOP_K})
    return retriever.invoke(question)
