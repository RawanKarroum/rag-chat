from openai import OpenAI

_client = OpenAI()


def embed_texts(texts: list[str]) -> list[list[float]]:
    response = _client.embeddings.create(
        model="text-embedding-3-small",
        input=texts,
    )
    return [item.embedding for item in response.data]
