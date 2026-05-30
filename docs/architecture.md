# Architecture

```mermaid
flowchart TD
  User["User"] --> React["React + TypeScript Workspace"]
  React --> API["FastAPI Backend"]
  API --> Workflow["Workflow Engine"]
  Workflow --> Manager["Manager Agent"]
  Manager --> Research["Research Agent"]
  Research --> Architecture["Architecture Agent"]
  Architecture --> Coding["Coding Agent"]
  Coding --> Testing["Testing Agent"]
  Testing --> Documentation["Documentation Agent"]
  Documentation --> Evaluation["Evaluation Agent"]
  Testing -->|self-correction feedback| Coding
  Workflow --> Memory["Memory Layer"]
  Workflow --> RAG["RAG Layer"]
  RAG --> FAISS["FAISS Vector Store"]
  RAG --> Embeddings["Sentence Transformers"]
  Workflow --> Ollama["Ollama Local LLM"]
  Memory --> Postgres["PostgreSQL"]
```

## Backend Modules

- `api`: HTTP routes for health, auth, workflows, documents, memory, and analytics.
- `agents`: specialized agent classes sharing the same execution interface.
- `workflow`: orchestrates agent order, structured messages, self-correction, metrics, and final delivery.
- `rag`: extracts text, normalizes content, chunks documents, embeds chunks, and retrieves top-k context.
- `memory`: keeps current workflow messages and durable memory records.
- `services`: Ollama adapter, analytics aggregation, and SQLite-backed persistence for workflow history, agent outputs, messages, memory, and document records.
- `db`: PostgreSQL-ready table models for users, projects, tasks, agents, documents, embeddings, messages, memory, evaluations, chat history, and analytics.

## Agent Communication

Agents communicate through `AgentMessage` objects:

- `task_request`
- `task_response`
- `agent_status`
- `shared_context`

Each message includes sender, recipient, task id, content, metadata, and timestamp.

## Model Agnosticism

Only `OllamaClient` knows how to call the model provider. Agents depend on the `LLMClient` protocol, so Qwen 3, Llama 3, DeepSeek R1, and Mistral can be switched by configuration or per workflow request.
