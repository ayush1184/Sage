"""
Usage:
    uv run python scripts/ingest.py

Reads every .txt and .md file under data/corpus/, assigns each file an ID
equal to its relative path, and upserts into ChromaDB.
"""
from pathlib import Path
from sage.retrieval.store import get_collection, ingest_documents
from sage.config import get_settings

CORPUS_DIR = Path(__file__).parent.parent / "data" / "corpus"


def main() -> None:
    settings = get_settings()
    collection = get_collection(settings)

    paths = sorted(CORPUS_DIR.rglob("*.txt")) + sorted(CORPUS_DIR.rglob("*.md"))
    documents, ids, metadatas = [], [], []
    for path in paths:
        text = path.read_text(encoding="utf-8").strip()
        if not text:
            continue
        doc_id = str(path.relative_to(CORPUS_DIR))
        documents.append(text)
        ids.append(doc_id)
        metadatas.append({"source": str(path)})

    ingest_documents(collection, documents, ids, metadatas)
    print(f"Ingested {len(documents)} documents into collection '{collection.name}'.")


if __name__ == "__main__":
    main()
