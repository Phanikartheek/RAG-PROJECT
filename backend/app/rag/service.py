from pathlib import Path

from app.core.config import get_settings
from app.rag.document_processor import DocumentProcessor
from app.rag.vector_store import SearchResult, VectorStore


class RAGService:
    def __init__(self) -> None:
        settings = get_settings()
        self.processor = DocumentProcessor()
        self.vector_store = VectorStore(settings.embedding_model)

    def ingest_file(self, path: Path) -> dict:
        text = self.processor.extract_text(path)
        chunks = self.processor.chunk(text, source=path.name)
        count = self.vector_store.add_chunks(chunks)
        return {"document": path.name, "chunks": count}

    def retrieve(self, query: str, top_k: int = 4) -> list[SearchResult]:
        return self.vector_store.search(query, top_k=top_k)

    def assemble_context(self, query: str, top_k: int = 4) -> str:
        results = self.retrieve(query, top_k=top_k)
        if not results:
            return ""
        blocks = []
        for result in results:
            source = result.metadata.get("source", "unknown")
            section = result.metadata.get("section") or "general"
            blocks.append(f"[{source} | {section} | score={result.score:.3f}]\n{result.text}")
        return "\n\n".join(blocks)


rag_service = RAGService()
