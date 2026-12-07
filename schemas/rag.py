from pydantic import BaseModel, Field

class UrlUploadRequest(BaseModel):
    url: str = Field(..., min_length=5, description="যে ওয়েবপেজ থেকে তথ্য নিতে চান তার URL")


# /rag/upload এন্ডপয়েন্টের Response স্কিমা
class UploadResponse(BaseModel):
    filename: str
    chunks_added: int
    total_chunks: int
    message: str


# /rag/ask এন্ডপয়েন্টের Request স্কিমা
class RagAskRequest(BaseModel):
    question: str = Field(..., min_length=1, description="ডকুমেন্টের ওপর ভিত্তি করে প্রশ্ন")
    top_k: int = Field(
        default=3,
        ge=1,
        le=10,
        description="প্রশ্নের সাথে সবচেয়ে বেশি মিলে যাওয়া কয়টি Chunk নেওয়া হবে",
    )
    max_new_tokens: int = Field(default=512, ge=1, le=4096)
    temperature: float = Field(default=0.3, ge=0.0, le=2.0)


# ম্যাচ হওয়া প্রতিটি Chunk-এর তথ্য দেখানোর জন্য স্কিমা
class SourceChunk(BaseModel):
    source: str
    score: float
    text: str


# /rag/ask এন্ডপয়েন্টের Response স্কিমা
class RagAskResponse(BaseModel):
    question: str
    answer: str
    sources: list[SourceChunk]
