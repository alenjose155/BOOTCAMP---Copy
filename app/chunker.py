from __future__ import annotations

import re
from typing import List

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

from .config import CHUNK_OVERLAP, CHUNK_SIZE


def build_documents_from_text(text: str, source_name: str) -> List[Document]:
    paragraphs = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]
    base_docs: List[Document] = []
    for index, paragraph in enumerate(paragraphs, start=1):
        base_docs.append(
            Document(
                page_content=paragraph,
                metadata={"source": source_name, "paragraph": index},
            )
        )

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
    )
    chunked_docs = splitter.split_documents(base_docs)
    for idx, doc in enumerate(chunked_docs, start=1):
        doc.metadata["chunk"] = idx
    return chunked_docs
