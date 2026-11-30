from pathlib import Path

import chromadb
from chromadb.utils.embedding_functions import DefaultEmbeddingFunction

# Find project root
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Initialize ChromaDB
chroma_client = chromadb.PersistentClient(
    path=str(PROJECT_ROOT / ".chromadb")
)

# Use a local embedding model instead of OpenAI
embedding_function = DefaultEmbeddingFunction()

# Create or load collection
collection = chroma_client.get_or_create_collection(
    name="failure_knowledge_base",
    embedding_function=embedding_function
)

# Knowledge document directory
DOCUMENTS_PATH = PROJECT_ROOT / "knowledge_base" / "documents"


def ingest_documents():
    """Read SOP documents and store them in ChromaDB."""

    documents = list(DOCUMENTS_PATH.glob("*.md"))

    if not documents:
        print("No knowledge documents found.")
        return

    print(f"Found {len(documents)} documents.")

    for document_path in documents:

        document_text = document_path.read_text(encoding="utf-8")
        document_id = document_path.stem

        print(f"\nProcessing: {document_path.name}")

        # Chroma generates embeddings locally for these documents
        collection.upsert(
            ids=[document_id],
            documents=[document_text],
            metadatas=[
                {
                    "source": document_path.name,
                    "type": "sop"
                }
            ]
        )

        print(f"Indexed successfully: {document_id}")

    print("\nKnowledge ingestion completed!")
    print(f"Total documents in collection: {collection.count()}")


if __name__ == "__main__":
    ingest_documents()