from typing import Literal
from pydantic import BaseModel, Field

from core.config import DEFAULT_MAX_NEW_TOKENS, DEFAULT_TEMPERATURE


# মডেল-নির্দিষ্ট (/chat-gemma, /chat-llama) এন্ডপয়েন্টের জন্য Request স্কিমা
class ChatRequest(BaseModel):
    prompt: str = Field(..., min_length=1, description="ইউজারের প্রশ্ন বা প্রম্পট")
    system_prompt: str | None = Field(
        default="You are a helpful AI assistant.",
        description="মডেলের আচরণ নির্ধারণের জন্য সিস্টেম প্রম্পট",
    )
    max_new_tokens: int = Field(
        default=DEFAULT_MAX_NEW_TOKENS,
        ge=1,
        le=4096,
        description="সর্বোচ্চ কতগুলো নতুন টোকেন জেনারেট হবে",
    )
    temperature: float = Field(
        default=DEFAULT_TEMPERATURE,
        ge=0.0,
        le=2.0,
        description="উত্তরের সৃজনশীলতা (0.0 = নির্ভুল, 1.0+ = সৃজনশীল)",
    )
    stream: bool = Field(
        default=False,
        description="True দিলে শব্দে শব্দে (streaming) উত্তর আসবে",
    )


# ইউনিফাইড গেটওয়ে (/v1/chat/completions) এন্ডপয়েন্টের জন্য Request স্কিমা
class GatewayChatRequest(ChatRequest):
    model: Literal["gemma", "llama"] = Field(
        default="gemma",
        description="কোন মডেল ব্যবহার করবেন (gemma বা llama)",
    )


# সাধারণ JSON রেসপন্স স্কিমা
class ChatResponse(BaseModel):
    model: str
    content: str
