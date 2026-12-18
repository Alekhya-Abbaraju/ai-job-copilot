from contextlib import contextmanager
from psycopg_pool import ConnectionPool
from pgvector.psycopg import register_vector
from app.config import settings

pool = ConnectionPool(settings.database_url, min_size=1, max_size=5, open=False)

def initialize() -> None:
    pool.open(wait=True)
    with pool.connection() as conn:
        conn.execute("CREATE EXTENSION IF NOT EXISTS vector")
        conn.execute(f"CREATE TABLE IF NOT EXISTS resume_chunks (id BIGSERIAL PRIMARY KEY, user_id TEXT NOT NULL, document_id TEXT NOT NULL, filename TEXT NOT NULL, chunk_index INTEGER NOT NULL, content TEXT NOT NULL, embedding vector({settings.embedding_dimensions}) NOT NULL, created_at TIMESTAMPTZ DEFAULT NOW(), UNIQUE(user_id, document_id, chunk_index))")
        conn.execute("CREATE INDEX IF NOT EXISTS resume_chunks_user_idx ON resume_chunks(user_id)")
        register_vector(conn)
        conn.commit()

@contextmanager
def connection():
    with pool.connection() as conn:
        register_vector(conn)
        yield conn
