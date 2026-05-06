import chromadb

_client = chromadb.PersistentClient(path="./chroma_data")
_collection = _client.get_or_create_collection(
    name="rag_documents",
    metadata={"hnsw:space": "cosine"},
)


def add_document_chunks(
    doc_id: str,
    filename: str,
    chunks: list[str],
    embeddings: list[list[float]],
) -> None:
    ids = [f"{doc_id}:{index}" for index in range(len(chunks))]
    metadatas = [
        {"doc_id": doc_id, "filename": filename, "chunk_index": index}
        for index in range(len(chunks))
    ]

    _collection.add(
        ids=ids,
        documents=chunks,
        embeddings=embeddings,
        metadatas=metadatas,
    )


def search_relevant_chunks(question_embedding: list[float], top_k: int = 4) -> dict:
    return _collection.query(
        query_embeddings=[question_embedding],
        n_results=max(top_k, 1),
    )
