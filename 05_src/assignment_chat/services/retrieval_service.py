"""Semantic retrieval over the persistent knowledge base."""

from assignment_chat.config import DEFAULT_CONTEXT_DOCUMENTS, EVIDENCE_MIN_RESULTS, EVIDENCE_MAX_DISTANCE
from assignment_chat.schemas import RetrievedDocument
from assignment_chat.services.chroma_service import get_knowledge_collection, embed_texts


class RetrievalService:
    """Search the persistent knowledge base for relevant document chunks."""

    def __init__(self, collection=None):
        self._collection = collection or get_knowledge_collection()

    def search(self, query: str, requested_results: int | None = None) -> list[RetrievedDocument]:
        n_results = requested_results or DEFAULT_CONTEXT_DOCUMENTS
        query_embedding = embed_texts([query])[0]
        results = self._collection.query(query_embeddings=[query_embedding], n_results=n_results)

        ids = results.get("ids", [[]])[0]
        texts = results.get("documents", [[]])[0]
        metadatas = results.get("metadatas", [[]])[0]
        distances = results.get("distances", [[]])[0]

        return [
            RetrievedDocument(id=doc_id, text=text, metadata=metadata or {}, distance=distance)
            for doc_id, text, metadata, distance in zip(ids, texts, metadatas, distances)
        ]

    def has_sufficient_evidence(self, documents: list[RetrievedDocument],minimum_results: int = EVIDENCE_MIN_RESULTS,
        maximum_distance: float = EVIDENCE_MAX_DISTANCE,) -> bool:
        """False means PubMed should be tried before answering."""
        strong_matches = [doc for doc in documents if doc.distance <= maximum_distance]
        return len(strong_matches) >= minimum_results