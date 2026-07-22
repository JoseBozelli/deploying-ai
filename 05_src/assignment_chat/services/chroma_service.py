"""
Persistent ChromaDB access for the knowledge base. 
Embeddings are computed via the OpenAI client and passed into Chroma directly.
"""

import os
import chromadb
from openai import OpenAI

from assignment_chat.config import CHROMA_PATH, CHROMA_COLLECTION, EMBEDDING_MODEL, OPENAI_GATEWAY_BASE_URL


def get_openai_client() -> OpenAI:
    """Return an OpenAI client routed through the API gateway."""
    api_gateway_key = os.getenv("API_GATEWAY_KEY")
    if not api_gateway_key:
        raise RuntimeError(
            "API_GATEWAY_KEY is not set. Add it to 05_src/.secrets, and run commands from 05_src/."
        )
    return OpenAI(
        base_url=OPENAI_GATEWAY_BASE_URL,
        api_key="any value",  # placeholder — real auth is the x-api-key header below
        default_headers={"x-api-key": api_gateway_key},
    )


def embed_texts(texts: list[str]) -> list[list[float]]:
    """Embed a batch of texts via the gateway-routed OpenAI client."""
    response = get_openai_client().embeddings.create(input=texts, model=EMBEDDING_MODEL)
    return [item.embedding for item in response.data]


def get_knowledge_collection():
    """Return the persistent Chroma collection used for semantic retrieval.
    No embedding_function attached — embeddings are always computed
    explicitly via embed_texts(), both on add() and on query().
    """
    client = chromadb.PersistentClient(path=CHROMA_PATH)
    return client.get_or_create_collection(name=CHROMA_COLLECTION)