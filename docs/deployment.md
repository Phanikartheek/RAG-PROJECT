# Deployment Guide

## Local Development

Start Ollama:

```powershell
ollama serve
ollama pull qwen3
```

Start the backend:

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

Start the frontend:

```powershell
cd frontend
npm install
npm run dev
```

## Docker Compose

```powershell
docker compose -f infra/docker-compose.yml up --build
```

Frontend: `http://localhost:8080`

Backend: `http://localhost:8000`

Ollama: `http://localhost:11434`

PostgreSQL: `localhost:5432`

## Production Hardening

- Replace development auth responses with persisted users, password hashing, and signed JWTs.
- Add Alembic migrations for database schema management.
- Add file size limits, malware scanning, and document processing queues.
- Persist FAISS indexes to disk and version embedding metadata.
- Add API rate limits and structured logs.
- Configure Nginx TLS and secure headers.
- Add container health checks and backup policies for PostgreSQL and model volumes.
