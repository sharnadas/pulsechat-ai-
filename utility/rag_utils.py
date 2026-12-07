import io
import json
from pathlib import Path

import numpy as np
from fastapi import HTTPException, status

from core.config import BASE_DIR

# ভেক্টর ও টেক্সট Chunk ডিস্কে সেভ করে রাখার ফাইল
RAG_STORE_PATH = BASE_DIR / "data" / "rag_store.json"

# Embedding মডেল মেমরিতে ক্যাশ করে রাখার ভেরিয়েবল
_EMBEDDER = None


def get_embedder():
    """SentenceTransformer এম্বেডিং মডেল লোড ও ক্যাশ করে (টেক্সট -> ভেক্টর)।"""
    global _EMBEDDER
    if _EMBEDDER is None:
        from sentence_transformers import SentenceTransformer

        # হালকা ও দ্রুত কাজ করা জনপ্রিয় এম্বেডিং মডেল (384-dimensional vector দেয়)
        _EMBEDDER = SentenceTransformer("all-MiniLM-L6-v2")
    return _EMBEDDER


def extract_text_from_bytes(filename: str, content: bytes) -> str:
    """আপলোড করা .pdf, .txt বা .md ফাইল থেকে টেক্সট বের করে।"""
    ext = Path(filename).suffix.lower()

    if ext in {".txt", ".md"}:
        return content.decode("utf-8", errors="ignore")

    if ext == ".pdf":
        from pypdf import PdfReader

        reader = PdfReader(io.BytesIO(content))
        pages = [page.extract_text() or "" for page in reader.pages]
        return "\n".join(pages)

    raise HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail="Only .pdf, .txt, and .md files are supported.",
    )


def chunk_text(text: str, chunk_size: int = 500, overlap: int = 80) -> list[str]:
    """বড় টেক্সটকে ছোট ছোট টুকরো (Chunk)-এ ভাগ করে, যেন প্রসঙ্গ হারিয়ে না যায়।"""
    cleaned = " ".join(text.split())
    if not cleaned:
        return []

    chunks: list[str] = []
    start = 0
    step = max(1, chunk_size - overlap)
    while start < len(cleaned):
        piece = cleaned[start : start + chunk_size].strip()
        if piece:
            chunks.append(piece)
        start += step
    return chunks


def _load_store() -> list[dict]:
    """ডিস্ক থেকে আগের সেভ করা Chunk ও ভেক্টর লোড করে।"""
    if not RAG_STORE_PATH.exists():
        return []
    return json.loads(RAG_STORE_PATH.read_text(encoding="utf-8"))


def _save_store(items: list[dict]) -> None:
    """Chunk ও তার ভেক্টরগুলো JSON ফাইলে সেভ করে।"""
    RAG_STORE_PATH.parent.mkdir(parents=True, exist_ok=True)
    RAG_STORE_PATH.write_text(json.dumps(items, ensure_ascii=False), encoding="utf-8")


def add_document_chunks(filename: str, chunks: list[str]) -> int:
    """প্রতিটি Chunk-কে ভেক্টরে রূপান্তর করে স্টোরে সেভ করে এবং মোট সংখ্যা রিটার্ন করে।"""
    if not chunks:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No readable text found in the uploaded file.",
        )

    embedder = get_embedder()
    vectors = embedder.encode(chunks, normalize_embeddings=True)

    store = _load_store()
    for chunk, vec in zip(chunks, vectors):
        store.append(
            {
                "source": filename,
                "text": chunk,
                "vector": vec.tolist(),
            }
        )
    _save_store(store)
    return len(store)


def search_similar_chunks(question: str, top_k: int = 3) -> list[dict]:
    """প্রশ্নকে ভেক্টরে রূপান্তর করে Cosine Similarity (Dot Product) দিয়ে সেরা Chunk খুঁজে বের করে।"""
    store = _load_store()
    if not store:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No documents uploaded yet. Please upload a file via /rag/upload first.",
        )

    embedder = get_embedder()
    # ভেক্টরগুলো আগে থেকেই normalized থাকায় Dot Product-ই Cosine Similarity দেয়
    q_vec = embedder.encode([question], normalize_embeddings=True)[0]
    matrix = np.array([item["vector"] for item in store], dtype=np.float32)
    scores = matrix @ q_vec

    top_indices = np.argsort(scores)[::-1][:top_k]
    return [
        {
            "source": store[idx]["source"],
            "text": store[idx]["text"],
            "score": float(scores[idx]),
        }
        for idx in top_indices
    ]
def extract_text_from_url(url: str) -> str:
    """যেকোনো ওয়েবসাইটের URL থেকে HTML এনে শুধু পরিষ্কার টেক্সট বের করে।"""
    import httpx
    from bs4 import BeautifulSoup

    try:
        res = httpx.get(url, timeout=15.0, follow_redirects=True)
        res.raise_for_status()
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Could not fetch URL: {e}",
        )

    soup = BeautifulSoup(res.text, "html.parser")
    for tag in soup(["script", "style", "noscript"]):
        tag.decompose()
    return soup.get_text(separator=" ", strip=True)