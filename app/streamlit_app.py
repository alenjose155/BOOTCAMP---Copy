from __future__ import annotations

import shutil
from pathlib import Path

import streamlit as st

from app.config import UPLOAD_DIR
from app.generation import generate_answer
from app.loaders import load_documents_from_file
from app.retrieval import add_documents, clear_vectorstore, retrieve_documents

st.set_page_config(
    page_title="RAG Studio",
    page_icon="R",
    layout="wide",
    initial_sidebar_state="expanded",
)

STYLE = """
<style>
:root {
  --panel: rgba(255, 255, 255, 0.08);
  --accent: #7c3aed;
  --text: #edf2ff;
  --muted: #c6d1ea;
  --border: rgba(255, 255, 255, 0.16);
  --shadow: 0 18px 45px rgba(33, 47, 89, 0.28);
}

body {
  color: var(--text);
  font-size: 16px;
}

html, body, .stApp, [data-testid="stAppViewContainer"] {
  background:
    radial-gradient(circle at 20% 0%, rgba(124, 58, 237, 0.18), transparent 48%),
    radial-gradient(circle at 85% 10%, rgba(56, 189, 248, 0.16), transparent 45%),
    linear-gradient(180deg, #1a2540 0%, #202f52 100%) !important;
}

header, footer, [data-testid="stHeader"], [data-testid="stToolbar"], [data-testid="stFooter"], [data-testid="stBottom"] {
  background: transparent !important;
  height: 0 !important;
  border: 0 !important;
}

[data-testid="stBottom"] {
  padding: 0 !important;
  margin: 0 !important;
}

/* ---- Bottom chat input bar background ---- */
[data-testid="stBottom"],
[data-testid="stBottom"] > div,
[data-testid="stBottom"] * {
  background: transparent !important;
  background-color: transparent !important;
}

.block-container {
  max-width: 1250px;
  padding-top: 1.5rem;
  padding-left: 2rem;
  padding-right: 2rem;
}

.main {
  min-height: 92vh;
  background:
    radial-gradient(circle at 20% 0%, rgba(124, 58, 237, 0.18), transparent 48%),
    radial-gradient(circle at 85% 10%, rgba(56, 189, 248, 0.16), transparent 45%),
    linear-gradient(180deg, #1a2540 0%, #202f52 100%);
}

h1, h2, h3 {
  font-family: "Playfair Display", "Georgia", serif;
}

h1 { font-size: 2.1rem !important; }
h2 { font-size: 1.8rem !important; }
h3 { font-size: 1.55rem !important; }

p, li, label, .stMarkdown, span, div {
  font-size: 0.98rem !important;
  line-height: 1.55 !important;
}

.user-bubble {
  background: linear-gradient(135deg, #7c3aed, #4f46e5);
  padding: 18px 22px;
  border-radius: 14px;
  color: #ffffff;
  margin-bottom: 18px;
  max-width: 80%;
  margin-left: auto;
  font-size: 0.98rem !important;
  line-height: 1.55;
}

.bot-bubble {
  background: var(--panel);
  border: 1px solid var(--border);
  border-left: 4px solid #7c3aed;
  box-shadow: var(--shadow);
  padding: 22px 24px;
  border-radius: 14px;
  max-width: 86%;
  margin-bottom: 20px;
  font-size: 0.98rem !important;
  line-height: 1.55;
}

.bot-bubble p, .bot-bubble li, .bot-bubble span, .bot-bubble div {
  font-size: 0.98rem !important;
  line-height: 1.55 !important;
}

.assistant-heading {
  font-weight: 700;
  color: var(--text);
  margin-bottom: 12px;
  font-size: 1.05rem !important;
}

.assistant-sources {
  margin-top: 14px;
  color: var(--muted);
  font-size: 0.92rem !important;
}

.source-pill {
  display: inline-block;
  padding: 10px 16px;
  border-radius: 999px;
  border: 1px solid var(--border);
  background: rgba(255, 255, 255, 0.12);
  margin-right: 8px;
  margin-bottom: 8px;
  font-size: 0.98rem !important;
  color: var(--text);
}

.empty-state {
  text-align: center;
  margin-top: 4vh;
  margin-bottom: 1rem;
}

.empty-state h1 {
  font-size: 2.1rem !important;
  margin-bottom: 0.5rem;
}

.empty-state p {
  color: var(--muted);
  font-size: 1.0rem !important;
}

/* ---- Chat input bar ---- */
.stChatInput textarea {
  border-radius: 999px !important;
  border: 1px solid var(--border) !important;
  background: rgba(255, 255, 255, 0.04) !important;
  font-size: 0.98rem !important;
  line-height: 1.45 !important;
  padding: 14px 20px !important;
}

.stChatInput {
  font-size: 0.98rem !important;
}

/* ---- All form controls ---- */
.stTextArea textarea,
.stTextInput input,
.stFileUploader label,
.stButton button,
.stSelectbox label,
.stMultiselect label {
  font-size: 0.96rem !important;
}

.stButton button {
  font-size: 0.96rem !important;
  padding: 0.6rem 1.1rem !important;
}

/* ---- Sidebar ---- */
section[data-testid="stSidebar"] {
  background: rgba(255, 255, 255, 0.08) !important;
  border-right: 1px solid rgba(255, 255, 255, 0.16);
}

/* ---- File uploader: kill ALL black backgrounds ---- */
section[data-testid="stSidebar"] [data-testid="stFileUploader"],
section[data-testid="stSidebar"] [data-testid="stFileUploader"] *,
section[data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"],
section[data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"] * {
  background: transparent !important;
  background-color: transparent !important;
}

section[data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"] {
  border: 1px dashed rgba(255, 255, 255, 0.22) !important;
  border-radius: 12px !important;
  padding: 1rem !important;
}

section[data-testid="stSidebar"] h1,
section[data-testid="stSidebar"] h2,
section[data-testid="stSidebar"] h3 {
  font-size: 1.1rem !important;
}

section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] label,
section[data-testid="stSidebar"] li,
section[data-testid="stSidebar"] span,
section[data-testid="stSidebar"] .stMarkdown {
  font-size: 0.98rem !important;
}

section[data-testid="stSidebar"] .stButton > button,
section[data-testid="stSidebar"] button[kind="primary"] {
  background: rgba(255, 255, 255, 0.14) !important;
  border: 1px solid rgba(255, 255, 255, 0.22) !important;
  color: var(--text) !important;
  border-radius: 12px !important;
  padding: 0.6rem 1rem !important;
  box-shadow: none !important;
  font-size: 0.96rem !important;
}

section[data-testid="stSidebar"] .stFileUploader label {
  font-size: 0.96rem !important;
}

section[data-testid="stSidebar"] .stFileUploader div {
  font-size: 0.9rem !important;
}

/* ---- Advanced / Expander ---- */
.streamlit-expanderHeader {
  font-size: 0.98rem !important;
}

.zone {
  border-radius: 14px;
  padding: 14px 16px;
  border: 1px solid var(--border);
  margin-bottom: 10px;
}

.zone-title {
  font-weight: 700;
  margin-bottom: 6px;
  font-size: 0.98rem !important;
}

.zone pre {
  font-size: 0.9rem !important;
  line-height: 1.45 !important;
}

.zone-system { border-color: #38bdf8; background: rgba(56, 189, 248, 0.1); }
.zone-retrieved { border-color: #7c3aed; background: rgba(124, 58, 237, 0.1); }
.zone-task { border-color: #22c55e; background: rgba(34, 197, 94, 0.1); }
.zone-user { border-color: #facc15; background: rgba(250, 204, 21, 0.1); }

/* ---- Chat message role name ---- */
.stChatMessage p {
  font-size: 0.98rem !important;
}

/* ---- Spinner / toast ---- */
.stSpinner, .stAlert p {
  font-size: 0.96rem !important;
}
</style>
"""

