# PulseChat AI — Real-Time Local LLM & Vector RAG Assistant

A FastAPI + Uvicorn powered **Multi-Model AI Gateway** and **Vector RAG (Retrieval-Augmented Generation)** assistant running local **Gemma / Llama** models, featuring a **Glassmorphism AI/CSE Web UI**, real-time token streaming, PDF/TXT/MD upload, and Website URL indexing.

---

## Key Features

- **Multi-Model Gateway:** Unified `POST /v1/chat/completions` plus dedicated `/chat-gemma` and `/chat-llama` routes.
- **Real-Time Token Streaming:** Live response streaming via `TextIteratorStreamer` and `StreamingResponse`.
- **Vector RAG (Document & URL Q&A):**
  - Upload `.pdf`, `.txt`, or `.md` files (`POST /rag/upload`).
  - Fetch & index any website URL (`POST /rag/add-url`).
  - Semantic search using `SentenceTransformer` (`all-MiniLM-L6-v2`) + NumPy Cosine Similarity (`POST /rag/ask`) with source citations and similarity scores.
- **Glassmorphism AI/CSE Web UI (`/chat`):** Animated neural/aurora background, mode switcher (`Direct LLM` / `RAG Vector`), file & URL uploader, and starter prompts.
- **CORS & Optional API Key Security:** Configured `CORSMiddleware` for connecting external project UIs/DB backends and optional `MODELS_API_KEY` (`X-API-Key` header).
- **Docker & Local `.venv` Ready:** Run either with Docker Compose or locally via Python `.venv`.

---

## Project Structure

```text
.
├── app/
│   └── main.py              # FastAPI app, CORS, /v1/chat/completions, /models, /chat UI
├── apps/
│   ├── gemma_api.py         # /chat-gemma router
│   ├── llama_api.py         # /chat-llama router
│   └── rag_api.py           # /rag/upload, /rag/add-url, /rag/ask router
├── core/
│   └── config.py            # Model paths, generation defaults, optional API_KEY
├── schemas/
│   ├── chat.py              # ChatRequest, GatewayChatRequest, ChatResponse
│   └── rag.py               # UploadResponse, UrlUploadRequest, RagAskRequest, RagAskResponse
├── utility/
│   ├── utilities.py         # Lazy model loader/cache, prompt template, streaming & generation
│   └── rag_utils.py         # PDF/TXT/MD/URL extraction, chunking, embeddings & cosine search
├── AIModel/                 # Local model weights (ignored in git)
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── .dockerignore
└── .gitignore
```

---

## Quick Start (Local `.venv`)

1. **Create & activate virtual environment:**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   pip install torch transformers python-multipart pypdf sentence-transformers httpx beautifulsoup4 numpy
   ```

3. **Place your local model:**
   Put your Gemma model files inside `AIModel/gamma/` (and optionally Llama inside `AIModel/llama/`).

4. **Run the server:**
   ```bash
   uvicorn app.main:app --reload --port 8001
   ```

5. **Open in browser:**
   - **Web Chat & RAG UI:** http://localhost:8001/chat
   - **Swagger API Docs:** http://localhost:8001/docs

---

## Run with Docker Compose

```bash
docker compose up -d --build
```
- View logs: `docker compose logs -f`
- Stop container: `docker compose down`

*(Note: If Docker is running on port `8000`, either stop it with `docker compose down` or run local Uvicorn on `--port 8001`.)*

---

## API Endpoints

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/chat` | Glassmorphism Web Chat & RAG UI |
| `GET` | `/docs` | Interactive Swagger UI |
| `GET` | `/health` | Health check (`{"status": "ok"}`) |
| `GET` | `/models` | List configured local models & availability |
| `POST` | `/v1/chat/completions` | Unified chat endpoint (`gemma` / `llama`, streaming supported) |
| `POST` | `/chat-gemma` | Direct Gemma chat endpoint |
| `POST` | `/chat-llama` | Direct Llama chat endpoint |
| `POST` | `/rag/upload` | Upload `.pdf`, `.txt`, or `.md` for vector indexing |
| `POST` | `/rag/add-url` | Fetch & index text from a website URL |
| `POST` | `/rag/ask` | Ask questions against indexed documents/URLs |
