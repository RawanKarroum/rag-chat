import os
import uuid

from dotenv import load_dotenv
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

load_dotenv()

from app.services.chat import answer_question
from app.services.chunking import chunk_text, extract_text_from_upload
from app.services.embeddings import embed_texts
from app.services.vectorstore import add_document_chunks, search_relevant_chunks

if not os.getenv("OPENAI_API_KEY"):
    raise RuntimeError("OPENAI_API_KEY is not set. Add it to your environment or .env file.")

app = FastAPI(title="RAG Chat API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatRequest(BaseModel):
    message: str
    top_k: int = 4


@app.get("/")
def health() -> dict:
    return {"status": "ok", "service": "rag-chat"}


@app.post("/upload")
async def upload_document(file: UploadFile = File(...)) -> dict:
    raw_content = await file.read()
    text = extract_text_from_upload(file.filename or "", raw_content)

    if not text.strip():
        raise HTTPException(status_code=400, detail="Could not extract readable text from this file.")

    chunks = chunk_text(text, chunk_size=900, chunk_overlap=150)
    if not chunks:
        raise HTTPException(status_code=400, detail="No chunks were created from the uploaded document.")

    embeddings = embed_texts(chunks)
    doc_id = str(uuid.uuid4())
    add_document_chunks(
        doc_id=doc_id,
        filename=file.filename or "unknown",
        chunks=chunks,
        embeddings=embeddings,
    )

    return {"message": "Document indexed successfully.", "doc_id": doc_id, "chunks_indexed": len(chunks)}


@app.post("/chat")
async def chat_with_rag(payload: ChatRequest) -> dict:
    question = payload.message.strip()
    if not question:
        raise HTTPException(status_code=400, detail="Message cannot be empty.")

    question_embedding = embed_texts([question])[0]
    matches = search_relevant_chunks(question_embedding=question_embedding, top_k=payload.top_k)

    context_chunks = matches.get("documents", [[]])[0] if matches else []
    context_sources = matches.get("metadatas", [[]])[0] if matches else []

    answer = answer_question(question=question, context_chunks=context_chunks)

    return {
        "answer": answer,
        "sources": context_sources,
    }