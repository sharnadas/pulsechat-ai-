from fastapi import APIRouter, Depends

from schemas.chat import ChatRequest, ChatResponse
from utility.utilities import handle_chat, verify_api_key

# Gemma মডেলের জন্য আলাদা রাউটার
router = APIRouter(tags=["Gemma"], dependencies=[Depends(verify_api_key)])


@router.post("/chat-gemma", response_model=ChatResponse)
def chat_gemma(request: ChatRequest):
    """লোকাল Gemma মডেল দিয়ে চ্যাট করে (Streaming ও Non-streaming দুটোই সাপোর্ট করে)।"""
    return handle_chat("gemma", request)
