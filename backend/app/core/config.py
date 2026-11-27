from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Optional
from pathlib import Path

_backend_dir = Path(__file__).resolve().parent.parent.parent
_env_files = (
    str(_backend_dir / ".env"),
    str(_backend_dir.parent / ".env")
)

class Settings(BaseSettings):
    APP_NAME: str = "AxonAI - Adaptive Education Intelligence System"
    PROJECT_NAME: str = "AxonAI"
    
    # Evaluator & Mastery Scoring Config
    DIFFICULTY_WEIGHT_EASY: float = 1.0
    DIFFICULTY_WEIGHT_MEDIUM: float = 1.25
    DIFFICULTY_WEIGHT_HARD: float = 1.5
    MASTERY_WEAK_THRESHOLD: float = 0.6
    MASTERY_STRONG_THRESHOLD: float = 0.8
    
    # PostgreSQL
    DATABASE_URL: Optional[str] = None
    POSTGRES_USER: Optional[str] = None
    POSTGRES_PASSWORD: Optional[str] = None
    POSTGRES_DB: Optional[str] = None
    POSTGRES_HOST: Optional[str] = None
    POSTGRES_PORT: str = "5432"
    
    @property
    def SQLALCHEMY_DATABASE_URI(self) -> str:
        if self.DATABASE_URL:
            url = self.DATABASE_URL
            if url.startswith("postgres://"):
                url = url.replace("postgres://", "postgresql+psycopg2://", 1)
            elif url.startswith("postgresql://"):
                url = url.replace("postgresql://", "postgresql+psycopg2://", 1)
            return url
        return f"postgresql+psycopg2://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}@{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"
    
    # Security
    SECRET_KEY: str = "axonai-super-secret-key-change-in-production"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 43200 # 30 days
    
    # LLM & Vector DB
    LLM_PROVIDER: str = "gemini" # gemini or openai
    EMBEDDING_PROVIDER: str = "gemini" # gemini or openai
    OPENAI_API_KEY: Optional[str] = None
    GEMINI_API_KEY: Optional[str] = None
    GOOGLE_API_KEY: Optional[str] = None
    PINECONE_API_KEY: Optional[str] = None
    PINECONE_ENV: Optional[str] = "us-east-1"
    PINECONE_INDEX_NAME: str = "axonai-index"
    EMBEDDING_MODEL: str = "models/gemini-embedding-001"
    LLM_MODEL: str = "gemini-flash-lite-latest"
    EMBEDDING_DIMENSION: int = 1536
    
    # Tutor Agent Config
    TUTOR_SIMILARITY_THRESHOLD: float = 0.55

    @property
    def EFFECTIVE_GOOGLE_API_KEY(self) -> Optional[str]:
        return self.GEMINI_API_KEY or self.GOOGLE_API_KEY

    model_config = SettingsConfigDict(env_file=_env_files, env_ignore_empty=True, extra="ignore")

settings = Settings()
