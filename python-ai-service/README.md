# Python AI Service

Implemented Python FastAPI microservice providing resume ingestion, vector search, retrieval-augmented generation (RAG), and a RAG-backed resume-to-job skill-gap workflow alongside the existing Java/Spring Boot backend. The Java backend is not yet integrated with this service.

## Stack
- Python 3.11, FastAPI, Pydantic
- PyMuPDF (PDF), python-docx (DOCX), TXT extraction
- Ollama embeddings (`nomic-embed-text`) and chat (`qwen2.5:3b`)
- PostgreSQL + pgvector for per-user vector retrieval
- Pytest and Docker

## Run locally
1. Start Ollama and pull models: `ollama pull qwen2.5:3b` and `ollama pull nomic-embed-text`.
2. Start PostgreSQL with pgvector (or run `docker compose up -d vector-db` from this directory).
3. Copy `.env.example` to `.env`; set `DATABASE_URL=postgresql://postgres:postgres@localhost:5433/ai_career` when using the compose database from your host.
4. Install dependencies: `python -m venv .venv`, activate it, then `pip install -r requirements.txt`.
5. Start API: `uvicorn app.main:app --reload --port 8001`.
6. Open `http://localhost:8001/docs`.

## Endpoints
- `GET /health` — health check.
- `POST /api/v1/ingest` — index extracted resume text.
- `POST /api/v1/ingest/file` — upload PDF, DOCX, or TXT and index it.
- `POST /api/v1/query` — retrieve relevant resume chunks and generate an evidence-grounded answer.
- `POST /api/v1/agent/skill-gap` — RAG-backed resume/job description skill-gap workflow.

## Example
```json
{
  "user_id": "demo-user",
  "document_id": "resume-001",
  "filename": "resume.pdf",
  "text": "Java, Spring Boot, React, PostgreSQL..."
}
```

## Important integration note
This service is a separate API; the Java backend is not yet wired to call it. Configure authentication and derive `user_id` from the authenticated Java identity before exposing it publicly. The `user_id` field is a tenant filter, not authentication. For production, add file-size limits, malware scanning, rate limiting, secrets management, migrations, and integration tests.

## Tests
Run `pytest` from this directory. Unit tests cover deterministic chunking. The test suite has not yet been run in this environment; live Ollama/PostgreSQL integration requires those services running.
