# 🏗️ BIS Standards Recommendation Engine

An AI-powered RAG (Retrieval Augmented Generation) system that instantly recommends relevant **Bureau of Indian Standards (BIS)** regulations for Building Materials based on a product description.

Built for the **BIS Standards Recommendation Engine Hackathon** — Track: AI / RAG.

---

## 🏆 Evaluation Results

| Metric | Our Score | Target | Status |
|---|---|---|---|
| Hit Rate @3 | 90% | >80% | ✅ |
| MRR @5 | 0.80 | >0.7 | ✅ |
| Avg Latency | 0.93s | <5s | ✅ 🚀 |
| Total (10 queries) | 2.34s | — | ⚡ |

---

## 📁 Project Structure

```
bis_rag/
├── src/
│   ├── config.py            # Central config — reads from .env
│   ├── ingest.py            # Step 1: PDF parsing & chunking
│   ├── embed.py             # Step 2: Embeddings + ChromaDB indexing
│   └── generate.py          # Step 3: Groq LLM generation
├── data/
│   ├── pdfs/                # ← Place BIS SP 21 PDF here
│   ├── public_test_set.json # 10 sample queries from organizers
│   ├── sample_output.json   # Expected output format
│   └── results/             # Your output goes here
├── chroma_db/               # Auto-created vector store (after embed.py)
├── app.py                   # Streamlit web UI
├── inference.py             # ← Judge entry point
├── eval_script.py           # Organizer evaluation script
├── requirements.txt         # All dependencies
├── .env.example             # Environment variable template
└── README.md
```

---

## ⚙️ Setup — Step by Step

### Step 1 — Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/bis-standards-rag.git
cd bis-standards-rag
```

### Step 2 — Create and activate a virtual environment

```bash
# Create virtual environment
python -m venv venv

# Activate — Mac/Linux:
source venv/bin/activate

# Activate — Windows:
venv\Scripts\activate
```

> You should see `(venv)` at the start of your terminal prompt.

### Step 3 — Install all dependencies

```bash
python -m pip install -r requirements.txt
```

> This will take 3–5 minutes as it downloads `sentence-transformers` (~90MB) and other packages.

### Step 4 — Get a free Groq API key

1. Go to **[console.groq.com](https://console.groq.com)**
2. Sign up / log in with Google
3. Click **API Keys** → **Create API Key**
4. Copy the key — it starts with `gsk_...`

### Step 5 — Set up your environment file

```bash
# Copy the template
cp .env.example .env

# Open .env and add your Groq key
# On Windows:
notepad .env

# On Mac/Linux:
nano .env
```

Your `.env` file should look like this:
```
GROQ_API_KEY=gsk_your_actual_key_here

CHROMA_DB_PATH=./chroma_db
EMBEDDING_MODEL=all-MiniLM-L6-v2
GROQ_MODEL=llama-3.3-70b-versatile
TOP_K_RETRIEVE=10
TOP_N_RESULTS=5
```

> ⚠️ Never commit your `.env` file — it's already in `.gitignore`

### Step 6 — Add the BIS SP 21 dataset PDF

Place your `dataset.pdf` (BIS SP 21 — Summaries of Indian Standards for Building Materials) inside the `data/pdfs/` folder:

```
data/
└── pdfs/
    └── dataset.pdf    ← place it here
```

### Step 7 — Ingest and chunk the PDF

```bash
python src/ingest.py
```

Expected output:
```
[+] Found 1 PDF(s) in './data/pdfs'
    dataset.pdf: 910 pages extracted
[+] Total chunks created : 1018
[+] Chunks with IS ID    : 1008 (99%)
[+] Saved 1018 chunks → ./data/chunks.json
✅ Ingestion complete!
```

### Step 8 — Embed chunks into ChromaDB

```bash
python src/embed.py
```

Expected output:
```
[+] Loaded 1018 chunks
[+] Loading embedding model 'all-MiniLM-L6-v2' (downloads ~90MB on first run)...
[+] Created collection 'bis_standards'
Inserting batches: 100%|████████| 16/16
[+] Collection size: 1018 chunks indexed
[+] Running test query: 'cement specification grade'
    [1] Standard : IS 12269 : 1987  ← should see relevant standards here
