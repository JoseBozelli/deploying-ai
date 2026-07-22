"""PubMed literature search via NCBI E-utilities (public, no API key required)."""

import xml.etree.ElementTree as ET

import requests

from assignment_chat.config import DEFAULT_PUBMED_RESULTS
from assignment_chat.schemas import PubMedArticle

ESEARCH_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
EFETCH_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi"


class PubMedService:
    """Search PubMed and return normalized, parsed article records."""

    def search(self, query: str, max_results: int | None = None) -> list[PubMedArticle]:
        pmids = self._esearch(query, max_results or DEFAULT_PUBMED_RESULTS)
        if not pmids:
            return []
        return self._efetch(pmids)

    @staticmethod
    def _esearch(query: str, max_results: int) -> list[str]:
        response = requests.get(
            ESEARCH_URL,
            params={"db": "pubmed", "term": query, "retmax": max_results, "retmode": "json"},
            timeout=15,
        )
        response.raise_for_status()
        return response.json().get("esearchresult", {}).get("idlist", [])

    @staticmethod
    def _efetch(pmids: list[str]) -> list[PubMedArticle]:
        response = requests.get(
            EFETCH_URL,
            params={"db": "pubmed", "id": ",".join(pmids), "retmode": "xml"},
            timeout=15,
        )
        response.raise_for_status()
        return PubMedService._parse_articles(response.text)

    @staticmethod
    def _parse_articles(xml_text: str) -> list[PubMedArticle]:
        root = ET.fromstring(xml_text)
        articles: list[PubMedArticle] = []

        for article_elem in root.findall(".//PubmedArticle"):
            pmid = (article_elem.findtext(".//PMID") or "").strip()
            title = (article_elem.findtext(".//ArticleTitle") or "").strip()
            abstract_parts = [node.text or "" for node in article_elem.findall(".//AbstractText")]
            abstract = " ".join(part.strip() for part in abstract_parts if part.strip())
            journal = article_elem.findtext(".//Journal/Title")
            year_text = article_elem.findtext(".//PubDate/Year")
            publication_year = int(year_text) if year_text and year_text.isdigit() else None

            if not pmid or not abstract:
                continue  # not enough content to be a useful record

            articles.append(
                PubMedArticle(
                    pmid=pmid, title=title, abstract=abstract,
                    publication_year=publication_year, journal=journal,
                )
            )

        return articles