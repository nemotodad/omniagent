"""Vector Store -- Document embedding and similarity search"""
import hashlib
import json
import logging
import os
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)


class VectorStore:
    def __init__(self, persist_dir: str = "./chroma_db", collection_name: str = "omniagent"):
        self.persist_dir = persist_dir
        self.collection_name = collection_name
        self._documents: Dict[str, Dict] = {}
        self._embeddings: Dict[str, List[float]] = {}
        self._query_count = 0
        self._doc_count = 0
        os.makedirs(persist_dir, exist_ok=True)

    def _generate_id(self, text: str) -> str:
        return hashlib.md5(text.encode()).hexdigest()[:12]

    def _simple_embed(self, text: str) -> List[float]:
        words = text.lower().split()
        vocab = {}
        for w in words:
            if w not in vocab:
                vocab[w] = len(vocab)
        vec = [0.0] * 128
        for w in words:
            idx = hash(w) % 128
            vec[idx] += 1.0
        norm = sum(v*v for v in vec) ** 0.5
        if norm > 0:
            vec = [v/norm for v in vec]
        return vec

    def _cosine_similarity(self, a: List[float], b: List[float]) -> float:
        dot = sum(x*y for x, y in zip(a, b))
        norm_a = sum(x*x for x in a) ** 0.5
        norm_b = sum(x*x for x in b) ** 0.5
        if norm_a == 0 or norm_b == 0:
            return 0.0
        return dot / (norm_a * norm_b)

    def add_document(self, text: str, metadata: Dict[str, Any] = None) -> str:
        doc_id = self._generate_id(text)
        embedding = self._simple_embed(text)
        self._documents[doc_id] = {"text": text, "metadata": metadata or {}}
        self._embeddings[doc_id] = embedding
        self._doc_count += 1
        logger.debug(f"Added document {doc_id}")
        return doc_id

    def add_documents(self, documents: List[Dict[str, Any]]) -> List[str]:
        ids = []
        for doc in documents:
            doc_id = self.add_document(doc["text"], doc.get("metadata"))
            ids.append(doc_id)
        return ids

    def query(self, query_text: str, n_results: int = 5) -> List[Dict]:
        self._query_count += 1
        if not self._embeddings:
            return []
        query_vec = self._simple_embed(query_text)
        scores = []
        for doc_id, doc_vec in self._embeddings.items():
            score = self._cosine_similarity(query_vec, doc_vec)
            scores.append((doc_id, score))
        scores.sort(key=lambda x: x[1], reverse=True)
        results = []
        for doc_id, score in scores[:n_results]:
            doc = self._documents[doc_id]
            results.append({
                "id": doc_id, "text": doc["text"],
                "metadata": doc["metadata"], "score": round(score, 4),
            })
        return results

    def delete_document(self, doc_id: str) -> bool:
        if doc_id in self._documents:
            del self._documents[doc_id]
            self._embeddings.pop(doc_id, None)
            return True
        return False

    def get_stats(self) -> Dict:
        return {
            "total_documents": len(self._documents),
            "total_queries": self._query_count,
            "collection": self.collection_name,
        }
