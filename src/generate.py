"""
generate.py — Polished version with better prompt, reranking, and richer rationale.
"""

import json
import time
import re
from pathlib import Path
from groq import Groq

import chromadb
from chromadb.utils import embedding_functions

import sys
sys.path.insert(0, str(Path(__file__).parent))
from config import (
    GROQ_API_KEY, GROQ_MODEL,
    CHROMA_DB_PATH, CHROMA_COLLECTION_NAME, EMBEDDING_MODEL,
    TOP_K_RETRIEVE, TOP_N_RESULTS,
    validate
)

validate()
_groq = Groq(api_key=GROQ_API_KEY)

_chroma_client = chromadb.PersistentClient(path=CHROMA_DB_PATH)
_ef = embedding_functions.SentenceTransformerEmbeddingFunction(
    model_name=EMBEDDING_MODEL
)
_collection = _chroma_client.get_collection(
    name=CHROMA_COLLECTION_NAME,
    embedding_function=_ef
)


# ── Retrieval ─────────────────────────────────────────────────────────────────

def retrieve_chunks(query: str, top_k: int = TOP_K_RETRIEVE) -> list[dict]:
    """Semantic search over ChromaDB. Deduplicates by standard_id."""
    results = _collection.query(query_texts=[query], n_results=top_k)
    seen_ids = set()
    chunks = []
    for doc, meta, dist in zip(
        results["documents"][0],
        results["metadatas"][0],
        results["distances"][0]
    ):
        std_id = meta.get("standard_id", "UNKNOWN")
        # Keep only the best chunk per standard (highest similarity)
        if std_id not in seen_ids:
            seen_ids.add(std_id)
            chunks.append({
                "text":        doc,
                "standard_id": std_id,
                "score":       round(1 - dist, 4)
            })
    return chunks


def normalize_standard_id(sid: str) -> str:
    """Normalize IS standard ID format: 'IS 269: 1989'"""
    sid = re.sub(r'\s+:', ':', sid)
    sid = re.sub(r'^IS\s+', 'IS ', sid)
    return sid.strip()


# ── Prompt ────────────────────────────────────────────────────────────────────

def build_prompt(query: str, chunks: list[dict]) -> str:
    context = "\n\n".join(
        f"[STANDARD: {c['standard_id']} | RELEVANCE: {c['score']}]\n{c['text'][:600]}"
        for c in chunks
    )
    return f"""You are a senior BIS compliance expert helping Indian MSEs identify mandatory Bureau of Indian Standards.

PRODUCT/MATERIAL QUERY:
{query}

RELEVANT BIS STANDARD EXCERPTS:
{context}

YOUR TASK:
Analyze the query carefully and recommend the {TOP_N_RESULTS} most relevant BIS standards from the excerpts above.

STRICT RULES:
1. standard_id MUST use exact format: "IS XXXX: YYYY" or "IS XXXX (Part N): YYYY" — NO space before colon
2. Only recommend standards explicitly present in the excerpts — never invent or hallucinate
3. Rank by relevance — most directly applicable standard FIRST
4. Write rationale that is specific: mention the standard's scope, grade, or requirement that matches the query
5. Return ONLY a valid JSON array — no markdown, no preamble, no explanation

OUTPUT (JSON array, most relevant first):
[
  {{
    "standard_id": "IS XXXX: YYYY",
    "title": "Official full title of the standard",
    "rationale": "Specific 2-sentence explanation: what this standard covers and exactly why it applies to this query."
  }}
]"""


# ── LLM ───────────────────────────────────────────────────────────────────────

def call_groq(prompt: str) -> str:
    response = _groq.chat.completions.create(
        model=GROQ_MODEL,
        messages=[
            {
                "role": "system",
                "content": "You are a BIS standards expert. Always respond with valid JSON only. Never hallucinate standard numbers."
            },
            {"role": "user", "content": prompt}
        ],
        temperature=0.05,      # very low for consistent factual output
        max_tokens=1500,
    )
    return response.choices[0].message.content.strip()


def parse_response(raw: str) -> list[dict]:
    clean = raw.strip()
    if "```" in clean:
        clean = clean.split("```")[1]
        if clean.startswith("json"):
            clean = clean[4:]
    clean = clean.strip().rstrip("`").strip()
    start = clean.find("[")
    end   = clean.rfind("]") + 1
    if start != -1 and end > start:
        clean = clean[start:end]
    try:
        standards = json.loads(clean)
        if not isinstance(standards, list):
            return []
        for s in standards:
            if "standard_id" in s:
                s["standard_id"] = normalize_standard_id(s["standard_id"])
        return standards
    except Exception as e:
        print(f"  [!] JSON parse error: {e}\n  Raw: {raw[:300]}")
        return []


# ── Main pipeline ─────────────────────────────────────────────────────────────

def recommend(query: str) -> dict:
    """Full RAG pipeline: query → retrieve → deduplicate → generate → parse."""
    start     = time.time()
    chunks    = retrieve_chunks(query, top_k=TOP_K_RETRIEVE)
    prompt    = build_prompt(query, chunks)
    raw       = call_groq(prompt)
    standards = parse_response(raw)
    latency   = round(time.time() - start, 3)
    return {"retrieved_standards": standards, "latency_seconds": latency}


if __name__ == "__main__":
    print("=" * 60)
    print("  BIS RAG — Polished Generation Test")
    print("=" * 60)
    queries = [
        "OPC 53 grade cement for high-rise construction",
        "coarse aggregates for concrete mix design",
        "fly ash bricks for load bearing walls",
    ]
    for query in queries:
        print(f"\nQuery: {query}")
        print("-" * 50)
        result = recommend(query)
        print(f"Latency: {result['latency_seconds']}s")
        for i, std in enumerate(result["retrieved_standards"], 1):
            print(f"  [{i}] {std.get('standard_id')} — {std.get('title')}")
            print(f"       {std.get('rationale')}")
    print("\n✅ Done!")