st.markdown(STYLE, unsafe_allow_html=True)

DEFAULT_ASSISTANT = {
    "role": "assistant",
    "content": "Ask anything about your uploaded files.",
    "sources": [],
}

if "initialized" not in st.session_state:
    clear_vectorstore(reset_disk=True)
    if UPLOAD_DIR.exists():
        shutil.rmtree(UPLOAD_DIR, ignore_errors=True)
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    st.session_state.initialized = True
    st.session_state.messages = [DEFAULT_ASSISTANT.copy()]
    st.session_state.last_indexed = []
    st.session_state.last_prompt = {}

if "messages" not in st.session_state:
    st.session_state.messages = [DEFAULT_ASSISTANT.copy()]


def handle_index(files) -> None:
    if not files:
        st.sidebar.warning("Select one or more .txt or .pdf files.")
        return

    clear_vectorstore(reset_disk=True)
    if UPLOAD_DIR.exists():
        shutil.rmtree(UPLOAD_DIR, ignore_errors=True)
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

    with st.spinner("Indexing files..."):
        documents = []
        stored_files = []
        for file in files:
            destination = UPLOAD_DIR / file.name
            destination.write_bytes(file.getbuffer())
            stored_files.append(file.name)
            documents.extend(load_documents_from_file(destination))

        chunks = add_documents(documents)
        st.session_state.last_indexed = stored_files
    st.toast(f"Indexed {len(stored_files)} file(s), {chunks} chunks.")
    st.rerun()


