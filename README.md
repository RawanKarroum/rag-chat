# RAG Chat (FastAPI + ChromaDB + Vue)

This project provides:
- `POST /upload` to upload and index a document into ChromaDB.
- `POST /chat` to ask questions with retrieval-augmented generation (RAG).
- A simple Vue frontend with one button for upload and one button for chat.

## 1) Setup backend

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Create `.env` from `.env.example` and set your key:

```bash
OPENAI_API_KEY=your_openai_api_key_here
```

Run the API:

```bash
uvicorn main:app --reload
```

API will be on `http://127.0.0.1:8000`.

## 2) Run frontend

From the project root, serve the `frontend` folder:

```bash
python -m http.server 5173 --directory frontend
```

Then open `http://127.0.0.1:5173`.

## Notes

- Chroma data persists in `./chroma_data`.
- Supported file types right now: `.pdf`, `.txt`, `.md`, `.csv`, `.json`.
