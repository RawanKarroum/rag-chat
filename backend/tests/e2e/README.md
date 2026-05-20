# RAG end-to-end test

Smoke test for the running API: uploads a controlled document, asks predefined questions, and prints a pass/fail report.

## Prerequisites

- Backend running with `OPENAI_API_KEY` set
- From `backend/`: `uvicorn app.main:app --reload`

## Run

```bash
cd backend
python tests/e2e/run.py
```

**Intermittent failures:** Each run uploads another copy into Chroma. After many runs, retrieval can return duplicate early chunks that lack financial figures, so the model answers "I do not know" and keyword checks fail. Clear stale data and restart the API:

```bash
rm -rf chroma_data
uvicorn app.main:app --reload
```

Exit code `0` if all cases pass, `1` otherwise.

## Files

| File | Purpose |
|------|---------|
| `test_document.txt` | Excerpt from uploaded document |
| `test_cases.json` | Questions and deterministic expectations |
| `run.py` | HTTP client and checker (stdlib only) |

## Extending

Edit `test_cases.json`:

- `expect_keywords` — each string must appear in `answer` (case-insensitive)
- `expect_sources` — `true` requires non-empty `sources`
- `expect_unanswerable` — answer must contain a known “don’t know” phrase
