import re
from dataclasses import dataclass
from pathlib import Path


@dataclass
class DocumentChunk:
    text: str
    metadata: dict


class DocumentProcessor:
    def extract_text(self, path: Path) -> str:
        suffix = path.suffix.lower()
        if suffix in {".txt", ".md"}:
            return path.read_text(encoding="utf-8", errors="ignore")
        if suffix == ".pdf":
            return self._extract_pdf(path)
        if suffix == ".docx":
            return self._extract_docx(path)
        raise ValueError(f"Unsupported document type: {suffix}")

    def clean(self, text: str) -> str:
        text = text.replace("\ufeff", " ")
        text = re.sub(r"[ \t]+", " ", text)
        text = re.sub(r"\n{3,}", "\n\n", text)
        return text.strip()

    def chunk(self, text: str, source: str, chunk_size: int = 900, overlap: int = 150) -> list[DocumentChunk]:
        words = self.clean(text).split()
        chunks: list[DocumentChunk] = []
        start = 0
        index = 0
        while start < len(words):
            end = min(start + chunk_size, len(words))
            chunk_text = " ".join(words[start:end])
            section = self._detect_section(chunk_text)
            chunks.append(
                DocumentChunk(
                    text=chunk_text,
                    metadata={
                        "source": source,
                        "chunk_index": index,
                        "section": section,
                        "word_start": start,
                        "word_end": end,
                    },
                )
            )
            if end == len(words):
                break
            start = max(0, end - overlap)
            index += 1
        return chunks

    def _extract_pdf(self, path: Path) -> str:
        try:
            from pypdf import PdfReader
        except ImportError as exc:
            raise RuntimeError("Install pypdf to process PDF files.") from exc

        reader = PdfReader(str(path))
        pages = []
        for page_number, page in enumerate(reader.pages, start=1):
            pages.append(f"\n[Page {page_number}]\n{page.extract_text() or ''}")
        return "\n".join(pages)

    def _extract_docx(self, path: Path) -> str:
        try:
            from docx import Document
        except ImportError as exc:
            raise RuntimeError("Install python-docx to process DOCX files.") from exc

        doc = Document(str(path))
        return "\n".join(paragraph.text for paragraph in doc.paragraphs)

    def _detect_section(self, text: str) -> str | None:
        for line in text.splitlines():
            candidate = line.strip()
            if 3 <= len(candidate) <= 90 and (candidate.istitle() or candidate.endswith(":")):
                return candidate.rstrip(":")
        return None
