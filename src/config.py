"""
config.py — Central configuration for the BIS RAG pipeline.
"""

import os
from dotenv import load_dotenv

load_dotenv()

# ── LLM (Groq) ────────────────────────────────────────────────────────────────
GROQ_API_KEY: str = os.getenv("GROQ_API_KEY", "")
GROQ_MODEL:   str = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")

# ── Embeddings ────────────────────────────────────────────────────────────────
EMBEDDING_MODEL: str = os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2")

# ── ChromaDB ──────────────────────────────────────────────────────────────────
CHROMA_DB_PATH:        str = os.getenv("CHROMA_DB_PATH", "./chroma_db")
CHROMA_COLLECTION_NAME: str = "bis_standards"

# ── Retrieval ─────────────────────────────────────────────────────────────────
TOP_K_RETRIEVE: int = int(os.getenv("TOP_K_RETRIEVE", "10"))
TOP_N_RESULTS:  int = int(os.getenv("TOP_N_RESULTS", "5"))

# ── Data paths ────────────────────────────────────────────────────────────────
DATA_DIR: str = "./data"
PDF_DIR:  str = "./data/pdfs"

# ── Chunking ──────────────────────────────────────────────────────────────────
CHUNK_SIZE:    int = 500
CHUNK_OVERLAP: int = 100

# ── Validation ────────────────────────────────────────────────────────────────
def validate():
    if not GROQ_API_KEY:
        raise EnvironmentError(
            "GROQ_API_KEY is not set. Add it to your .env file."
        )

if __name__ == "__main__":
    validate()
    print("✅ Config loaded successfully.")
    print(f"   Model      : {GROQ_MODEL}")
    print(f"   Embeddings : {EMBEDDING_MODEL}")
    print(f"   ChromaDB   : {CHROMA_DB_PATH}")
    print(f"   Top-K      : {TOP_K_RETRIEVE}  →  Top-N: {TOP_N_RESULTS}")