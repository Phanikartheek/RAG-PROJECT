import math
from collections import Counter
from dataclasses import dataclass

from app.rag.document_processor import DocumentChunk


@dataclass
class SearchResult:
    text: str
    metadata: dict
    score: float


class VectorStore:
    def __init__(self, embedding_model: str) -> None:
        self.embedding_model = embedding_model
        self._texts: list[str] = []
        self._metadata: list[dict] = []
        self._embeddings: list[list[float]] = []
        self._model = None
        self._index = None
        self._faiss = None
        self._load_optional_dependencies()

    def add_chunks(self, chunks: list[DocumentChunk]) -> int:
        if not chunks:
            return 0
        texts = [chunk.text for chunk in chunks]
        metadata = [chunk.metadata for chunk in chunks]
        embeddings = self._embed(texts)
        self._texts.extend(texts)
        self._metadata.extend(metadata)
        self._embeddings.extend(embeddings)
        self._rebuild_index()
        return len(chunks)

    def search(self, query: str, top_k: int = 4) -> list[SearchResult]:
        if not self._texts:
            return []
        if self._index is not None:
            return self._search_faiss(query, top_k)
        return self._search_lexical(query, top_k)

    def _load_optional_dependencies(self) -> None:
        try:
            import faiss
            from sentence_transformers import SentenceTransformer

            self._faiss = faiss
            self._model = SentenceTransformer(self.embedding_model)
        except Exception:
            self._faiss = None
            self._model = None

    def _embed(self, texts: list[str]) -> list[list[float]]:
        if self._model is not None:
            vectors = self._model.encode(texts, normalize_embeddings=True)
            return [vector.astype("float32").tolist() for vector in vectors]
        return [self._lexical_vector(text) for text in texts]

    def _rebuild_index(self) -> None:
        if self._faiss is None or self._model is None or not self._embeddings:
            self._index = None
            return
        import numpy as np

        matrix = np.array(self._embeddings, dtype="float32")
        self._index = self._faiss.IndexFlatIP(matrix.shape[1])
        self._index.add(matrix)

    def _search_faiss(self, query: str, top_k: int) -> list[SearchResult]:
        import numpy as np

        query_vector = np.array(self._embed([query]), dtype="float32")
        scores, indexes = self._index.search(query_vector, min(top_k, len(self._texts)))
        results: list[SearchResult] = []
        for score, index in zip(scores[0], indexes[0]):
            if index >= 0:
                results.append(SearchResult(self._texts[index], self._metadata[index], float(score)))
        return results

    def _search_lexical(self, query: str, top_k: int) -> list[SearchResult]:
        query_vector = Counter(query.lower().split())
        scored = []
        for index, text in enumerate(self._texts):
            score = self._cosine(query_vector, Counter(text.lower().split()))
            scored.append((score, index))
        scored.sort(reverse=True)
        return [
            SearchResult(self._texts[index], self._metadata[index], score)
            for score, index in scored[:top_k]
            if score > 0
        ]

    def _lexical_vector(self, text: str) -> list[float]:
        tokens = text.lower().split()
        token_count = Counter(tokens)
        vocabulary = sorted(token_count)[:384]
        return [float(token_count[token]) for token in vocabulary] or [0.0]

    def _cosine(self, left: Counter, right: Counter) -> float:
        keys = set(left) | set(right)
        numerator = sum(left[key] * right[key] for key in keys)
        left_norm = math.sqrt(sum(value * value for value in left.values()))
        right_norm = math.sqrt(sum(value * value for value in right.values()))
        if not left_norm or not right_norm:
            return 0.0
        return numerator / (left_norm * right_norm)
