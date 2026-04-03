from __future__ import annotations

from typing import Dict, List, Tuple

from langchain_community.chat_models import ChatOllama
from langchain_core.documents import Document
from langchain_core.messages import AIMessage
from langchain_core.prompts import ChatPromptTemplate

from .config import OLLAMA_MODEL


def generate_answer(question: str, docs: List[Document]) -> Tuple[str, List[str], Dict[str, str]]:
    system_instruction = "You are a helpful assistant."
    task_instruction = (
        "Answer using only the retrieved chunks. "
        "If the answer is not in the context, say you do not know. "
        "Include citations in the format [filename]."
    )

    if not docs:
        prompt_zones = {
            "system": system_instruction,
            "retrieved": "",
            "task": task_instruction,
            "user": question,
        }
        return "No relevant content found.", [], prompt_zones

    sources = sorted({doc.metadata.get("source", "unknown") for doc in docs})
    retrieved_chunks = []
    for doc in docs:
        source = doc.metadata.get("source", "unknown")
        snippet = doc.page_content
        retrieved_chunks.append(f"Source: {source}\n{snippet}")

    retrieved_text = "\n\n".join(retrieved_chunks)
    prompt_zones = {
        "system": system_instruction,
        "retrieved": retrieved_text,
        "task": task_instruction,
        "user": question,
    }

    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", system_instruction),
            (
                "human",
                "Task Instruction:\n{task}\n\nRetrieved Chunks:\n{context}\n\nUser Query:\n{question}",
            ),
        ]
    )

    llm = ChatOllama(model=OLLAMA_MODEL, temperature=0)
    chain = prompt | llm
    response = chain.invoke({"context": retrieved_text, "question": question, "task": task_instruction})
    answer = response.content if isinstance(response, AIMessage) else str(response)

    return answer, sources, prompt_zones
