"""
ingest.py — Parse BIS SP 21 PDFs and split into smart chunks.

Strategy:
  - Extract text page by page using pdfplumber
  - Detect standard boundaries using IS/BIS number patterns
  - Split into overlapping word-level chunks for dense retrieval
  - Save chunks as JSON for the embedding step

Run:
    python src/ingest.py
"""

import os
import re
import json
from pathlib import Path

import pdfplumber
from tqdm import tqdm

import sys
sys.path.insert(0, str(Path(__file__).parent))
from config import PDF_DIR, DATA_DIR, CHUNK_SIZE, CHUNK_OVERLAP


# ── Regex to detect IS standard numbers ──────────────────────────────────────
# Handles: "IS 269", "IS: 269", "IS : 383", "IS 383:2016", "IS/IEC 60335"
IS_PATTERN = re.compile(
    r'\bIS\s*[:/]?\s*(\d{2,5}(?:\s*[:\-]\s*\d{2,4})?)',
    re.IGNORECASE
)

# Matches a standard section header line like "IS 269 CEMENT" or "1. IS 383"
HEADER_PATTERN = re.compile(
    r'(?:^|\n)\s*(?:\d+\.\s*)?IS\s*[:/]?\s*\d{2,5}',
    re.IGNORECASE | re.MULTILINE
)


def extract_text_from_pdf(pdf_path: str) -> list[dict]:
    """Extract text from every page. Returns [{page_num, text}]."""
    pages = []
    try:
        with pdfplumber.open(pdf_path) as pdf:
            for i, page in enumerate(pdf.pages):
                text = page.extract_text()
                if text and text.strip():
                    pages.append({
                        "page_num": i + 1,
                        "text": text.strip()
                    })
    except Exception as e:
        print(f"  [!] Error reading {pdf_path}: {e}")
    return pages


def detect_standard_id(text: str) -> str | None:
    """
    Find the primary IS standard number in a block of text.
    Prefers matches that look like section headers (start of line).
    """
    # Try header match first (more reliable)
    header = HEADER_PATTERN.search(text)
    if header:
        m = IS_PATTERN.search(header.group())
        if m:
            return f"IS {m.group(1).strip()}"

    # Fall back to first occurrence anywhere
    m = IS_PATTERN.search(text)
    if m:
        return f"IS {m.group(1).strip()}"

    return None


def chunk_text(text: str, chunk_size: int, overlap: int) -> list[str]:
    """
    Split text into overlapping word-level chunks.
    chunk_size = words per chunk, overlap = shared words between chunks.
    """
    words = text.split()
    chunks = []
    start = 0
    while start < len(words):
        end = min(start + chunk_size, len(words))
        chunks.append(" ".join(words[start:end]))
        if end == len(words):
            break
        start += chunk_size - overlap
    return chunks


def ingest_pdfs(pdf_dir: str = PDF_DIR, data_dir: str = DATA_DIR) -> list[dict]:
    """
    Main ingestion pipeline:
      1. Find all PDFs in pdf_dir
      2. Extract text page by page
      3. Chunk each page's text
      4. Tag each chunk with detected IS standard ID
      5. Return list of chunk dicts
    """
    pdf_files = list(Path(pdf_dir).glob("*.pdf"))
    if not pdf_files:
        print(f"[!] No PDFs found in '{pdf_dir}'. Add your BIS SP 21 PDFs there.")
        return []

    print(f"[+] Found {len(pdf_files)} PDF(s) in '{pdf_dir}'")
    all_chunks = []
    chunk_id = 0
    current_standard = "UNKNOWN"   # carry forward last known standard ID

    for pdf_path in tqdm(pdf_files, desc="Processing PDFs"):
        pdf_name = pdf_path.stem
        pages = extract_text_from_pdf(str(pdf_path))
        print(f"    {pdf_path.name}: {len(pages)} pages extracted")

        for page in pages:
            page_text = page["text"]
            page_num  = page["page_num"]

            # Detect standard ID — carry forward if not found on this page
            detected = detect_standard_id(page_text)
            if detected:
                current_standard = detected

            text_chunks = chunk_text(page_text, CHUNK_SIZE, CHUNK_OVERLAP)

            for chunk_content in text_chunks:
                # Re-check each chunk individually too
                chunk_std = detect_standard_id(chunk_content) or current_standard
                all_chunks.append({
                    "id":          f"chunk_{chunk_id:05d}",
                    "source_pdf":  pdf_name,
                    "page_num":    page_num,
                    "standard_id": chunk_std,
                    "text":        chunk_content,
                })
                chunk_id += 1

    # Summary of standard coverage
    known = [c for c in all_chunks if c["standard_id"] != "UNKNOWN"]
    print(f"\n[+] Total chunks created : {len(all_chunks)}")
    print(f"[+] Chunks with IS ID    : {len(known)} ({100*len(known)//len(all_chunks)}%)")

    return all_chunks


def save_chunks(chunks: list[dict], data_dir: str = DATA_DIR):
    """Save chunks to data/chunks.json for the embedding step."""
    os.makedirs(data_dir, exist_ok=True)
    out_path = os.path.join(data_dir, "chunks.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(chunks, f, ensure_ascii=False, indent=2)
    print(f"[+] Saved {len(chunks)} chunks → {out_path}")
    return out_path


def print_sample(chunks: list[dict], n: int = 3):
    """Print sample chunks for verification."""
    print(f"\n--- Sample chunks (first {n} with IS ID) ---")
    shown = 0
    for chunk in chunks:
        if chunk["standard_id"] != "UNKNOWN":
            print(f"\nID          : {chunk['id']}")
            print(f"Standard ID : {chunk['standard_id']}")
            print(f"Page        : {chunk['page_num']}")
            print(f"Text preview: {chunk['text'][:200]}...")
            print("-" * 60)
            shown += 1
            if shown >= n:
                break


if __name__ == "__main__":
    print("=" * 60)
    print("  BIS RAG — Step 2: PDF Ingestion & Chunking")
    print("=" * 60)

    chunks = ingest_pdfs()

    if chunks:
        save_chunks(chunks)
        print_sample(chunks)
        print(f"\n✅ Ingestion complete! Run 'python src/embed.py' next.")
    else:
        print("\n❌ No chunks created. Check that your PDFs are in data/pdfs/")