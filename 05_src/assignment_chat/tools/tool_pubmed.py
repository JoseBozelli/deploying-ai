"""LangChain tool exposing PubMed literature search."""

from langchain.tools import tool

from assignment_chat.services.ingestion_service import IngestionService
from assignment_chat.services.pubmed_service import PubMedService

_pubmed_service = PubMedService()
_ingestion_service = IngestionService()


@tool
def search_literature(query: str, max_results: int | None = None) -> list[dict]:
    """Search PubMed for scientific literature on a topic.
    Use this when the user explicitly asks for papers, studies, or recent
    literature, rather than questions about OmiQC itself. Relevant results are
    also added to the knowledge base for future questions — the user still
    sees the full result set here regardless of what gets kept long-term.
    """
    articles = _pubmed_service.search(query, max_results=max_results)

    candidate_documents = _ingestion_service.pubmed_articles_to_documents(articles)
    relevant_documents = _ingestion_service.filter_by_relevance(candidate_documents, query)
    _ingestion_service.ingest_documents(
        relevant_documents,
        query=query,
        candidates_found=len(candidate_documents),
        skipped_irrelevant_count=len(candidate_documents) - len(relevant_documents),
    )

    return [
        {"pmid": a.pmid, "title": a.title, "abstract": a.abstract, "year": a.publication_year}
        for a in articles
    ]