✅ Embedding complete!
```

> ⏱️ This takes 2–3 minutes on first run (model download + embedding). Subsequent runs are instant.

---

## 🚀 Running Inference (Judge Entry Point)

This is the main command judges will run:

```bash
python inference.py --input data/public_test_set.json --output data/results/team_results.json
```

Expected output:
```
[+] Found 10 queries — running in parallel
  ✓ PUB-01 | 5 standards | 0.91s
  ✓ PUB-02 | 5 standards | 0.88s
  ...
✅ Done! Processed 10 queries in 2.34s
   Avg latency per query : 0.93s
   Output saved to       : data/results/team_results.json
```

### Input format (`public_test_set.json`):
```json
[
  {
    "id": "PUB-01",
    "query": "We manufacture 33 Grade Ordinary Portland Cement. Which BIS standard applies?"
  }
]
```

### Output format (`team_results.json`):
```json
[
  {
    "id": "PUB-01",
    "query": "We manufacture 33 Grade Ordinary Portland Cement...",
    "expected_standards": ["IS 269: 1989"],
    "retrieved_standards": ["IS 269: 1989", "IS 8112: 1989", "IS 12269: 1987", "IS 455: 1989", "IS 1489 (Part 1): 1991"],
    "latency_seconds": 0.91
  }
]
```

---

## 📊 Running the Evaluation Script

```bash
python eval_script.py --results data/results/team_results.json
```

Expected output:
```
========================================
   BIS HACKATHON EVALUATION RESULTS
========================================
Total Queries Evaluated : 10
Hit Rate @3             : 90.00%    (Target: >80%)
MRR @5                  : 0.8000    (Target: >0.7)
Avg Latency             : 0.93 sec  (Target: <5 seconds)
========================================
```

---

## 🌐 Running the Web UI (Streamlit)

```bash
python -m pip install streamlit   # if not already installed
streamlit run app.py
```

Then open **[http://localhost:8501](http://localhost:8501)** in your browser.

Features:
- 🔍 Enter any product description and get instant BIS standard recommendations
- 💡 "Try an example" button with 6 pre-loaded queries
- 📊 Live metrics dashboard
- ⬇️ Download results as JSON
- 🎚️ Slider to choose 3–5 standards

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
                  (all-MiniLM-L6-v2 embeddings, cosine similarity)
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
           (parallel: 5 queries simultaneously)
```

---

## 🔑 Environment Variables

| Variable | Default | Description |
|---|---|---|
| `GROQ_API_KEY` | — | **Required.** Free at [console.groq.com](https://console.groq.com) |
| `GROQ_MODEL` | `llama-3.3-70b-versatile` | Groq model |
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

## 🏗️ Architecture Decisions

**Why Groq?**
Completely free with generous limits. `llama-3.3-70b` delivers high accuracy (90%+ Hit Rate) with sub-second inference — avg 0.93s per query.

**Why ChromaDB?**
Local, zero setup, persistent. Index once, query forever. Native sentence-transformer integration with cosine similarity.

**Why all-MiniLM-L6-v2?**
Runs fully locally — no API key needed. Fast and lightweight (~90MB). Excellent semantic similarity for technical/regulatory documents.

**Chunking strategy:**
500-word chunks with 100-word overlap preserves context at boundaries. IS standard ID auto-detection via regex achieves 99% coverage across 910 pages.

**Speed optimization:**
Parallel query processing with 5 concurrent threads reduces 10-query batch from ~60s sequential to 2.34s total.

---

## ❓ Troubleshooting

**`ModuleNotFoundError`** — Make sure your venv is activated: `venv\Scripts\activate` (Windows) or `source venv/bin/activate` (Mac/Linux)

**`GROQ_API_KEY is not set`** — Check your `.env` file has the key without quotes: `GROQ_API_KEY=gsk_...`

**`No PDFs found`** — Make sure `dataset.pdf` is inside `data/pdfs/` folder

**`Collection not found`** — Run `python src/embed.py` before `inference.py`

**Rate limit (429)** — You've hit Groq's free tier limit. Wait 60s or create a new API key at [console.groq.com](https://console.groq.com)

---

## 👥 Team & Acknowledgements

- Dataset: BIS SP 21:2005 — Summaries of Indian Standards for Building Materials
- LLM: Groq (llama-3.3-70b-versatile)
- Embeddings: sentence-transformers (all-MiniLM-L6-v2)
- Vector Store: ChromaDB