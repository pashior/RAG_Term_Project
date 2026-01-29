# RAG v2 (Embedding Retrieval + Rerank + LLM Answer)

This repository implements a lean RAG pipeline aligned with:

1) **One-time ingestion** for a list of documents
2) Chunking (sliding window) + **LLM enrichment**: each chunk gets a **summary** and **keywords**
3) Persist an embedding index built over **(summary + keywords)**
4) At question time: **embedding retrieval** -> **rerank** -> send best chunk(s) to the LLM for answering

## Quickstart

### 1) Install

```bash
pip install -r requirements.txt
```

> Default provider is **Gemini** via `google-generativeai`.
> If you want to use Groq/OpenAI, install their SDKs and switch providers in `config.yaml`.

### 2) Configure

This repo ships with `config.yaml` (ready to run) and `config.sample.yaml` (template).

- Put your Gemini key in `params.geminiApiKey` inside `config.yaml`.
- If `params.geminiApiKey` is empty, the runtime falls back to `GEMINI_API_KEY`.

Security note: do **not** commit real API keys. Keep `config.yaml` in `.gitignore`.

### 3) One-time ingestion

```bash
python Rag.py --config config.yaml ingest
```

This writes:
- `artifacts/chunks.jsonl` (chunk_text + summary + keywords)
- `artifacts/vector_index.json` (embedding vectors for summary+keywords)

### 4) Ask a question

```bash
python Rag.py --config config.yaml ask --q "ya o gün yurt dışındaysam?"
```

## Design Notes

### Stored representation
Each chunk is stored in two forms:
- `text`: original chunk text (for grounding the final answer)
- `enrichedText`: `summary + Keywords: ...` (for semantic retrieval)

### Retrieval
- Query embedding is compared to each chunk embedding with cosine similarity.

### Rerank
Choose one of:
- `noop`: keep retrieval order
- `simple`: small lexical proximity bonus
- `llm`: ask the LLM to reorder the top candidates

### Answering
`params.answerTopKContext` controls how many top chunks to pass to the LLM.
If you want **only the single best chunk** (your requirement), set it to `1`.
