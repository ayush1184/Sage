import chromadb
from chromadb.utils.embedding_functions import SentenceTransformerEmbeddingFunction
from sage.config import Settings

COLLECTION_NAME = "sage_corpus"


def get_collection(settings: Settings) -> chromadb.Collection:
    client = chromadb.PersistentClient(path=settings.chroma_db_path)
    ef = SentenceTransformerEmbeddingFunction(model_name="all-MiniLM-L6-v2")
    return client.get_or_create_collection(
        name=COLLECTION_NAME,
        embedding_function=ef,
    )


def ingest_documents(
    collection: chromadb.Collection,
    documents: list[str],
    ids: list[str],
    metadatas: list[dict] | None = None,
) -> None:
    collection.upsert(
        documents=documents,
        ids=ids,
        metadatas=metadatas or [{}] * len(ids),
    )


def query_collection(
    collection: chromadb.Collection,
    query_text: str,
    n_results: int = 5,
) -> list[dict]:
    results = collection.query(query_texts=[query_text], n_results=n_results)
    chunks = []
    for doc, doc_id, dist in zip(
        results["documents"][0],
        results["ids"][0],
        results["distances"][0],
    ):
        chunks.append({"id": doc_id, "document": doc, "distance": dist})
    return chunks
