from fastapi import APIRouter, Depends, File, UploadFile

from schemas.rag import RagAskRequest, RagAskResponse, SourceChunk, UploadResponse, UrlUploadRequest
from utility.rag_utils import (
    add_document_chunks,
    chunk_text,
    extract_text_from_bytes,
    extract_text_from_url,
    search_similar_chunks,
)
from utility.utilities import generate_reply, verify_api_key

# RAG (Document Q&A) ফিচারের জন্য আলাদা রাউটার
router = APIRouter(prefix="/rag", tags=["RAG"], dependencies=[Depends(verify_api_key)])


@router.post("/upload", response_model=UploadResponse)
async def upload_document(file: UploadFile = File(...)):
    """PDF, TXT বা MD ফাইল আপলোড করে Chunk ও Vector বানিয়ে সেভ করে।"""
    raw_bytes = await file.read()
    text = extract_text_from_bytes(file.filename or "document.txt", raw_bytes)
    chunks = chunk_text(text)
    total = add_document_chunks(file.filename or "document.txt", chunks)

    return UploadResponse(
        filename=file.filename or "document.txt",
        chunks_added=len(chunks),
        total_chunks=total,
        message="Document processed and indexed successfully.",
    )


@router.post("/ask", response_model=RagAskResponse)
def ask_document(request: RagAskRequest):
    """ভেক্টর সার্চ করে ডকুমেন্টের প্রাসঙ্গিক অংশ খুঁজে Gemma দিয়ে উত্তর তৈরি করে।"""
    matches = search_similar_chunks(request.question, top_k=request.top_k)

    # খুঁজে পাওয়া Chunk-গুলোকে Context হিসেবে সাজানো হচ্ছে
    context_text = "\n\n".join(
        f"[{i + 1}] ({m['source']}): {m['text']}" for i, m in enumerate(matches)
    )

    system_prompt = (
        "You are a helpful document assistant. Answer the user's question using ONLY "
        "the provided context. If the answer is not in the context, say you do not know."
    )
    rag_prompt = f"Context:\n{context_text}\n\nQuestion:\n{request.question}"

    answer = generate_reply(
        model_name="gemma",
        prompt=rag_prompt,
        system_prompt=system_prompt,
        max_new_tokens=request.max_new_tokens,
        temperature=request.temperature,
    )

    return RagAskResponse(
        question=request.question,
        answer=answer,
        sources=[SourceChunk(**m) for m in matches],
    )
@router.post("/add-url", response_model=UploadResponse)
def add_url(request: UrlUploadRequest):
    """ওয়েবসাইটের URL পড়ে Chunk ও Vector বানিয়ে সেভ করে।"""
    text = extract_text_from_url(request.url)
    chunks = chunk_text(text)
    total = add_document_chunks(request.url, chunks)

    return UploadResponse(
        filename=request.url,
        chunks_added=len(chunks),
        total_chunks=total,
        message="Website content indexed successfully.",
    )