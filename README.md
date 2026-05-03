# 🏗️ BIS Standards Recommendation Engine

An AI-powered RAG system that instantly recommends relevant **Bureau of Indian Standards (BIS)** regulations for Building Materials based on a product description.

Built for the **BIS Standards Recommendation Engine Hackathon** — Track: AI / RAG.

---

## 🏆 Evaluation Results

| Metric | Score | Target | Status |
|---|---|---|---|
| Hit Rate @3 | 90% | >80% | ✅ |
| MRR @5 | 0.80 | >0.7 | ✅ |
| Avg Latency | 0.93s | <5s | ✅ 🚀 |
| Total (10 queries) | 2.34s | — | ⚡ |

---

## 🚀 Setup & Run

> **Prerequisites:** Python 3.9+, Git
> Get a free Groq API key at **[console.groq.com](https://console.groq.com)**

```bash
git clone https://github.com/avinashnaidu2131-gif/bis-standards-rag.git
cd bis-standards-rag
python -m venv venv
venv\Scripts\activate
python -m pip install -r requirements.txt
notepad .env
```

> Paste this into `.env`, save and close:
> ```
> GROQ_API_KEY=gsk_your_key_here
> CHROMA_DB_PATH=./chroma_db
> EMBEDDING_MODEL=all-MiniLM-L6-v2
> GROQ_MODEL=llama-3.3-70b-versatile
> TOP_K_RETRIEVE=10
> TOP_N_RESULTS=5
> ```

```bash
mkdir data\pdfs
copy C:\Users\%USERNAME%\Downloads\dataset.pdf data\pdfs\dataset.pdf(your dataset pdf location)
python src/ingest.py
python src/embed.py
python inference.py --input data/public_test_set.json --output data/results/team_results.json
python eval_script.py --results data/results/team_results.json
streamlit run app.py
```

---

## 📊 Expected Output

```
========================================
   BIS HACKATHON EVALUATION RESULTS
========================================
Total Queries Evaluated : 10
Hit Rate @3             : 90.00%    (Target: >80%)  ✅
MRR @5                  : 0.8000    (Target: >0.7)  ✅
Avg Latency             : 0.93 sec  (Target: <5s)   ✅
========================================
```

---

## 📁 Project Structure

```
bis-standards-rag/
├── src/
│   ├── config.py            # Central config — reads from .env
│   ├── ingest.py            # PDF parsing & chunking
│   ├── embed.py             # Embeddings + ChromaDB indexing
│   └── generate.py          # Groq LLM generation
├── data/
│   ├── pdfs/                # ← Place BIS SP 21 PDF here
│   ├── public_test_set.json # 10 sample queries
│   ├── sample_output.json   # Expected output format
│   └── results/             # Output goes here
├── chroma_db/               # Auto-created vector store
├── app.py                   # Streamlit web UI
├── inference.py             # ← Judge entry point
├── eval_script.py           # Organizer evaluation script
├── requirements.txt
├── .env.example
└── README.md
```

---

## 📋 Input / Output Format

### Input (`public_test_set.json`):
```json
[
  {
    "id": "PUB-01",
    "query": "We manufacture 33 Grade Ordinary Portland Cement. Which BIS standard applies?"
  }
]
```

### Output (`team_results.json`):
```json
[
  {
    "id": "PUB-01",
    "retrieved_standards": ["IS 269: 1989", "IS 8112: 1989", "IS 12269: 1987"],
    "latency_seconds": 0.91
  }
]
```

---

## 📊 Pipeline Overview

```
BIS SP 21 PDF (910 pages)
        │
        ▼
   ingest.py ──→ 1,018 chunks (500 words, 100 overlap)
        │         99% tagged with IS standard IDs
        ▼
   embed.py  ──→ ChromaDB vector store
                  (all-MiniLM-L6-v2, cosine similarity)
                        │
User Query ─────────────┤
                        ▼
               Top-10 chunks retrieved
               (deduplicated by standard ID)
                        │
                        ▼
              Groq llama-3.3-70b-versatile
                        │
                        ▼
           Top 3–5 BIS Standards + Rationale
           (5 parallel threads → 2.34s for 10 queries)
```

---

## 🔑 Environment Variables

| Variable | Default | Description |
|---|---|---|
| `GROQ_API_KEY` | — | **Required.** Free at [console.groq.com](https://console.groq.com) |
| `GROQ_MODEL` | `llama-3.3-70b-versatile` | Groq LLM model |
| `EMBEDDING_MODEL` | `all-MiniLM-L6-v2` | Local HuggingFace embedding model |
| `CHROMA_DB_PATH` | `./chroma_db` | Local ChromaDB path |
| `TOP_K_RETRIEVE` | `10` | Chunks retrieved before LLM reranking |
| `TOP_N_RESULTS` | `5` | Final standards returned |

---

## 📦 Dependencies

| Package | Purpose |
|---|---|
| `groq` | Groq API — llama-3.3-70b (free, fast) |
| `chromadb` | Local vector store |
| `sentence-transformers` | Local embeddings — no API key needed |
| `pdfplumber` | PDF text extraction |
| `pypdf` | PDF utilities |
| `python-dotenv` | Environment config |
| `tqdm` | Progress bars |
| `streamlit` | Web UI |

---

## ❓ Troubleshooting

| Error | Fix |
|---|---|
| `ModuleNotFoundError` | Run `venv\Scripts\activate` first |
| `GROQ_API_KEY is not set` | Check `.env` has key without quotes |
| `No PDFs found` | Place `dataset.pdf` in `data/pdfs/` folder |
| `Collection not found` | Run `python src/embed.py` first |
| `429 Rate limit` | Wait 60s or get new key at [console.groq.com](https://console.groq.com) |
| `torchvision warnings` | Safe to ignore — does not affect functionality |

---

## 🏗️ Architecture Decisions

**Why Groq?** Completely free, no GPU needed, sub-second inference. `llama-3.3-70b` delivers 90%+ Hit Rate at 0.93s avg latency.

**Why ChromaDB?** Local, zero setup, persistent. Index once, query forever.

**Why all-MiniLM-L6-v2?** Runs fully locally — no API key. ~90MB, fast, excellent for technical documents.

**Chunking:** 500-word chunks with 100-word overlap + IS standard ID auto-tagging (99% coverage).

**Speed:** 5 parallel threads reduce 10-query batch from ~60s to 2.34s total.

---

## 👥 Acknowledgements

- Dataset: BIS SP 21:2005 — Summaries of Indian Standards for Building Materials
- LLM: Groq (llama-3.3-70b-versatile) — [console.groq.com](https://console.groq.com)
- Embeddings: sentence-transformers (all-MiniLM-L6-v2)
- Vector Store: ChromaDB