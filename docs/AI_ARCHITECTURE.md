# Python RAG Service Architecture

> **Status: Initial Python service implementation committed.** The repository now contains a FastAPI service with document extraction, chunking, Ollama embedding calls, PostgreSQL/pgvector persistence, semantic retrieval, RAG answer generation, and a RAG-backed skill-gap endpoint. Runtime verification against Ollama and PostgreSQL, Java-to-Python integration, production authentication, and autonomous LLM tool calling remain pending.
>
> The existing Java 21/Spring Boot application remains the main application backend. The Python service is a separate AI API; it is not yet wired into the Java request flow.

## Goal

Add a Python AI orchestration service for grounded resume and job-description analysis. Keep authentication, resume storage, job management, and existing business APIs in the Java services. The Python service would own retrieval-augmented generation (RAG) and controlled agent workflows.

## Implemented service boundary and intended application architecture

```text
React micro-frontends
        |
        v
Java Spring Boot APIs
(auth, resume, jobs, existing business workflows)
        |
        | authenticated internal REST call / Kafka event
        v
Python AI service (FastAPI)
        |
        +--> Ingestion pipeline
        |      Apache Tika / extracted text
        |      normalization + section-aware chunking
        |      metadata (user, resume, page, section, version)
        |      embedding generation
        |      vector storage (PostgreSQL + pgvector)
        |
        +--> RAG pipeline
        |      query normalization
        |      metadata and user-scope filters
        |      semantic / hybrid retrieval
        |      optional reranking
        |      evidence-grounded prompt
        |
        +--> Agent orchestration
        |      intent and tool selection
        |      schema-validated tool arguments
        |      permission checks
        |      bounded tool execution
        |      final answer with evidence
        |
        v
LLM provider / local model (configurable)
        |
        v
Structured response + source references
```

## 1. Implemented document ingestion

1. Receive an authenticated resume/document reference from the Java Resume Service; avoid duplicating file storage.
2. Extract text using the existing Apache Tika capability or accept already-extracted text.
3. Normalize whitespace and remove extraction noise while preserving headings and section boundaries.
4. Split content into section-aware chunks with configurable size and overlap.
5. Attach metadata such as user ID, resume ID, document version, section, page, and source.
6. Generate embeddings and upsert chunks into pgvector. Re-index only when the document version or embedding model changes.

## 2. Implemented retrieval and grounded generation

1. Convert the user's question into an embedding.
2. Apply tenant/user and document filters before retrieval so one user's resume data cannot leak to another.
3. Retrieve top-k chunks using vector similarity; consider hybrid keyword + vector retrieval for exact skills, company names, and certifications.
4. Optionally rerank candidates and discard low-relevance results using a measured threshold.
5. Build a prompt from the user question, retrieved passages, source metadata, and concise instructions.
6. Require the model to cite the supplied source references and return an explicit insufficient-evidence response when context is weak.

## 3. Next step: controlled agent and tool calling

Expose a small allow-listed set of tools, for example:

- `search_resume_chunks(query, resume_id)`
- `get_job_description(job_id)`
- `compare_resume_to_job(resume_id, job_id)`
- `get_skill_gap_report(resume_id, job_id)`

Use typed input schemas, validate ownership and authorization in the service layer, enforce timeouts, cap tool calls/agent steps, and make write operations require explicit authorization. The model may propose a tool call; application code must validate and execute it. Never treat model-generated arguments as trusted.

## 4. Reliability, latency, and safety considerations

- Use asynchronous I/O for network and database operations.
- Cache reusable embeddings and safe, user-scoped retrieval results with version-aware invalidation.
- Batch embedding requests and process ingestion asynchronously.
- Set timeouts, bounded retries with backoff, and clear fallbacks.
- Keep prompts concise and retrieve only the most relevant context.
- Redact sensitive data from logs; never log secrets or full resumes unnecessarily.
- Enforce per-user access control at retrieval and tool-execution boundaries.

## 5. Evaluation plan

Create a small, versioned evaluation dataset of resume/job questions with expected source documents and reference answers. Track:

- Retrieval: Recall@k, Precision@k, and ranking quality.
- Generation: faithfulness/groundedness, answer relevance, and citation correctness.
- Agent: tool-selection accuracy, argument validity, authorization failures, and unnecessary tool calls.
- Operations: p50/p95 latency, token usage, provider errors, retry rate, and cost per request.

Run regression evaluations whenever chunking, embedding models, prompts, retrieval settings, or LLM models change. Include adversarial tests for cross-user retrieval and prompt injection in uploaded documents.

## 6. Remaining implementation work

1. Build a standalone FastAPI service with health checks, configuration, typed request/response models, and authentication between services.
2. Implement ingestion, chunking, embedding generation, and pgvector persistence.
3. Implement filtered retrieval, reranking, grounded prompt construction, and source references.
4. Add a bounded tool registry and agent orchestration after the RAG path is tested.
5. Add automated evaluation, observability, load tests, and deployment configuration.
6. Integrate the Python service with the Java Resume Service behind an internal API boundary.

## Proposed Python stack

- Python 3.11+
- FastAPI + Pydantic
- PostgreSQL + pgvector
- Embedding model selected through configuration
- LLM provider adapter (local Ollama or hosted provider)
- Optional LangChain/LangGraph only where it simplifies orchestration
- Pytest for unit and integration tests
- Docker for packaging

The Python service dependencies and endpoints are present in the repository. Optional LangChain/LangGraph orchestration, autonomous tool calling, Java integration, production hardening, and full integration/evaluation tests are not implemented yet.
