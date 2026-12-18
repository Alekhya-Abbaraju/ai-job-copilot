from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    app_name: str = "AI Career Assistant Python Service"
    ollama_base_url: str = "http://localhost:11434"
    ollama_chat_model: str = "qwen2.5:3b"
    ollama_embed_model: str = "nomic-embed-text"
    database_url: str = "postgresql://postgres:postgres@localhost:5432/ai_career"
    embedding_dimensions: int = 768
    chunk_size: int = 900
    chunk_overlap: int = 150
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()
