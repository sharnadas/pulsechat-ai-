from fastapi import APIRouter, Depends

from schemas.chat import ChatRequest, ChatResponse
from utility.utilities import handle_chat, verify_api_key

# Llama মডেলের জন্য আলাদা রাউটার (AIModel/llama ফোল্ডারে মডেল রাখলেই কাজ করবে)
router = APIRouter(tags=["Llama"], dependencies=[Depends(verify_api_key)])


@router.post("/chat-llama", response_model=ChatResponse)
def chat_llama(request: ChatRequest):
    """লোকাল Llama মডেল দিয়ে চ্যাট করে (Streaming ও Non-streaming দুটোই সাপোর্ট করে)।"""
    return handle_chat("llama", request)