def run_query(query: str) -> None:
    st.session_state.messages.append({"role": "user", "content": query})

    with st.spinner("Thinking..."):
        docs = retrieve_documents(query)
        answer, sources, prompt_zones = generate_answer(query, docs)

    st.session_state.messages.append(
        {"role": "assistant", "content": answer, "sources": sources}
    )
    st.session_state.last_prompt = prompt_zones
    st.rerun()


st.sidebar.markdown("## Workspace")
st.sidebar.write("Upload files and control the session from here.")
sidebar_files = st.sidebar.file_uploader(
    "Upload .txt or .pdf files",
    type=["txt", "pdf"],
    accept_multiple_files=True,
)
index_sidebar = st.sidebar.button("Index files", use_container_width=True)
clear_session = st.sidebar.button("Clear session", use_container_width=True)
st.sidebar.markdown("---")

if st.session_state.last_indexed:
    st.sidebar.markdown("**Indexed files:**")
    for name in st.session_state.last_indexed:
        st.sidebar.markdown(f"- {name}")
else:
    st.sidebar.markdown("No files indexed yet.")

if index_sidebar:
    handle_index(sidebar_files)

if clear_session:
    clear_vectorstore(reset_disk=True)
    if UPLOAD_DIR.exists():
        shutil.rmtree(UPLOAD_DIR, ignore_errors=True)
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    st.session_state.messages = [DEFAULT_ASSISTANT.copy()]
    st.session_state.last_indexed = []
    st.session_state.last_prompt = {}
    st.success("Session cleared.")

st.markdown("### RAG Assistant")

is_empty_state = len(st.session_state.messages) <= 1
if is_empty_state:
    question = st.chat_input("Ask your documents...")
    if question:
        run_query(question)
    else:
        st.markdown(
            "<div class='empty-state'><h1>Hi, how can I help you?</h1>"
            "<p>Ask anything about your uploaded documents</p></div>",
            unsafe_allow_html=True,
        )
else:
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            if message["role"] == "user":
                st.markdown(
                    f"<div class='user-bubble'>{message['content']}</div>",
                    unsafe_allow_html=True,
                )
            else:
                sources = message.get("sources", [])
                sources_html = ""
                if sources:
                    pills = "".join([f"<span class='source-pill'>{name}</span>" for name in sources])
                    sources_html = (
                        "<div class='assistant-sources'><strong>Sources</strong><br>"
                        f"{pills}</div>"
                    )
                st.markdown(
                    "<div class='bot-bubble'>"
                    "<div class='assistant-heading'>Insight Answer</div>"
                    f"{message['content']}"
                    f"{sources_html}"
                    "</div>",
                    unsafe_allow_html=True,
                )

    question = st.chat_input("Ask your documents...")
    if question:
        run_query(question)

with st.expander("Prompt- Zones", expanded=False):
    prompt_zones = st.session_state.last_prompt or {}
    zones = [
        ("Zone 1 System Instruction", "zone zone-system", prompt_zones.get("system", "")),
        ("Zone 2 Retrieved Chunks", "zone zone-retrieved", prompt_zones.get("retrieved", "")),
        ("Zone 3 Task Instruction", "zone zone-task", prompt_zones.get("task", "")),
        ("Zone 4 User Query", "zone zone-user", prompt_zones.get("user", "")),
    ]
    for title, class_name, content in zones:
        st.markdown(
            f"<div class='{class_name}'>"
            f"<div class='zone-title'>{title}</div>"
            f"<pre>{content}</pre>"
            "</div>",
            unsafe_allow_html=True,
        )