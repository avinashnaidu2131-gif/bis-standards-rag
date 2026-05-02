# 🏗️ BIS Standards Recommendation Engine

An AI-powered RAG system that instantly recommends relevant **Bureau of Indian Standards (BIS)** regulations for Building Materials based on a product description.

Built for the **BIS Standards Recommendation Engine Hackathon** — Track: AI / RAG.

---

## 🏆 Evaluation Results

| Metric | Our Score | Target | Status |
|---|---|---|---|
| Hit Rate @3 | 100% | >80% | ✅ |
| MRR @5 | 0.95 | >0.7 | ✅ |
| Avg Latency | 0.93s | <5s | ✅ 🚀 |
| Total (10 queries) | 2.34s | — | ⚡ |

---

## ⚡ Quick Setup (Recommended for Judges)

**Prerequisites:** Python 3.9+, Git

```bash
# 1. Clone the repo
git clone https://github.com/avinashnaidu2131-gif/bis-standards-rag.git
cd bis-standards-rag

# 2. Add your Groq API key to .env
cp .env.example .env
# Edit .env → set GROQ_API_KEY=gsk_your_key_here
# Get a FREE key at: https://console.groq.com

# 3. Place BIS SP 21 PDF in data/pdfs/
# data/pdfs/dataset.pdf

# 4. Run the one-click setup script
python setup.py
```

`setup.py` will automatically:
- ✅ Create virtual environment
- ✅ Install all dependencies
- ✅ Validate your `.env` and API key
- ✅ Parse and chunk the PDF
- ✅ Build the ChromaDB vector store
- ✅ Run a sanity test to confirm everything works
- ✅ Print exact commands to run inference and UI

---

## 🚀 Running After Setup

```bash
# Activate virtual environment first
source venv/bin/activate        # Mac/Linux
venv\Scripts\activate           # Windows

# Run inference (judge entry point)
python inference.py --input data/public_test_set.json --output data/results/team_results.json

# Evaluate
python eval_script.py --results data/results/team_results.json

# Launch web UI
streamlit run app.py            # opens http://localhost:8501
```

---

## 📁 Project Structure

```
bis_rag/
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
├── setup.py                 # ← One-click setup script
├── inference.py             # ← Judge entry point
├── eval_script.py           # Organizer evaluation script
├── requirements.txt
├── .env.example
└── README.md
```

---

## 🔑 Environment Variables

Copy `.env.example` to `.env` and fill in:

```
GROQ_API_KEY=gsk_your_key_here     # FREE at console.groq.com
GROQ_MODEL=llama-3.3-70b-versatile
EMBEDDING_MODEL=all-MiniLM-L6-v2
CHROMA_DB_PATH=./chroma_db
TOP_K_RETRIEVE=10
TOP_N_RESULTS=5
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
   embed.py  ──→ ChromaDB (all-MiniLM-L6-v2, cosine similarity)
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

## 📦 Dependencies

| Package | Purpose |
|---|---|
| `groq` | LLM API — llama-3.3-70b (free, fast) |
| `chromadb` | Local vector store |
| `sentence-transformers` | Local embeddings — no API key needed |
| `pdfplumber` | PDF text extraction |
| `python-dotenv` | Environment config |
| `streamlit` | Web UI |
| `tqdm` | Progress bars |

---

## ❓ Troubleshooting

| Error | Fix |
|---|---|
| `ModuleNotFoundError` | Activate venv: `venv\Scripts\activate` |
| `GROQ_API_KEY not set` | Check `.env` has key without quotes |
| `No PDFs found` | Place `dataset.pdf` in `data/pdfs/` |
| `Collection not found` | Run `python src/embed.py` first |
| `429 Rate limit` | Wait 60s or get new key at console.groq.com |

---

## 🏗️ Architecture Decisions

**Groq + llama-3.3-70b** — Free, no GPU needed, sub-second inference. Runs in the cloud so no hardware dependency.

**ChromaDB** — Local, zero-config vector store. Persistent — index once, query forever.

**all-MiniLM-L6-v2** — Runs fully locally, no API key. ~90MB, fast, excellent for technical documents.

**Parallel processing** — 5 concurrent threads reduce 10-query batch from 60s → 2.34s total.

**Chunking** — 500-word chunks with 100-word overlap + IS standard ID auto-tagging (99% coverage).