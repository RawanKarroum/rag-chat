# RAG Chat (FastAPI + ChromaDB + Vue)

This project provides:
- `POST /upload` to upload and index a document into ChromaDB.
- `POST /chat` to ask questions with retrieval-augmented generation (RAG).
- A simple Vue frontend with one section for upload and one section for chat.

## Project layout

```
rag-chat/
├── README.md
├── backend/
│   ├── .env, .env.example
│   ├── requirements.txt
│   ├── chroma_data/
│   └── app/
│       ├── main.py
│       └── services/
│           ├── chat.py
│           ├── chunking.py
│           ├── embeddings.py
│           └── vectorstore.py
└── frontend/
    ├── index.html, package.json, vite.config.js
    └── src/
        ├── main.js
        ├── style.css
        ├── App.vue
        ├── api/client.js
        └── components/
            ├── DocumentUpload.vue
            └── ChatBox.vue
```

## 1) Setup backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Create `.env` from `.env.example` and set your key:

```bash
OPENAI_API_KEY=your_openai_api_key_here
```

Run the API from the `backend/` folder:

```bash
uvicorn app.main:app --reload
```

API will be on `http://127.0.0.1:8000`.

## 2) Run frontend

```bash
cd frontend
npm install
npm run dev
```

Then open `http://127.0.0.1:5173`. Vite proxies `/api/*` calls to the backend on port 8000.

## Notes

- Chroma data persists in `backend/chroma_data/`.
- Supported file types right now: `.pdf`, `.txt`, `.md`, `.csv`, `.json`.
