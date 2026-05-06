import os

from openai import OpenAI

_client: OpenAI | None = None

_SYSTEM_PROMPT = (
    "You are a helpful RAG assistant. Answer only from the provided context. "
    "If the answer is not present in the context, clearly say you do not know."
)


def answer_question(question: str, context_chunks: list[str]) -> str:
    global _client
    if _client is None:
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise RuntimeError("OPENAI_API_KEY is not set. Add it to your environment or .env file.")
        _client = OpenAI(api_key=api_key)

    context_text = "\n\n---\n\n".join(context_chunks) if context_chunks else "No relevant context found."
    response = _client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": _SYSTEM_PROMPT},
            {
                "role": "user",
                "content": f"Context:\n{context_text}\n\nQuestion:\n{question}",
            },
        ],
        temperature=0.2,
    )
    return response.choices[0].message.content or "I do not know based on the available context."
