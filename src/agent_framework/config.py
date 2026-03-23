from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    # Ollama
    ollama_host: str = Field(default="http://localhost:11434")
    orchestrator_model: str = Field(default="qwen2.5:7b")
    worker_model: str = Field(default="qwen2.5:7b")
    embed_model: str = Field(default="all-MiniLM-L6-v2")

    # Qdrant
    qdrant_host: str = Field(default="localhost")
    qdrant_port: int = Field(default=6333)
    qdrant_collection: str = Field(default="agent_memory")

    # Memory
    max_short_term_tokens: int = Field(default=4000)
    memory_top_k: int = Field(default=3)
    memory_score_threshold: float = Field(default=0.5)

    # Retry
    llm_max_retries: int = Field(default=3)
    llm_retry_wait: float = Field(default=2.0)

    # Tools
    search_max_results: int = Field(default=5)
    file_read_whitelist: list[str] = Field(default=["/tmp", "/home"])

    # API
    api_host: str = Field(default="0.0.0.0")
    api_port: int = Field(default=8000)

    # Tracing
    trace_output_dir: str = Field(default="./traces")

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()
