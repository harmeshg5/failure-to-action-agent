from knowledge_base import ingest


def test_ingest_documents_upserts_markdown_and_reports_count(tmp_path, monkeypatch):
    documents = tmp_path / "documents"
    documents.mkdir()
    (documents / "service_503.md").write_text(
        "# SOP\nCheck service health.",
        encoding="utf-8",
    )

    class TestCollection:
        def __init__(self):
            self.upserted = None

        def upsert(self, ids, documents, metadatas):
            self.upserted = (ids, documents, metadatas)

        def count(self):
            return 1

    collection = TestCollection()
    monkeypatch.setattr(ingest, "DOCUMENTS_PATH", documents)
    monkeypatch.setattr(ingest, "collection", collection)

    ingest.ingest_documents()

    ids, documents_text, metadata = collection.upserted
    assert ids == ["service_503"]
    assert "Check service health" in documents_text[0]
    assert metadata == [{"source": "service_503.md", "type": "sop"}]


def test_ingest_documents_handles_missing_directory(tmp_path, monkeypatch):
    class TestCollection:
        def count(self):
            return 0

    monkeypatch.setattr(ingest, "DOCUMENTS_PATH", tmp_path / "missing")
    monkeypatch.setattr(ingest, "collection", TestCollection())

    ingest.ingest_documents()
