PulseChat AI - Project Summary & Complete Setup Guide
======================================================

1. What Was Done in This Project
--------------------------------
A. FastAPI + Uvicorn + Docker Setup
- requirements.txt, Dockerfile, docker-compose.yml, .dockerignore:
  - Dockerized FastAPI service running Uvicorn on port 8000.
  - Added .venv local virtual environment setup.

B. Multi-Model AI Gateway (Idea 1)
- core/config.py:
  - Mapped local model paths ("gemma" -> AIModel/gamma, "llama" -> AIModel/llama).
  - Configured DEFAULT_MAX_NEW_TOKENS, DEFAULT_TEMPERATURE, and optional MODELS_API_KEY.
- schemas/chat.py:
  - Added ChatRequest, GatewayChatRequest, and ChatResponse schemas.
- utility/utilities.py:
  - Added verify_api_key(), lazy-loaded _MODEL_CACHE, _prepare_inputs(),
    generate_reply(), stream_reply() (real-time token streaming), and handle_chat().
- apps/gemma_api.py & apps/llama_api.py:
  - Added /chat-gemma and /chat-llama endpoints.

C. Local Vector RAG Assistant (Idea 2)
- schemas/rag.py:
  - Added UploadResponse, UrlUploadRequest, RagAskRequest, SourceChunk, RagAskResponse.
- utility/rag_utils.py:
  - Added PDF/TXT/MD text extraction, Website URL scraping (extract_text_from_url),
    text chunking, SentenceTransformer embeddings ("all-MiniLM-L6-v2"),
    local JSON vector store (data/rag_store.json), and NumPy Cosine Similarity search.
- apps/rag_api.py:
  - Added POST /rag/upload, POST /rag/add-url, and POST /rag/ask.

D. Main App, CORS & Glassmorphism Web UI
- app/main.py:
  - Enabled CORSMiddleware so external project UIs can call this API.
  - Registered gemma_router, llama_router, and rag_router.
  - Added GET /, GET /health, GET /models, POST /v1/chat/completions.
  - Built a Glassmorphism AI/CSE themed Web UI at GET /chat with Direct LLM
    streaming chat, PDF/TXT/MD upload, Website URL indexing, and RAG source cards.

E. Git & GitHub Setup
- .gitignore:
  - Excluded .venv/, AIModel/ (large model weights), data/, __pycache__/, and .env files.


2. How to Run Locally (.venv + Uvicorn)
--------------------------------------
  cd "/home/sharna/Models Api "
  source .venv/bin/activate
  uvicorn app.main:app --reload --port 8001

  Open in browser:
  - Web UI:       http://localhost:8001/chat
  - Swagger Docs: http://localhost:8001/docs


3. How to Run with Docker Compose
---------------------------------
  cd "/home/sharna/Models Api "
  docker compose up -d --build

  - View logs:  docker compose logs -f
  - Stop app:   docker compose down


4. GitHub Push Commands
-----------------------
  git add README.md readme.txt
  git commit -m "Update README.md and readme.txt with full project guide"
  git push -u origin main
