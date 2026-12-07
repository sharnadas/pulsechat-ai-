# Models API (FastAPI + Uvicorn + Docker)

## Run with Docker Compose (recommended for development)

```bash
docker compose up --build
```

Then open:
- API Root: http://localhost:8000
- Swagger UI Docs: http://localhost:8000/docs
- Health Check: http://localhost:8000/health

## Run with Docker CLI

```bash
docker build -t models-fastapi .
docker run -d --name models-fastapi -p 8000:8000 models-fastapi
```
