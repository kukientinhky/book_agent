"""
Configuration module - loads environment variables and provides app-wide settings.
"""
# Suppress logfire-plugin incompatibility warning (opentelemetry version mismatch)
import warnings
warnings.filterwarnings(
    "ignore",
    message=".*logfire-plugin.*",
    category=UserWarning,
)

# Patch sqlite3 with pysqlite3 for ChromaDB compatibility (requires sqlite >= 3.35)
# Only apply if pysqlite3 is available and the built-in sqlite3 is too old.
import sqlite3 as _stdlib_sqlite3
if _stdlib_sqlite3.sqlite_version_info < (3, 35, 0):
    try:
        __import__("pysqlite3")
        import sys
        sys.modules["sqlite3"] = sys.modules.pop("pysqlite3")
    except ImportError:
        pass  # Hope the built-in version works

import os
from pathlib import Path
from dotenv import load_dotenv

# Load .env file
load_dotenv()

# Base paths
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)

# OpenRouter Configuration (OpenAI-compatible API)
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "")
OPENROUTER_BASE_URL = os.getenv("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1")
LLM_MODEL = os.getenv("LLM_MODEL", "openai/gpt-4o-mini")
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "openai/text-embedding-3-small")

# Application Configuration
APP_ENV = os.getenv("APP_ENV", "development")
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
APP_HOST = os.getenv("APP_HOST", "0.0.0.0")
APP_PORT = int(os.getenv("APP_PORT", "8058"))

# Frontend Configuration (Next.js + CopilotKit)
FRONTEND_URL = os.getenv("FRONTEND_URL", "http://localhost:3000")

# Database Configuration
DATABASE_PATH = os.getenv("DATABASE_PATH", str(DATA_DIR / "books.db"))

# ChromaDB Configuration
CHROMA_PERSIST_DIR = os.getenv("CHROMA_PERSIST_DIR", str(DATA_DIR / "chroma_db"))
CHROMA_COLLECTION_NAME = os.getenv("CHROMA_COLLECTION_NAME", "book_embeddings")

# Guardrails Configuration
MAX_INPUT_LENGTH = int(os.getenv("MAX_INPUT_LENGTH", "2000"))
ENABLE_TOXICITY_FILTER = os.getenv("ENABLE_TOXICITY_FILTER", "true").lower() == "true"
ENABLE_TOPIC_RESTRICTION = os.getenv("ENABLE_TOPIC_RESTRICTION", "true").lower() == "true"

# Admin Configuration
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "admin123")
UPLOAD_DIR = os.getenv("UPLOAD_DIR", str(DATA_DIR / "uploads"))
Path(UPLOAD_DIR).mkdir(parents=True, exist_ok=True)

# Observability
ENABLE_OBSERVABILITY = os.getenv("ENABLE_OBSERVABILITY", "true").lower() == "true"
METRICS_LOG_FILE = os.getenv("METRICS_LOG_FILE", str(DATA_DIR / "logs" / "metrics.jsonl"))
Path(METRICS_LOG_FILE).parent.mkdir(parents=True, exist_ok=True)

# Langfuse Observability
LANGFUSE_SECRET_KEY = os.getenv("LANGFUSE_SECRET_KEY", "")
LANGFUSE_PUBLIC_KEY = os.getenv("LANGFUSE_PUBLIC_KEY", "")
LANGFUSE_BASE_URL = os.getenv("LANGFUSE_BASE_URL", "https://cloud.langfuse.com")


# =============================================================================
# Pydantic AI Model Configuration
# =============================================================================

def get_pydantic_ai_model():
    """Create a Pydantic AI OpenAI-compatible model pointing at OpenRouter."""
    from pydantic_ai.models.openai import OpenAIModel
    from pydantic_ai.providers.openai import OpenAIProvider

    return OpenAIModel(
        model_name=LLM_MODEL,
        provider=OpenAIProvider(
            base_url=OPENROUTER_BASE_URL,
            api_key=OPENROUTER_API_KEY,
        ),
    )
