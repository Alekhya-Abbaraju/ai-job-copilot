import io
import re
import fitz
from docx import Document
import httpx
from app.config import settings


def extract_text(filename: str, raw: bytes) -> str:
    name = filename.lower()
    if name.endswith(".pdf"):
        with fitz.open(stream=raw, filetype="pdf") as pdf:
            return "\n".join(page.get_text() for page in pdf)
    if name.endswith(".docx"):
        doc = Document(io.BytesIO(raw))
        return "\n".join(p.text for p in doc.paragraphs)
    if name.endswith(".txt"):
        return raw.decode("utf-8", errors="replace")
    raise ValueError("Supported formats: PDF, DOCX, TXT")


def chunk_text(text: str) -> list[str]:
    clean = re.sub(r"\s+", " ", text).strip()
    if not clean:
        return []
    size, overlap = settings.chunk_size, settings.chunk_overlap
    chunks, start = [], 0
    while start < len(clean):
        end = min(start + size, len(clean))
        if end < len(clean):
            boundary = clean.rfind(" ", start, end)
            if boundary > start + size // 2:
                end = boundary
        chunks.append(clean[start:end].strip())
        if end == len(clean):
            break
        start = max(end - overlap, start + 1)
    return chunks


async def ollama_embed(texts: list[str]) -> list[list[float]]:
    async with httpx.AsyncClient(timeout=90) as client:
        response = await client.post(f"{settings.ollama_base_url}/api/embed", json={"model": settings.ollama_embed_model, "input": texts})
        response.raise_for_status()
        return response.json()["embeddings"]


async def ollama_answer(question: str, contexts: list[str]) -> str:
    prompt = "Answer using only the resume evidence below. If evidence is insufficient, say so. Do not invent experience.\n\nEVIDENCE:\n" + "\n---\n".join(contexts) + "\n\nQUESTION: " + question
    async with httpx.AsyncClient(timeout=120) as client:
        response = await client.post(f"{settings.ollama_base_url}/api/chat", json={"model": settings.ollama_chat_model, "stream": False, "messages": [{"role": "user", "content": prompt}]})
        response.raise_for_status()
        return response.json()["message"]["content"]
