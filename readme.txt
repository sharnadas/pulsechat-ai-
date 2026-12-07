Models API - Project Summary & Setup Guide
==========================================

1. What Was Done in This Project
--------------------------------
A. FastAPI + Uvicorn + Docker Setup
- app/main.py:
  - Created FastAPI app ("Models API") with GET / and GET /health endpoints.
  - Included Gemma router (gemma_router) from apps/gemma_api.py.
- requirements.txt:
  - Added fastapi>=0.115.0,<1.0.0 and uvicorn[standard]>=0.32.0,<1.0.0.
- Dockerfile:
  - Configured python:3.12-slim image, installed requirements.txt, copied ./app,
    exposed port 8000, and set CMD to run Uvicorn:
    uvicorn app.main:app --host 0.0.0.0 --port 8000
- docker-compose.yml:
  - Defined service "api" (container_name: models-fastapi) mapping port 8000:8000,
    mounting ./app:/app/app, and running Uvicorn with --reload for development.
- .dockerignore:
  - Ignored __pycache__/, *.py[cod], .venv/, venv/, .env, .git/, README.md, etc.
- README.md:
  - Added basic Docker Compose and Docker CLI run instructions.

B. Local Python Virtual Environment (.venv)
- Created .venv using python3 -m venv .venv.
- Installed fastapi and uvicorn[standard] into .venv from requirements.txt.

C. Fixes in apps/gemma_api.py and app/main.py
- Fixed syntax and indentation errors in apps/gemma_api.py:
  - Moved @router.post("/chat-gemma") and def chat(...) out of class ChatRequest.
  - Properly indented OutputToken, result, and return {"content": result} inside chat().
  - Fixed import: from transformers import AutoTokenizer, AutoModelForCausalLM.
  - Fixed parameter: return_dictionary=True -> return_dict=True.
  - Fixed decode slicing: OutputToken[0][InputToken["input_ids"].shape[1]:].
  - Fixed local model path using MODEL_PATH pointing to AIModel/gamma
    (instead of "/AIModel/gamma", which triggered a Hugging Face Hub download error).
- Fixed router import typo in app/main.py:
  - Changed gemma_routwe -> gemma_router.


2. How to Run
-------------
Option 1: Run with Docker Compose
  cd "/home/sharna/Models Api "
  docker compose up -d --build

  Useful Docker commands:
  - View logs:  docker compose logs -f
  - Stop app:   docker compose down

Option 2: Run Locally with .venv + Uvicorn
  cd "/home/sharna/Models Api "
  source .venv/bin/activate
  uvicorn app.main:app --reload

  Note: If Docker is already using port 8000, either run `docker compose down` first
  or start Uvicorn on another port:
  uvicorn app.main:app --reload --port 8001


3. Endpoints
------------
- GET  /           -> {"message": "FastAPI is running with Uvicorn inside Docker!"}
- GET  /health     -> {"status": "ok"}
- POST /chat-gemma -> {"prompt": "..."} -> {"content": "..."}
- Docs (Swagger):  http://localhost:8000/docs (or :8001/docs)
