from dataclasses import dataclass, field
from datetime import datetime, timezone
from uuid import uuid4

from app.schemas.messages import AgentMessage


@dataclass
class MemoryRecord:
    key: str
    value: str
    project_id: str | None = None
    tags: list[str] = field(default_factory=list)
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


class MemoryStore:
    def __init__(self) -> None:
        self.short_term: dict[str, list[AgentMessage]] = {}
        self.long_term: list[MemoryRecord] = []

    def add_messages(self, project_id: str, messages: list[AgentMessage]) -> None:
        self.short_term.setdefault(project_id, []).extend(messages)

    def get_messages(self, project_id: str) -> list[AgentMessage]:
        return self.short_term.get(project_id, [])

    def remember(self, value: str, project_id: str | None = None, tags: list[str] | None = None) -> MemoryRecord:
        record = MemoryRecord(key=str(uuid4()), value=value, project_id=project_id, tags=tags or [])
        self.long_term.append(record)
        return record

    def search(self, query: str | None = None, project_id: str | None = None) -> list[MemoryRecord]:
        records = self.long_term
        if project_id:
            records = [record for record in records if record.project_id == project_id]
        if query:
            query_lower = query.lower()
            records = [record for record in records if query_lower in record.value.lower()]
        return records


memory_store = MemoryStore()
