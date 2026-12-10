# 📄 Document Intelligence RAG System

A production-grade Retrieval-Augmented Generation (RAG) pipeline that lets you upload PDF documents, ask natural-language questions, and receive grounded answers with page-level citations.

Built with **FastAPI**, **MongoDB Atlas Vector Search**, **Google Gemini Embeddings**, and **Groq LLM**, with a **Streamlit** chat interface on top.

---

## Table of Contents

- [Why RAG](#why-rag)
- [Architecture](#architecture)
- [Tech Stack](#tech-stack)
- [RAG Pipeline](#rag-pipeline)
- [Project Structure](#project-structure)
- [Setup & Installation](#setup--installation)
- [Running the Application](#running-the-application)
- [API Endpoints](#api-endpoints)
- [Experiments & Evaluation](#experiments--evaluation)
- [Key Design Decisions](#key-design-decisions)
- [Lessons Learned](#lessons-learned)

---

## Why RAG

| Approach | Best For | Limitation |
|---|---|---|
| **Fine-tuning** | Teaching a model a new style or domain vocabulary | Expensive, needs retraining when documents change |
| **Long context** | Dropping a few documents into the prompt | Token limits, cost grows linearly with context size |
| **RAG** | Answering questions over large, changing document collections | Needs a retrieval pipeline, answer quality depends on chunk quality |

RAG was the right fit here because the document corpus changes (new PDFs get uploaded), and we need traceable, page-cited answers without retraining any model.

---

## Architecture

```
┌────────────┐      POST /api/ingest       ┌──────────────────────────────┐
│  Streamlit  │ ──────────────────────────▶ │  FastAPI Backend             │
│  Frontend   │                             │                              │
│             │      POST /api/query        │  1. PDF Extraction (PyMuPDF) │
│  Chat UI    │ ──────────────────────────▶ │  2. Chunking (LangChain)     │
│  PDF Upload │ ◀────────────────────────── │  3. Embedding (Gemini)       │
└────────────┘      JSON response           │  4. Vector Store (MongoDB)   │
                                            │  5. Retrieval (Vector Search)│
                                            │  6. Generation (Groq LLM)   │
                                            └──────────┬───────────────────┘
                                                       │
                                                       ▼
                                            ┌──────────────────────┐
                                            │  MongoDB Atlas        │
                                            │  - document_chunks    │
                                            │  - vector_index       │
                                            │    (HNSW, cosine)     │
                                            └──────────────────────┘
```

---

## Tech Stack

| Layer | Technology |
|---|---|
| **API Server** | FastAPI + Uvicorn |
| **Frontend** | Streamlit |
| **PDF Parsing** | PyMuPDF (pymupdf) |
| **Chunking** | LangChain `RecursiveCharacterTextSplitter` |
| **Embeddings** | Google Gemini (`gemini-embedding-2`, 768 dimensions) |
| **Vector Database** | MongoDB Atlas Vector Search (HNSW, cosine similarity) |
| **LLM** | Groq (`gpt-oss-20b` via LangChain) |
| **Deduplication** | SHA-256 file hashing |
| **Language** | Python 3.11+ |

---

## RAG Pipeline

### 1. Ingest (`POST /api/ingest`)

```
PDF Upload → Validate → Save → SHA-256 Dedup Check → Extract Pages (PyMuPDF)
  → Chunk Text (Recursive Splitter) → Generate Embeddings (Gemini) → Store in MongoDB
```

- **PDF extraction**: PyMuPDF reads each page and returns structured `{page_number, text}` objects.
- **Chunking**: `RecursiveCharacterTextSplitter` with `chunk_size=500`, `chunk_overlap=50`, and separators `["\n\n", "\n", " ", ""]`. Each chunk retains its source page number and chunk index.
- **Embeddings**: Gemini `gemini-embedding-2` generates 768-dimensional vectors. The same model is used for both document chunks and queries to ensure the vector space is consistent.
- **Storage**: Each chunk is stored as a MongoDB document with its text, embedding vector, page number, document name, document hash, and timestamp. `UpdateOne` with upsert prevents duplicates.
- **Dedup**: Before processing, the file's SHA-256 hash is compared against existing records. Already-ingested documents are skipped.

### 2. Query (`POST /api/query`)

```
Question → Embed Query (Gemini) → Vector Search (MongoDB Atlas, top-k)
  → Build Context with [Page N] tags → LLM Prompt (Groq) → Cited Answer
```

- **Retrieval**: The question is embedded with the same Gemini model. MongoDB Atlas `$vectorSearch` runs approximate nearest-neighbor search (HNSW) with `numCandidates=100` and returns the top-k chunks ranked by cosine similarity.
- **Augmented Prompt**: Retrieved chunks are formatted as `[Page X]\n{chunk_text}` and injected into a prompt template that instructs the LLM to only use the provided context, cite page numbers, and refuse to answer if the information isn't present.
- **Generation**: Groq's `gpt-oss-20b` generates the final answer. Temperature is set to `0.3` for factual consistency.
- **Grounding rules**: The prompt explicitly tells the model to say "This information is not available in the document" when the context doesn't contain the answer, and to never invent page numbers.

---

## Project Structure

```
07_RAG/
├── app/
│   ├── main.py                      # FastAPI app entry point
│   ├── config.py                    # Environment variables & MongoDB URI
│   ├── llm.py                       # Groq LLM initialization
│   ├── api/
│   │   ├── ingestion.py             # POST /api/ingest – PDF upload & processing
│   │   └── query.py                 # POST /api/query – Question answering
│   ├── database/
│   │   └── mongodb.py               # MongoDB client & connection helpers
│   ├── models/
│   │   └── schemas.py               # Pydantic schemas
│   ├── services/
│   │   ├── pdf_service.py           # PyMuPDF page extraction
│   │   ├── chunking_service.py      # Recursive text splitting
│   │   ├── embedding_service.py     # Gemini embedding generation
│   │   ├── vector_store_service.py  # SHA-256 hashing & MongoDB upsert
│   │   ├── retrieval_service.py     # Atlas Vector Search queries
│   │   └── rag_service.py           # Prompt building & LLM answer generation
│   └── utils/
│       └── file_utils.py            # File handling utilities
├── evaluation/
│   ├── gold_questions.json          # 20-question gold evaluation set
│   ├── evaluate_answers.py          # End-to-end answer evaluation
│   ├── evaluate_retrieval.py        # Retrieval-only evaluation
│   └── evaluation_results.csv       # Generated evaluation results
├── experiments/
│   ├── chunking_experiment.py       # Chunk size/overlap comparison
│   ├── retrieval_experiment.py      # Hit rate across configurations
│   ├── plot_retrieval_results.py    # Matplotlib visualization
│   └── results/
│       ├── retrieval_results.csv    # Per-question retrieval data
│       └── retrieval_hit_rate.png   # Hit rate comparison chart
├── storage/uploads/                 # Uploaded PDFs (gitignored)
├── streamlit_app.py                 # Streamlit chat frontend
├── requirements.txt                 # Python dependencies
└── .env                             # API keys (gitignored)
```

---

## Setup & Installation

### Prerequisites

- Python 3.11+
- MongoDB Atlas cluster with Vector Search enabled
- Google Gemini API key
- Groq API key

### 1. Clone the repository

```bash
git clone https://github.com/DivyeshPotawde/Document-Intelligence-RAG.git
cd Document-Intelligence-RAG
```

### 2. Create a virtual environment

```bash
python -m venv .venv
source .venv/bin/activate        # Linux/Mac
.venv\Scripts\activate           # Windows
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root:

```env
GEMINI_API_KEY=your_gemini_api_key
GROQ_API_KEY=your_groq_api_key
MONGO_USERNAME=your_mongo_username
MONGO_PASSWORD=your_mongo_password
MONGO_CLUSTER_URL=your_cluster.mongodb.net
DATABASE_NAME=document_intelligence
```

### 5. Set up MongoDB Atlas Vector Search

Create a vector search index named `vector_index` on the `document_chunks` collection:

```json
{
  "fields": [
    {
      "type": "vector",
      "path": "embedding",
      "numDimensions": 768,
      "similarity": "cosine"
    }
  ]
}
```

---

## Running the Application

### Start the FastAPI backend

```bash
uvicorn app.main:app --reload
```

API will be available at `http://127.0.0.1:8000`. Interactive docs at `/docs`.

### Start the Streamlit frontend

```bash
streamlit run streamlit_app.py
```

Frontend will open at `http://localhost:8501`.

---

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/` | Health check message |
| `GET` | `/health` | Service health status |
| `POST` | `/api/ingest` | Upload and process a PDF document |
| `POST` | `/api/query` | Ask a question about ingested documents |

### Ingest a PDF

```bash
curl -X POST http://127.0.0.1:8000/api/ingest \
  -F "file=@document.pdf"
```

### Query documents

```bash
curl -X POST http://127.0.0.1:8000/api/query \
  -H "Content-Type: application/json" \
  -d '{"question": "What is TechFarm Nexus?", "top_k": 3}'
```

**Response:**

```json
{
  "answer": "TechFarm Nexus is a technology platform that uses IoT devices, AI algorithms and data analytics to help farmers...",
  "sources": [1, 5]
}
```

---

## Experiments & Evaluation

### Chunking Experiment

Compared three chunking configurations on the same PDF:

| Config | Chunk Size | Overlap | Total Chunks |
|---|---|---|---|
| A | 500 | 50 | Baseline |
| B | 800 | 100 | Fewer, larger chunks |
| C | 1000 | 150 | Fewest, largest chunks |

### Retrieval Hit Rate

Evaluated retrieval quality using 16 answerable questions from the gold set. A "hit" means at least one of the gold source pages appears in the top-3 retrieved chunks.

| Config | Chunk Size / Overlap | Hit Rate |
|---|---|---|
| A | 500 / 50 | 81.25% |
| B | 800 / 100 | 87.50% |
| C | 1000 / 150 | **93.75%** |

Larger chunks captured more context per chunk, improving retrieval. Config C missed only 1 out of 16 questions.

### Answer Evaluation

Evaluated the full RAG pipeline (retrieval + generation) on 20 gold questions:

- **Easy questions (7)**: Direct, single-page lookups — model answered most correctly with proper citations.
- **Hard questions (9)**: Multi-hop or cross-page reasoning — retrieval was the bottleneck; when the right pages were retrieved, the LLM answered well.
- **Unanswerable questions (4)**: All 4 were correctly refused with "This information is not available in the document." — **100% refusal accuracy**.

### Gold Question Set

The evaluation set (`evaluation/gold_questions.json`) contains 20 hand-written questions across three difficulty tiers, each with:
- Expected gold answer
- Source page numbers for retrieval validation
- Category label (easy / hard / unanswerable)

---

## Key Design Decisions

| Decision | Reasoning |
|---|---|
| **Recursive splitter over semantic splitting** | Simpler, deterministic, and performed well for structured PDF content. Semantic splitting adds complexity without clear gains on this document type. |
| **Same embedding model for docs and queries** | Required for cosine similarity to be meaningful. Using different models would place vectors in different spaces. |
| **MongoDB Atlas Vector Search over FAISS** | Persistent storage, no need to reload indexes on restart, metadata filtering built in, and Atlas handles HNSW indexing. |
| **SHA-256 deduplication** | Prevents re-ingesting the same document. Fast, reliable, and avoids wasting embedding API calls. |
| **Page-level metadata on every chunk** | Enables source citations in answers. The LLM prompt references `[Page X]` tags so the user can verify claims. |
| **Temperature 0.3** | Low enough for factual consistency, high enough to produce natural-sounding prose. |
| **Grounded prompt with refusal instruction** | Reduces hallucination. The model is told to say "I don't know" rather than guess, which the evaluation confirmed works. |

---

## Lessons Learned

1. **Chunking matters more than the LLM**: The biggest accuracy gains came from tuning chunk size, not from switching models. If the retrieval step doesn't surface the right context, even the best LLM can't answer correctly.

2. **PDF parsing is fragile**: Tables, headers, footers, and multi-column layouts produce noisy text. PyMuPDF handles most cases, but scanned PDFs would need an OCR layer (Tesseract or cloud OCR).

3. **Overlap prevents split answers**: A 50-token overlap ensures that sentences cut at a chunk boundary still appear in the neighboring chunk. Without overlap, some answers were literally split across two chunks and neither chunk was sufficient alone.

4. **Deduplication saves cost**: Without the SHA-256 check, re-uploading a document would generate embeddings again (which costs API calls and storage).

5. **Evaluation needs a gold set**: Without hand-written expected answers and source pages, there's no way to know if changes to chunking or prompts actually improved quality.

6. **Unanswerable questions test grounding**: Adding "I don't know" test cases was essential. A model that always generates an answer (even when the context doesn't support it) is unreliable. All 4 unanswerable questions were correctly refused.

---

## License

This project is for educational and portfolio purposes.

---

Built by [Divyesh Potawde](https://github.com/DivyeshPotawde)
