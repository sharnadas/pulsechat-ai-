import os
from pathlib import Path

# প্রজেক্টের রুট ডিরেক্টরি (Models Api /)
BASE_DIR = Path(__file__).resolve().parent.parent

# সব লোকাল মডেলের পাথ এখানে ম্যাপ করা হয়েছে
# নতুন মডেল যোগ করলে এখানে নাম ও ফোল্ডারের পাথ দিলেই হবে
MODEL_PATHS: dict[str, Path] = {
    "gemma": BASE_DIR / "AIModel" / "gamma",
    "llama": BASE_DIR / "AIModel" / "llama",
}

# ডিফল্ট জেনারেশন প্যারামিটার
DEFAULT_MAX_NEW_TOKENS = 1500
DEFAULT_TEMPERATURE = 0.7

# অপশনাল API Key নিরাপত্তা:
# MODELS_API_KEY এনভায়রনমেন্ট ভেরিয়েবল সেট না থাকলে লোকাল ডেভেলপমেন্টে কোনো Key ছাড়াই চলবে।
# সেট করা থাকলে রিকোয়েস্ট হেডারে X-API-Key পাঠাতে হবে।
API_KEY: str | None = os.getenv("MODELS_API_KEY")
