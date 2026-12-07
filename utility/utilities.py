from threading import Thread
from typing import Iterator

import torch
from fastapi import Header, HTTPException, status
from fastapi.responses import StreamingResponse
from transformers import AutoModelForCausalLM, AutoTokenizer, TextIteratorStreamer

from core.config import API_KEY, MODEL_PATHS
from schemas.chat import ChatRequest, ChatResponse

# মেমরিতে মডেল ও টোকেনাইজার ক্যাশ করে রাখার ডিকশনারি (প্রতি রিকোয়েস্টে যেন নতুন করে লোড না হয়)
_MODEL_CACHE: dict[str, tuple[AutoTokenizer, AutoModelForCausalLM]] = {}


def verify_api_key(x_api_key: str | None = Header(default=None)) -> None:
    """core/config.py-তে API_KEY সেট করা থাকলে X-API-Key হেডার যাচাই করে।"""
    if API_KEY and x_api_key != API_KEY:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing X-API-Key header.",
        )


def load_model_and_tokenizer(model_name: str) -> tuple[AutoTokenizer, AutoModelForCausalLM]:
    """মডেলের নাম অনুযায়ী লোকাল ফোল্ডার থেকে Tokenizer ও Model লোড ও ক্যাশ করে।"""
    if model_name in _MODEL_CACHE:
        return _MODEL_CACHE[model_name]

    model_path = MODEL_PATHS.get(model_name)
    if model_path is None or not model_path.exists():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Model '{model_name}' not found at '{model_path}'.",
        )

    tokenizer = AutoTokenizer.from_pretrained(str(model_path))
    model = AutoModelForCausalLM.from_pretrained(
        str(model_path),
        dtype=torch.bfloat16,
        device_map="auto",
    )
    _MODEL_CACHE[model_name] = (tokenizer, model)
    return tokenizer, model


def _prepare_inputs(
    tokenizer: AutoTokenizer,
    model: AutoModelForCausalLM,
    prompt: str,
    system_prompt: str | None,
):
    """প্রম্পট ও সিস্টেম প্রম্পটকে মডেলের Chat Template অনুযায়ী ইনপুট টোকেনে রূপান্তর করে।"""
    messages: list[dict[str, str]] = []
    if system_prompt:
        messages.append({"role": "system", "content": system_prompt})
    messages.append({"role": "user", "content": prompt})

    try:
        encoded = tokenizer.apply_chat_template(
            messages,
            add_generation_prompt=True,
            tokenize=True,
            return_dict=True,
            return_tensors="pt",
        )
    except Exception:
        # কোনো মডেলের টেমপ্লেট 'system' রোল সাপোর্ট না করলে user প্রম্পটের সাথে যুক্ত করা হবে
        merged = f"{system_prompt}\n\n{prompt}" if system_prompt else prompt
        encoded = tokenizer.apply_chat_template(
            [{"role": "user", "content": merged}],
            add_generation_prompt=True,
            tokenize=True,
            return_dict=True,
            return_tensors="pt",
        )

    return encoded.to(model.device)


def generate_reply(
    model_name: str,
    prompt: str,
    system_prompt: str | None,
    max_new_tokens: int,
    temperature: float,
) -> str:
    """একবারে সম্পূর্ণ উত্তর (Non-streaming) জেনারেট করে।"""
    tokenizer, model = load_model_and_tokenizer(model_name)
    inputs = _prepare_inputs(tokenizer, model, prompt, system_prompt)

    gen_kwargs: dict = {
        **inputs,
        "max_new_tokens": max_new_tokens,
        "do_sample": temperature > 0,
    }
    if temperature > 0:
        gen_kwargs["temperature"] = temperature

    with torch.no_grad():
        output_tokens = model.generate(**gen_kwargs)

    prompt_len = inputs["input_ids"].shape[1]
    return tokenizer.decode(output_tokens[0][prompt_len:], skip_special_tokens=True)


def stream_reply(
    model_name: str,
    prompt: str,
    system_prompt: str | None,
    max_new_tokens: int,
    temperature: float,
) -> Iterator[str]:
    """TextIteratorStreamer ব্যবহার করে শব্দে শব্দে (Streaming) উত্তর রিটার্ন করে।"""
    tokenizer, model = load_model_and_tokenizer(model_name)
    inputs = _prepare_inputs(tokenizer, model, prompt, system_prompt)

    streamer = TextIteratorStreamer(
        tokenizer,
        skip_prompt=True,
        skip_special_tokens=True,
    )

    gen_kwargs: dict = {
        **inputs,
        "max_new_tokens": max_new_tokens,
        "do_sample": temperature > 0,
        "streamer": streamer,
    }
    if temperature > 0:
        gen_kwargs["temperature"] = temperature

    # ব্যাকগ্রাউন্ড থ্রেডে মডেল চালানো হচ্ছে যাতে সাথে সাথে স্ট্রিম পড়া যায়
    thread = Thread(target=model.generate, kwargs=gen_kwargs, daemon=True)
    thread.start()

    for token_text in streamer:
        if token_text:
            yield token_text


def handle_chat(model_name: str, request: ChatRequest):
    """stream=True হলে StreamingResponse, নইলে সাধারণ ChatResponse রিটার্ন করে।"""
    if request.stream:
        return StreamingResponse(
            stream_reply(
                model_name=model_name,
                prompt=request.prompt,
                system_prompt=request.system_prompt,
                max_new_tokens=request.max_new_tokens,
                temperature=request.temperature,
            ),
            media_type="text/plain; charset=utf-8",
        )

    reply = generate_reply(
        model_name=model_name,
        prompt=request.prompt,
        system_prompt=request.system_prompt,
        max_new_tokens=request.max_new_tokens,
        temperature=request.temperature,
    )
    return ChatResponse(model=model_name, content=reply)
