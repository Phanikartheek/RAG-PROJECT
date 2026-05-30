import json
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from app.core.config import get_settings
from app.schemas.messages import AgentMessage, AgentOutput, WorkflowResponse


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


class PersistenceService:
    def __init__(self) -> None:
        settings = get_settings()
        self.path = Path(settings.sqlite_path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.initialize()

    @contextmanager
    def connect(self):
        conn = sqlite3.connect(self.path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        finally:
            conn.close()

    def initialize(self) -> None:
        with self.connect() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS workflow_runs (
                    id TEXT PRIMARY KEY,
                    goal TEXT NOT NULL,
                    model TEXT,
                    top_k INTEGER NOT NULL,
                    final_response TEXT NOT NULL,
                    metrics_json TEXT NOT NULL,
                    evaluation_score REAL,
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS agent_outputs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    run_id TEXT NOT NULL,
                    position INTEGER NOT NULL,
                    role TEXT NOT NULL,
                    title TEXT NOT NULL,
                    content TEXT NOT NULL,
                    score REAL,
                    metadata_json TEXT NOT NULL,
                    FOREIGN KEY (run_id) REFERENCES workflow_runs(id)
                );

                CREATE TABLE IF NOT EXISTS agent_messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    run_id TEXT NOT NULL,
                    message_id TEXT NOT NULL,
                    message_type TEXT NOT NULL,
                    sender TEXT NOT NULL,
                    recipient TEXT,
                    task_id TEXT,
                    content TEXT NOT NULL,
                    metadata_json TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    FOREIGN KEY (run_id) REFERENCES workflow_runs(id)
                );

                CREATE TABLE IF NOT EXISTS memory_records (
                    key TEXT PRIMARY KEY,
                    value TEXT NOT NULL,
                    project_id TEXT,
                    tags_json TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS documents (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    filename TEXT NOT NULL,
                    stored_as TEXT NOT NULL,
                    chunks INTEGER NOT NULL,
                    metadata_json TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );

                CREATE INDEX IF NOT EXISTS idx_workflow_created_at ON workflow_runs(created_at);
                CREATE INDEX IF NOT EXISTS idx_outputs_run_id ON agent_outputs(run_id);
                CREATE INDEX IF NOT EXISTS idx_messages_run_id ON agent_messages(run_id);
                CREATE INDEX IF NOT EXISTS idx_memory_project_id ON memory_records(project_id);
                """
            )

    def save_workflow(self, response: WorkflowResponse, model: str | None, top_k: int) -> None:
        run_id = str(response.metrics["project_id"])
        with self.connect() as conn:
            conn.execute(
                """
                INSERT OR REPLACE INTO workflow_runs
                (id, goal, model, top_k, final_response, metrics_json, evaluation_score, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    run_id,
                    response.goal,
                    model,
                    top_k,
                    response.final_response,
                    json.dumps(response.metrics),
                    response.metrics.get("evaluation_score"),
                    utc_now(),
                ),
            )
            conn.execute("DELETE FROM agent_outputs WHERE run_id = ?", (run_id,))
            conn.execute("DELETE FROM agent_messages WHERE run_id = ?", (run_id,))
            for position, output in enumerate(response.outputs):
                conn.execute(
                    """
                    INSERT INTO agent_outputs
                    (run_id, position, role, title, content, score, metadata_json)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        run_id,
                        position,
                        output.role.value,
                        output.title,
                        output.content,
                        output.score,
                        json.dumps(output.metadata),
                    ),
                )
            for message in response.messages:
                self._insert_message(conn, run_id, message)

    def list_workflows(self, limit: int = 20) -> list[dict[str, Any]]:
        with self.connect() as conn:
            rows = conn.execute(
                """
                SELECT id, goal, model, top_k, metrics_json, evaluation_score, created_at
                FROM workflow_runs
                ORDER BY created_at DESC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()
        return [self._workflow_summary(row) for row in rows]

    def get_workflow(self, run_id: str) -> dict[str, Any] | None:
        with self.connect() as conn:
            run = conn.execute("SELECT * FROM workflow_runs WHERE id = ?", (run_id,)).fetchone()
            if not run:
                return None
            outputs = conn.execute(
                "SELECT * FROM agent_outputs WHERE run_id = ? ORDER BY position ASC", (run_id,)
            ).fetchall()
            messages = conn.execute(
                "SELECT * FROM agent_messages WHERE run_id = ? ORDER BY id ASC", (run_id,)
            ).fetchall()
        return {
            "goal": run["goal"],
            "final_response": run["final_response"],
            "metrics": json.loads(run["metrics_json"]),
            "outputs": [self._output_dict(row) for row in outputs],
            "messages": [self._message_dict(row) for row in messages],
            "created_at": run["created_at"],
        }

    def save_memory(self, key: str, value: str, project_id: str | None, tags: list[str], created_at: str) -> None:
        with self.connect() as conn:
            conn.execute(
                """
                INSERT OR REPLACE INTO memory_records (key, value, project_id, tags_json, created_at)
                VALUES (?, ?, ?, ?, ?)
                """,
                (key, value, project_id, json.dumps(tags), created_at),
            )

    def search_memory(self, query: str | None = None, project_id: str | None = None) -> list[dict[str, Any]]:
        sql = "SELECT * FROM memory_records WHERE 1 = 1"
        params: list[Any] = []
        if project_id:
            sql += " AND project_id = ?"
            params.append(project_id)
        if query:
            sql += " AND lower(value) LIKE ?"
            params.append(f"%{query.lower()}%")
        sql += " ORDER BY created_at DESC LIMIT 100"
        with self.connect() as conn:
            rows = conn.execute(sql, params).fetchall()
        return [
            {
                "key": row["key"],
                "value": row["value"],
                "project_id": row["project_id"],
                "tags": json.loads(row["tags_json"]),
                "created_at": row["created_at"],
            }
            for row in rows
        ]

    def save_document(self, filename: str, stored_as: str, chunks: int, metadata: dict[str, Any] | None = None) -> None:
        with self.connect() as conn:
            conn.execute(
                """
                INSERT INTO documents (filename, stored_as, chunks, metadata_json, created_at)
                VALUES (?, ?, ?, ?, ?)
                """,
                (filename, stored_as, chunks, json.dumps(metadata or {}), utc_now()),
            )

    def list_documents(self) -> list[dict[str, Any]]:
        with self.connect() as conn:
            rows = conn.execute(
                "SELECT * FROM documents ORDER BY created_at DESC LIMIT 100"
            ).fetchall()
        return [
            {
                "id": row["id"],
                "filename": row["filename"],
                "stored_as": row["stored_as"],
                "chunks": row["chunks"],
                "metadata": json.loads(row["metadata_json"]),
                "created_at": row["created_at"],
            }
            for row in rows
        ]

    def _insert_message(self, conn: sqlite3.Connection, run_id: str, message: AgentMessage) -> None:
        conn.execute(
            """
            INSERT INTO agent_messages
            (run_id, message_id, message_type, sender, recipient, task_id, content, metadata_json, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                run_id,
                message.id,
                message.type.value,
                message.sender.value,
                message.recipient.value if message.recipient else None,
                message.task_id,
                message.content,
                json.dumps(message.metadata),
                message.created_at.isoformat(),
            ),
        )

    def _workflow_summary(self, row: sqlite3.Row) -> dict[str, Any]:
        metrics = json.loads(row["metrics_json"])
        return {
            "id": row["id"],
            "goal": row["goal"],
            "model": row["model"],
            "top_k": row["top_k"],
            "evaluation_score": row["evaluation_score"],
            "elapsed_seconds": metrics.get("elapsed_seconds"),
            "retrieved_chunks": metrics.get("retrieved_chunks"),
            "created_at": row["created_at"],
        }

    def _output_dict(self, row: sqlite3.Row) -> dict[str, Any]:
        return {
            "role": row["role"],
            "title": row["title"],
            "content": row["content"],
            "score": row["score"],
            "metadata": json.loads(row["metadata_json"]),
        }

    def _message_dict(self, row: sqlite3.Row) -> dict[str, Any]:
        return {
            "id": row["message_id"],
            "type": row["message_type"],
            "sender": row["sender"],
            "recipient": row["recipient"],
            "task_id": row["task_id"],
            "content": row["content"],
            "metadata": json.loads(row["metadata_json"]),
            "created_at": row["created_at"],
        }


persistence_service = PersistenceService()
