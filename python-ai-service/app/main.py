from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, UploadFile, File, Form
from app.config import settings
from app.database import initialize, connection
from app.schemas import IngestRequest, QueryRequest, AgentRequest
from app.services import extract_text, chunk_text, ollama_embed, ollama_answer

@asynccontextmanager
async def lifespan(app: FastAPI):
    initialize()
    yield

app = FastAPI(title=settings.app_name, version="0.1.0", lifespan=lifespan)

@app.get("/health")
async def health():
    return {"status": "ok", "service": "python-ai-service"}

async def save_document(user_id: str, document_id: str, filename: str, text: str):
    chunks = chunk_text(text)
    if not chunks:
        raise HTTPException(400, "No readable text found in document")
    vectors = await ollama_embed(chunks)
    if any(len(v) != settings.embedding_dimensions for v in vectors):
        raise HTTPException(502, "Embedding dimensions do not match EMBEDDING_DIMENSIONS")
    with connection() as conn:
        conn.execute("DELETE FROM resume_chunks WHERE user_id=%s AND document_id=%s", (user_id, document_id))
        for index, (chunk, vector) in enumerate(zip(chunks, vectors)):
            conn.execute("INSERT INTO resume_chunks(user_id,document_id,filename,chunk_index,content,embedding) VALUES(%s,%s,%s,%s,%s,%s)", (user_id, document_id, filename, index, chunk, vector))
        conn.commit()
    return {"document_id": document_id, "chunks_indexed": len(chunks)}

@app.post("/api/v1/ingest")
async def ingest(request: IngestRequest):
    if not request.text or not request.text.strip():
        raise HTTPException(400, "Provide extracted resume text in 'text'")
    return await save_document(request.user_id, request.document_id, request.filename, request.text)

@app.post("/api/v1/ingest/file")
async def ingest_file(user_id: str = Form(...), document_id: str = Form(...), file: UploadFile = File(...)):
    try:
        raw = await file.read()
        text = extract_text(file.filename or "resume.txt", raw)
        return await save_document(user_id, document_id, file.filename or "resume.txt", text)
    except ValueError as exc:
        raise HTTPException(415, str(exc)) from exc

@app.post("/api/v1/query")
async def query(request: QueryRequest):
    try:
        vector = (await ollama_embed([request.question]))[0]
        with connection() as conn:
            rows = conn.execute("SELECT document_id,chunk_index,content,1-(embedding <=> %s) AS similarity FROM resume_chunks WHERE user_id=%s ORDER BY embedding <=> %s LIMIT %s", (vector, request.user_id, vector, request.top_k)).fetchall()
        contexts = [row[2] for row in rows]
        if not contexts:
            raise HTTPException(404, "No resume content found for this user. Ingest a resume first.")
        answer = await ollama_answer(request.question, contexts)
        return {"answer": answer, "sources": [{"document_id":r[0],"chunk_index":r[1],"content":r[2],"similarity":float(r[3])} for r in rows]}
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(502, f"AI or database request failed: {exc.__class__.__name__}") from exc

@app.post("/api/v1/agent/skill-gap")
async def skill_gap(request: AgentRequest):
    question = "Compare the resume evidence with this job description. Return: matching skills, missing or weakly evidenced skills, and truthful improvement suggestions. Never claim a skill not present in the evidence.\n\nJOB DESCRIPTION:\n" + request.job_description
    return await query(QueryRequest(user_id=request.user_id, question=question, top_k=request.top_k))
