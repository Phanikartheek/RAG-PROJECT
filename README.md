# Multi-Agent AI Collaboration Platform

A local-first multi-agent AI collaboration system using FastAPI, React, LangGraph-style orchestration, RAG, memory, PostgreSQL, FAISS, and Ollama-hosted LLMs.

The scaffold is designed to run without OpenAI, Gemini, Claude, or paid API services. All model access is routed through an Ollama adapter so the active model can be changed without changing agent code.

## What Is Included

- FastAPI backend with modular services for agents, workflows, memory, RAG, documents, analytics, and Ollama
- React + TypeScript frontend with dashboard, chat workspace, agent monitor, document upload, memory explorer, analytics, and settings panels
- Structured agent communication contracts
- Local LLM adapter for Ollama
- RAG ingestion and retrieval service with optional Sentence Transformers + FAISS support
- Durable SQLite development storage for workflow history, messages, memory, document records, and evaluations
- PostgreSQL-ready data models and configuration for production hardening
- Self-correcting workflow loop where testing feedback can return work to the coding agent
- Docker Compose for backend, frontend, PostgreSQL, and Ollama
- Architecture, API, and deployment documentation

## Project Structure

```text
backend/
  app/
    agents/        Specialized agents
    api/           FastAPI route modules
    core/          Settings and shared config
    db/            Database models/session hooks
    memory/        Short-term and long-term memory services
    models/        Domain models
    rag/           Document processing, embeddings, retrieval
    schemas/       Message and API contracts
    services/      Ollama, analytics, auth helpers
    workflow/      Multi-agent orchestration
frontend/
  src/
    components/    UI components
    pages/         Workspace views
docs/              Architecture, API, deployment notes
infra/             Docker and Nginx files
```

## Quick Start

1. Install and start Ollama.
2. Pull a local model:

```powershell
ollama pull qwen3
```

3. Start the backend:

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

4. Start the frontend:

```powershell
cd frontend
npm install
npm run dev
```

5. Open the frontend at `http://localhost:5173`.

## Docker

```powershell
docker compose -f infra/docker-compose.yml up --build
```

The compose stack starts PostgreSQL, Ollama, backend, and frontend. Pull the preferred Ollama model into the Ollama container before expecting high-quality responses.

## Default Local Models

The backend uses these settings by default:

- Primary model: `qwen3`
- Ollama URL: `http://localhost:11434`
- Embedding model: `all-MiniLM-L6-v2`
- Vector backend: FAISS when installed, lexical fallback in development

Copy `.env.example` to `backend/.env` to customize settings.

## Current Scope

This is now a working local MVP rather than only a scaffold. It persists workflow history, agent outputs, messages, memory, and document records under `backend/storage/app.db`. The next hardening steps are production authentication, PostgreSQL migrations, background job execution, persisted FAISS indexes, and deeper evaluation metrics.
