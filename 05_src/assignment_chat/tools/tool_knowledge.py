"""LangChain tool exposing semantic search over the knowledge base.
Adaptive: if local retrieval isn't strong enough, this falls back to PubMed,
filters for relevance, ingests what's relevant, and re-searches.
"""

from langchain.tools import tool

from assignment_chat.config import DEFAULT_PUBMED_RESULTS
from assignment_chat.services.ingestion_service import IngestionService
from assignment_chat.services.pubmed_service import PubMedService
from assignment_chat.services.retrieval_service import RetrievalService

_retrieval_service = RetrievalService()
_pubmed_service = PubMedService()
_ingestion_service = IngestionService()


def _scaled_pubmed_count(documents: list) -> int:
    if not documents:
        return DEFAULT_PUBMED_RESULTS
    return max(5, DEFAULT_PUBMED_RESULTS // 2)


@tool
def search_knowledge(query: str, requested_results: int | None = None) -> list[dict]:
    """Search OmiQC documentation and scientific literature for relevant information.
    Use this before answering questions about what OmiQC does, how it scores
    features and samples, or general quality-control concepts.
    """
    documents = _retrieval_service.search(query, requested_results=requested_results)

    if not _retrieval_service.has_sufficient_evidence(documents):
        pubmed_count = _scaled_pubmed_count(documents)
        articles = _pubmed_service.search(query, max_results=pubmed_count)

        candidate_documents = _ingestion_service.pubmed_articles_to_documents(articles)
        relevant_documents = _ingestion_service.filter_by_relevance(candidate_documents, query)
        _ingestion_service.ingest_documents(
            relevant_documents,
            query=query,
            candidates_found=len(candidate_documents),
            skipped_irrelevant_count=len(candidate_documents) - len(relevant_documents),
        )

        documents = _retrieval_service.search(query, requested_results=requested_results)

    return [
        {
            "text": doc.text,
            "source": doc.metadata.get("source_file") or doc.metadata.get("pmid"),
            "distance": doc.distance,
        }
        for doc in documents
    ]