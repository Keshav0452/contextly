from pathlib import Path
from dotenv import load_dotenv


BASE_DIR = Path(__file__).resolve().parent

load_dotenv(BASE_DIR / ".env")


# Paths

DATA_DIR = BASE_DIR / "data"

CHROMA_DIR = BASE_DIR / "chroma_db"


# AI models

EMBEDDING_MODEL = "gemini-embedding-001"

LLM_MODEL = "gemini-2.5-flash"

TEMPERATURE = 0


# Document processing

CHUNK_SIZE = 1000

CHUNK_OVERLAP = 200


# Vector database

COLLECTION_NAME = "contextly_documents"


# Retrieval

TOP_K = 4

CANDIDATE_K = 10

RERANKER_MODEL = "cross-encoder/ms-marco-MiniLM-L6-v2"

RERANK_CANDIDATE_K = 10

MAX_HISTORY_MESSAGES = 10