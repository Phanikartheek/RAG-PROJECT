from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter, File, HTTPException, UploadFile

from app.core.config import get_settings
from app.rag.service import rag_service
from app.services.persistence import persistence_service

router = APIRouter(prefix="/documents", tags=["documents"])

SUPPORTED_SUFFIXES = {".pdf", ".docx", ".txt", ".md"}


@router.post("/upload")
async def upload_document(file: UploadFile = File(...)) -> dict:
    suffix = Path(file.filename or "").suffix.lower()
    if suffix not in SUPPORTED_SUFFIXES:
        raise HTTPException(status_code=400, detail=f"Unsupported file type: {suffix}")

    settings = get_settings()
    upload_dir = Path(settings.upload_dir)
    upload_dir.mkdir(parents=True, exist_ok=True)
    safe_name = f"{uuid4().hex}{suffix}"
    path = upload_dir / safe_name
    path.write_bytes(await file.read())
    result = rag_service.ingest_file(path)
    persistence_service.save_document(
        filename=file.filename or safe_name,
        stored_as=safe_name,
        chunks=int(result["chunks"]),
        metadata={"document": result["document"]},
    )
    return {"filename": file.filename, "stored_as": safe_name, **result}


@router.get("")
async def list_documents() -> dict:
    return {"items": persistence_service.list_documents()}


@router.get("/search")
async def search_documents(query: str, top_k: int = 4) -> dict:
    results = rag_service.retrieve(query, top_k=top_k)
    return {
        "query": query,
        "results": [
            {"text": result.text, "metadata": result.metadata, "score": result.score}
            for result in results
        ],
    }
