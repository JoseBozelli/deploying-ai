"""Filter, deduplicate, and write new knowledge documents into Chroma."""

from assignment_chat.config import MAX_NEW_DOCUMENTS, EVIDENCE_MAX_DISTANCE
from assignment_chat.schemas import IngestionSummary, KnowledgeDocument, PubMedArticle
from assignment_chat.services.chroma_service import get_knowledge_collection, embed_texts

MIN_ABSTRACT_LENGTH = 200  # characters — filters out stub/near-empty abstracts


def _squared_l2_distance(vector_a: list[float], vector_b: list[float]) -> float:
    """Squared L2 distance — matches ChromaDB's default 'l2' space convention,
    so this lines up with the distances RetrievalService sees from Chroma itself."""
    return sum((a - b) ** 2 for a, b in zip(vector_a, vector_b))


class IngestionService:
    """Turn PubMed articles into knowledge documents and ingest them safely."""

    def __init__(self, collection=None):
        self._collection = collection or get_knowledge_collection()

    def pubmed_articles_to_documents(self, articles: list[PubMedArticle]) -> list[KnowledgeDocument]:
        """Normalize PubMed articles into the generic KnowledgeDocument shape."""
        documents = []
        for article in articles:
            if len(article.abstract) < MIN_ABSTRACT_LENGTH:
                continue
            documents.append(
                KnowledgeDocument(
                    id=f"pubmed:{article.pmid}",
                    text=f"{article.title}\n\n{article.abstract}",
                    metadata={
                        "source_type": "pubmed",
                        "pmid": article.pmid,
                        "title": article.title,
                        "journal": article.journal,
                        "publication_year": article.publication_year,
                    },
                )
            )
        return documents

    def filter_by_relevance(
        self,
        documents: list[KnowledgeDocument],
        query: str,
        max_distance: float = EVIDENCE_MAX_DISTANCE,
    ) -> list[KnowledgeDocument]:
        """Keep only documents whose embedding is close enough to the query to be
        worth permanently storing. Governs what gets ingested, not what's shown
        to the user in an immediate search response.
        """
        if not documents:
            return []

        query_embedding = embed_texts([query])[0]
        document_embeddings = embed_texts([doc.text for doc in documents])

        return [
            doc
            for doc, doc_embedding in zip(documents, document_embeddings)
            if _squared_l2_distance(query_embedding, doc_embedding) <= max_distance
        ]

    def ingest_documents(
        self,
        documents: list[KnowledgeDocument],
        query: str = "",
        candidates_found: int | None = None,
        skipped_irrelevant_count: int = 0,
    ) -> IngestionSummary:
        """Deduplicate against what's already stored, cap at MAX_NEW_DOCUMENTS, write to Chroma."""
        existing_ids = set(self._collection.get()["ids"])

        new_documents = [doc for doc in documents if doc.id not in existing_ids]
        skipped_duplicate_count = len(documents) - len(new_documents)
        capped_documents = new_documents[:MAX_NEW_DOCUMENTS]

        if capped_documents:
            embeddings = embed_texts([doc.text for doc in capped_documents])
            self._collection.add(
                ids=[doc.id for doc in capped_documents],
                documents=[doc.text for doc in capped_documents],
                metadatas=[doc.metadata for doc in capped_documents],
                embeddings=embeddings,
            )

        return IngestionSummary(
            query=query,
            candidates_found=candidates_found if candidates_found is not None else len(documents),
            ingested_count=len(capped_documents),
            skipped_duplicate_count=skipped_duplicate_count,
            skipped_low_quality_count=0,
            skipped_irrelevant_count=skipped_irrelevant_count,
            ingested_pmids=[doc.metadata.get("pmid") for doc in capped_documents if doc.metadata.get("pmid")],
        )