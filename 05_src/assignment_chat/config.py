"""Centralized configuration."""

import os
from pathlib import Path
from dotenv import load_dotenv

ROOT_DIR = Path(__file__).resolve().parents[1]  # 05_src/
load_dotenv(ROOT_DIR / ".env")
load_dotenv(ROOT_DIR / ".secrets", override=True)

MODEL = os.getenv("MODEL", "gpt-4o-mini")
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "text-embedding-3-small")

CHROMA_PATH = os.getenv("CHROMA_PATH", "assignment_chat/knowledge/chroma_db")
CHROMA_COLLECTION = os.getenv("CHROMA_COLLECTION", "omics_knowledge")

DEFAULT_PUBMED_RESULTS = int(os.getenv("DEFAULT_PUBMED_RESULTS", 20))
DEFAULT_CONTEXT_DOCUMENTS = int(os.getenv("DEFAULT_CONTEXT_DOCUMENTS", 5))
MAX_NEW_DOCUMENTS = int(os.getenv("MAX_NEW_DOCUMENTS", 10))
MAX_HISTORY_MESSAGES = int(os.getenv("MAX_HISTORY_MESSAGES", 20))

EVIDENCE_MIN_RESULTS = int(os.getenv("EVIDENCE_MIN_RESULTS", 2))
EVIDENCE_MAX_DISTANCE = float(os.getenv("EVIDENCE_MAX_DISTANCE", 0.75))

OPENAI_GATEWAY_BASE_URL = os.getenv(
    "OPENAI_GATEWAY_BASE_URL",
    "https://k7uffyg03f.execute-api.us-east-1.amazonaws.com/prod/openai/v1",
)