"""
embed.py — Embed chunks and store in ChromaDB.

Strategy:
  - Load chunks from data/chunks.json
  - Embed using sentence-transformers (all-MiniLM-L6-v2) — runs locally, no API key
  - Store embeddings + metadata in ChromaDB for fast retrieval

Run:
    python src/embed.py
"""

import json
import os
from pathlib import Path

import chromadb
from chromadb.utils import embedding_functions
from tqdm import tqdm

import sys
sys.path.insert(0, str(Path(__file__).parent))
from config import (
    DATA_DIR, CHROMA_DB_PATH, CHROMA_COLLECTION_NAME, EMBEDDING_MODEL
)

CHUNKS_PATH = os.path.join(DATA_DIR, "chunks.json")
BATCH_SIZE  = 64   # ChromaDB insert batch size


def load_chunks(path: str = CHUNKS_PATH) -> list[dict]:
    """Load chunks from the JSON file produced by ingest.py."""
    if not os.path.exists(path):
        raise FileNotFoundError(
            f"chunks.json not found at '{path}'. Run 'python src/ingest.py' first."
        )
    with open(path, "r", encoding="utf-8") as f:
        chunks = json.load(f)
    print(f"[+] Loaded {len(chunks)} chunks from {path}")
    return chunks


def build_collection(chunks: list[dict]) -> chromadb.Collection:
    """
    Create (or reset) ChromaDB collection and insert all chunks.
    Uses sentence-transformers for local embedding — no API key needed.
    """
    print(f"[+] Initialising ChromaDB at '{CHROMA_DB_PATH}'")
    client = chromadb.PersistentClient(path=CHROMA_DB_PATH)

    # Embedding function — runs fully locally
    print(f"[+] Loading embedding model '{EMBEDDING_MODEL}' (first run downloads ~90MB)...")
    ef = embedding_functions.SentenceTransformerEmbeddingFunction(
        model_name=EMBEDDING_MODEL
    )

    # Drop and recreate collection for a clean build
    try:
        client.delete_collection(CHROMA_COLLECTION_NAME)
        print(f"[+] Dropped existing collection '{CHROMA_COLLECTION_NAME}'")
    except Exception:
        pass

    collection = client.create_collection(
        name=CHROMA_COLLECTION_NAME,
        embedding_function=ef,
        metadata={"hnsw:space": "cosine"}   # cosine similarity for text
    )
    print(f"[+] Created collection '{CHROMA_COLLECTION_NAME}'")

    # Insert in batches
    print(f"[+] Embedding and inserting {len(chunks)} chunks (this may take a few minutes)...")

    ids       = [c["id"]          for c in chunks]
    documents = [c["text"]        for c in chunks]
    metadatas = [
        {
            "source_pdf":  c["source_pdf"],
            "page_num":    str(c["page_num"]),
            "standard_id": c["standard_id"],
        }
        for c in chunks
    ]

    for i in tqdm(range(0, len(chunks), BATCH_SIZE), desc="Inserting batches"):
        batch_ids   = ids[i:i+BATCH_SIZE]
        batch_docs  = documents[i:i+BATCH_SIZE]
        batch_meta  = metadatas[i:i+BATCH_SIZE]
        collection.add(
            ids=batch_ids,
            documents=batch_docs,
            metadatas=batch_meta,
        )

    print(f"\n[+] Collection size: {collection.count()} chunks indexed")
    return collection


def verify_collection(collection: chromadb.Collection):
    """Run a quick test query to verify the collection works."""
    print("\n[+] Running test query: 'cement specification grade'")
    results = collection.query(
        query_texts=["cement specification grade"],
        n_results=3
    )
    print("    Top 3 results:")
    for i, (doc, meta) in enumerate(zip(
        results["documents"][0],
        results["metadatas"][0]
    )):
        print(f"\n    [{i+1}] Standard : {meta['standard_id']}")
        print(f"         Page     : {meta['page_num']}")
        print(f"         Preview  : {doc[:120]}...")


if __name__ == "__main__":
    print("=" * 60)
    print("  BIS RAG — Step 3: Embedding & ChromaDB Indexing")
    print("=" * 60)

    chunks     = load_chunks()
    collection = build_collection(chunks)
    verify_collection(collection)

    print(f"\n✅ Embedding complete! Run 'python src/generate.py' next.")