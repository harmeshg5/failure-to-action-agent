from knowledge_base import retriever


def test_retrieve_knowledge_returns_empty_when_collection_is_empty(monkeypatch):
    class EmptyCollection:
        def count(self):
            return 0

    monkeypatch.setattr(retriever, "collection", EmptyCollection())

    assert retriever.retrieve_knowledge("database timeout") == []


def test_retrieve_knowledge_maps_documents_metadata_and_distances(monkeypatch):
    class TestCollection:
        def count(self):
            return 1

        def query(self, query_texts, n_results):
            assert query_texts == ["payment database timeout"]
            assert n_results == 1
            return {
                "documents": [["Database timeout SOP"]],
                "metadatas": [[{"source": "payment_database_timeout.md"}]],
                "distances": [[0.12]],
            }

    monkeypatch.setattr(retriever, "collection", TestCollection())

    result = retriever.retrieve_knowledge("payment database timeout", top_k=1)

    assert result == [{
        "document": "Database timeout SOP",
        "source": "payment_database_timeout.md",
        "distance": 0.12,
    }]


def test_retrieve_knowledge_returns_no_result_for_unrelated_document(monkeypatch):
    class TestCollection:
        def count(self):
            return 1

        def query(self, query_texts, n_results):
            return {
                "documents": [["Payment database timeout recovery SOP"]],
                "metadatas": [[{"source": "payment_database_timeout.md"}]],
                "distances": [[0.12]],
            }

    monkeypatch.setattr(retriever, "collection", TestCollection())

    assert retriever.retrieve_knowledge(
        "Inventory service cannot connect",
        top_k=1,
    ) == []
