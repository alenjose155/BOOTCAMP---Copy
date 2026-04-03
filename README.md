# Local RAG Q&A (LangChain + Ollama)

A local RAG system that uploads text files, chunks + embeds them with a free Hugging Face model, stores vectors in Chroma, and answers questions with citations.

## Requirements

- Python 3.10+
- Ollama installed and running
- Ollama model pulled: `ollama pull qwen2.5:1.5b`

## Setup

1. Create and activate a virtual environment.
2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Run the Streamlit UI:

```bash
streamlit run streamlit_app.py
```

4. Open the UI in your browser:

```
http://127.0.0.1:8501
```

## One-Command Quickstart

Windows (PowerShell):

```powershell
./run.ps1
```

If scripts are blocked, run:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

macOS/Linux:

```bash
./run.sh
```

## Configuration

Environment variables (optional):

- `OLLAMA_MODEL` (default: `qwen2.5:1.5b`)
- `EMBEDDING_MODEL` (default: `sentence-transformers/all-MiniLM-L6-v2`)
- `CHUNK_SIZE` (default: `800`)
- `CHUNK_OVERLAP` (default: `60`)
- `TOP_K` (default: `4`)

## Notes

- `.txt` and `.pdf` files are supported.
- Chroma persists vectors in `data/chroma`.
- Uploaded files are stored in `data/uploads`.
- Each upload replaces the previous index; sources list only filenames.

## Chunking Strategy

Paragraphs are detected using blank lines, then each paragraph is chunked using a Recursive Character Text Splitter with configurable size and overlap.
