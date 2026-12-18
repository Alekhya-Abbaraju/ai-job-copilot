from pydantic import BaseModel, Field

class IngestRequest(BaseModel):
    user_id: str = Field(min_length=1, max_length=120)
    document_id: str = Field(min_length=1, max_length=120)
    filename: str = Field(min_length=1, max_length=255)
    text: str | None = None

class QueryRequest(BaseModel):
    user_id: str = Field(min_length=1, max_length=120)
    question: str = Field(min_length=3, max_length=4000)
    top_k: int = Field(default=5, ge=1, le=10)

class AgentRequest(QueryRequest):
    job_description: str = Field(min_length=20, max_length=12000)

class Source(BaseModel):
    document_id: str
    chunk_index: int
    content: str
    similarity: float

class AnswerResponse(BaseModel):
    answer: str
    sources: list[Source]
