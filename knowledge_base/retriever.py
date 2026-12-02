from pathlib import Path

import chromadb
from chromadb.utils.embedding_functions import DefaultEmbeddingFunction
import re

# Find project root
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Initialize ChromaDB
chroma_client = chromadb.PersistentClient(
    path=str(PROJECT_ROOT / ".chromadb")
)

# Use the same embedding model used during ingestion
embedding_function = DefaultEmbeddingFunction()

# Load the existing collection
collection = chroma_client.get_or_create_collection(
    name="failure_knowledge_base",
    embedding_function=embedding_function
)


def retrieve_knowledge(query: str, top_k: int = 3) -> list[dict]:
    """Search the knowledge base and return the most relevant documents."""

    total_documents = collection.count()

    if total_documents == 0:
        return []

    # Search ChromaDB using the meaning of the query
    results = collection.query(
        query_texts=[query],
        n_results=min(top_k, total_documents)
    )

    retrieved_documents = []

    documents = results["documents"][0]
    metadatas = results["metadatas"][0]
    distances = results["distances"][0]

    query_terms = {
        term
        for term in re.findall(r"[a-z0-9]+", query.lower())
        if len(term) >= 4
    }
    stop_terms = {
        "about", "after", "before", "cannot", "check", "failure",
        "failing", "issue", "problem", "requests", "service",
        "system", "timeout", "unknown",
    }
    query_terms -= stop_terms

    for document, metadata, distance in zip(
        documents, metadatas, distances
    ):
        if query_terms:
            searchable = (
                str(document).lower()
                + " "
                + str(metadata.get("source", "")).lower()
            )
            if not any(term in searchable for term in query_terms):
                continue

        retrieved_documents.append({
            "document": document,
            "source": metadata["source"],
            "distance": distance
        })

    return retrieved_documents


if __name__ == "__main__":

    test_queries = [
        "PaymentService database connection pool timeout with HTTP 503 errors",
        "The API is unavailable and returning 503 Service Unavailable",
        "Notification messages are stuck and consumers stopped processing the queue"
    ]

    for query in test_queries:

        print("\n" + "=" * 60)
        print(f"QUERY: {query}")
        print("=" * 60)

        results = retrieve_knowledge(query, top_k=3)

        for index, result in enumerate(results, start=1):
            print(f"\nResult {index}")
            print(f"Source: {result['source']}")
            print(f"Distance: {result['distance']:.4f}")