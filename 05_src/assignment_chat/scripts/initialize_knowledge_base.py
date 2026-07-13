"""Script to seed the persistent Chroma knowledge base.
Already run manually to initialize Chromadb.
"""

import hashlib
from pathlib import Path

from assignment_chat.services.chroma_service import get_knowledge_collection, embed_texts

SEED_DIR = Path(__file__).resolve().parents[1] / "knowledge" / "seed_documents"
SUPPORTED_EXTENSIONS = {".md", ".yaml", ".yml"}


def discover_seed_files() -> dict[str, str]:
    """Auto-discover seed docs instead of hardcoding filenames."""
    seed_files = {}
    for file_path in sorted(SEED_DIR.iterdir()):
        if file_path.suffix.lower() in SUPPORTED_EXTENSIONS:
            source_prefix = file_path.stem.lower().replace("_", "-")
            seed_files[file_path.name] = source_prefix
    return seed_files


def chunk_markdown(text: str, min_chunk_chars: int = 200) -> list[str]:
    paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
    chunks, buffer = [], ""
    for paragraph in paragraphs:
        buffer = f"{buffer}\n\n{paragraph}".strip() if buffer else paragraph
        if len(buffer) >= min_chunk_chars:
            chunks.append(buffer)
            buffer = ""
    if buffer:
        chunks.append(buffer)
    return chunks


def build_chunk_id(source_prefix: str, chunk_text: str) -> str:
    chunk_hash = hashlib.sha256(chunk_text.encode("utf-8")).hexdigest()[:12]
    return f"{source_prefix}:{chunk_hash}"


def main() -> None:
    collection = get_knowledge_collection()
    existing_ids = set(collection.get()["ids"])

    ids, documents, metadatas = [], [], []
    for filename, source_prefix in discover_seed_files().items():
        text = (SEED_DIR / filename).read_text(encoding="utf-8")
        for chunk in chunk_markdown(text):
            chunk_id = build_chunk_id(source_prefix, chunk)
            if chunk_id in existing_ids:
                continue
            ids.append(chunk_id)
            documents.append(chunk)
            metadatas.append({"source_type": "documentation", "source_file": filename, "doc_type": source_prefix})

    if not ids:
        print("Nothing new to ingest — knowledge base already up to date.")
        return

    embeddings = embed_texts(documents)
    collection.add(ids=ids, documents=documents, metadatas=metadatas, embeddings=embeddings)
    print(f"Ingested {len(ids)} new chunk(s) into '{collection.name}'.")


if __name__ == "__main__":
    main()