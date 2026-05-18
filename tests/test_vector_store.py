"""Tests for vector store and RAG pipeline"""
import pytest
from vector_store.store import VectorStore


class TestVectorStore:
    def setup_method(self):
        self.store = VectorStore(persist_dir="/tmp/test_chroma")

    def test_add_document(self):
        doc_id = self.store.add_document("Test document about AI")
        assert doc_id is not None
        assert self.store.get_stats()["total_documents"] == 1

    def test_add_multiple(self):
        docs = [
            {"text": "Bitcoin price analysis", "metadata": {"source": "news"}},
            {"text": "Ethereum staking rewards", "metadata": {"source": "report"}},
        ]
        ids = self.store.add_documents(docs)
        assert len(ids) == 2

    def test_query(self):
        self.store.add_document("Machine learning is transforming finance")
        self.store.add_document("Deep learning models improve accuracy")
        results = self.store.query("AI and finance")
        assert len(results) > 0

    def test_delete(self):
        doc_id = self.store.add_document("Temporary document")
        assert self.store.delete_document(doc_id) is True
        assert self.store.get_stats()["total_documents"] == 0

    def test_empty_query(self):
        results = self.store.query("nothing")
        assert len(results) == 0
