# API

Base URL: `http://localhost:8000`

## Health

`GET /health`

Returns application status, environment, provider, and active model.

## Run Workflow

`POST /workflows/run`

```json
{
  "goal": "Build a Crop Recommendation System using Machine Learning",
  "project_id": "optional-project-id",
  "top_k": 4,
  "model": "qwen3"
}
```

Returns final delivery, agent outputs, structured messages, and workflow metrics.

## Workflow History

`GET /workflows`

Returns saved workflow runs ordered by newest first.

`GET /workflows/{run_id}`

Returns a persisted workflow run with final response, agent outputs, messages, metrics, and creation time.

## Upload Document

`POST /documents/upload`

Multipart form field:

- `file`: PDF, DOCX, TXT, or Markdown file

The backend extracts text, chunks it, generates embeddings when available, and indexes chunks for retrieval.

`GET /documents`

Returns uploaded document records with chunk counts and creation time.

## Search Documents

`GET /documents/search?query=rag&top_k=4`

Returns matching chunks with metadata and similarity score.

## Memory

`POST /memory`

```json
{
  "value": "User prefers FastAPI and React.",
  "project_id": "optional-project-id",
  "tags": ["preference"]
}
```

`GET /memory?query=FastAPI`

Returns matching long-term memory records.

## Analytics

`GET /analytics`

Returns workflow runs, task completion rate, retrieval failures, agent failures, average workflow time, and last run timestamp.
