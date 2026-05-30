from pydantic import BaseModel, Field
from fastapi import APIRouter

from app.memory.store import memory_store
from app.services.persistence import persistence_service

router = APIRouter(prefix="/memory", tags=["memory"])


class MemoryCreate(BaseModel):
    value: str
    project_id: str | None = None
    tags: list[str] = Field(default_factory=list)


@router.post("")
async def create_memory(payload: MemoryCreate) -> dict:
    record = memory_store.remember(payload.value, project_id=payload.project_id, tags=payload.tags)
    persistence_service.save_memory(
        key=record.key,
        value=record.value,
        project_id=record.project_id,
        tags=record.tags,
        created_at=record.created_at.isoformat(),
    )
    return {
        "key": record.key,
        "value": record.value,
        "project_id": record.project_id,
        "tags": record.tags,
        "created_at": record.created_at.isoformat(),
    }


@router.get("")
async def list_memory(query: str | None = None, project_id: str | None = None) -> dict:
    return {"items": persistence_service.search_memory(query=query, project_id=project_id)}
