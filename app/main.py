from fastapi import Depends, FastAPI
from fastapi.responses import HTMLResponse

from apps.gemma_api import router as gemma_router
from apps.llama_api import router as llama_router
from apps.rag_api import router as rag_router
from core.config import MODEL_PATHS
from schemas.chat import ChatResponse, GatewayChatRequest
from utility.utilities import handle_chat, verify_api_key
from fastapi.middleware.cors import CORSMiddleware


# মূল FastAPI অ্যাপ্লিকেশন (Multi-Model AI Gateway)
app = FastAPI(
    title="Local Multi-Model AI Gateway",
    description="FastAPI + Uvicorn দিয়ে চালিত লোকাল Gemma ও Llama AI Gateway",
    version="1.0.0",
)
app.add_middleware(
     CORSMiddleware,
    allow_origins=["*"],  # ডেভেলপমেন্টে সব ডোমেইন/পোর্ট অ্যালাউ করবে
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
# মডেল-নির্দিষ্ট ও RAG রাউটার যুক্ত করা হয়েছে
app.include_router(gemma_router)
app.include_router(llama_router)
app.include_router(rag_router)


@app.get("/")
def read_root():
    return {
        "message": "Local Multi-Model AI Gateway is running!",
        "docs": "/docs",
        "chat_ui": "/chat",
    }


@app.get("/health")
def health_check():
    return {"status": "ok"}


# কোন কোন মডেল কনফিগার করা আছে ও সেগুলোর ফোল্ডার ডিস্কে আছে কি না তা দেখায়
@app.get("/models", tags=["Gateway"], dependencies=[Depends(verify_api_key)])
def list_models():
    return {
        "models": [
            {
                "name": name,
                "path": str(path),
                "available": path.exists(),
            }
            for name, path in MODEL_PATHS.items()
        ]
    }


# ইউনিফাইড গেটওয়ে এন্ডপয়েন্ট: বডি থেকে model ("gemma" বা "llama") সিলেক্ট করা যায়
@app.post(
    "/v1/chat/completions",
    response_model=ChatResponse,
    tags=["Gateway"],
    dependencies=[Depends(verify_api_key)],
)
def gateway_chat(request: GatewayChatRequest):
    """নির্বাচিত মডেল অনুযায়ী স্ট্রিমিং বা নন-স্ট্রিমিং উত্তর দেয়।"""
    return handle_chat(request.model, request)


# ব্রাউজার থেকে সরাসরি টেস্ট করার জন্য Glassmorphism + AI/Science/CSE থিমের ওয়েব চ্যাট ও RAG UI
@app.get("/chat", response_class=HTMLResponse, tags=["UI"])
def chat_ui():
    return """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>NeuralLab AI — CSE & Science Assistant</title>
  <style>
    :root {
      --bg-base: #060918;
      --glass-bg: rgba(15, 23, 42, 0.52);
      --glass-strong: rgba(15, 23, 42, 0.72);
      --glass-card: rgba(30, 41, 59, 0.45);
      --glass-border: rgba(148, 163, 184, 0.22);
      --glass-highlight: rgba(56, 189, 248, 0.35);
      --text: #f1f5f9;
      --text-muted: #94a3b8;
      --cyan: #22d3ee;
      --violet: #a855f7;
      --pink: #ec4899;
      --emerald: #10b981;
      --grad-primary: linear-gradient(135deg, #06b6d4 0%, #8b5cf6 52%, #ec4899 100%);
      --grad-rag: linear-gradient(135deg, #10b981 0%, #06b6d4 100%);
    }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      font-family: "Inter", -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      background: var(--bg-base);
      color: var(--text);
      height: 100vh;
      display: flex;
      overflow: hidden;
      position: relative;
    }

    /* অ্যানিমেটেড AI / সায়েন্স অরোরা + নিউরাল গ্রিড ব্যাকগ্রাউন্ড */
    .bg-canvas {
      position: fixed;
      inset: 0;
      z-index: 0;
      overflow: hidden;
      pointer-events: none;
      background:
        radial-gradient(circle at 15% 20%, rgba(6, 182, 212, 0.22), transparent 42%),
        radial-gradient(circle at 85% 25%, rgba(168, 85, 247, 0.24), transparent 45%),
        radial-gradient(circle at 55% 85%, rgba(236, 72, 153, 0.18), transparent 45%),
        radial-gradient(circle at 20% 80%, rgba(16, 185, 129, 0.15), transparent 40%);
    }
    .bg-grid {
      position: fixed;
      inset: 0;
      z-index: 0;
      pointer-events: none;
      background-image:
        linear-gradient(rgba(56, 189, 248, 0.06) 1px, transparent 1px),
        linear-gradient(90deg, rgba(168, 85, 247, 0.06) 1px, transparent 1px);
      background-size: 38px 38px;
      mask-image: radial-gradient(circle at center, black 45%, transparent 95%);
    }
    .orb {
      position: absolute;
      border-radius: 50%;
      filter: blur(70px);
      opacity: 0.55;
      animation: floatOrb 16s ease-in-out infinite alternate;
    }
    .orb-1 { width: 340px; height: 340px; background: #06b6d4; top: -70px; left: -50px; }
    .orb-2 { width: 380px; height: 380px; background: #8b5cf6; bottom: -90px; right: -60px; animation-delay: -5s; }
    .orb-3 { width: 260px; height: 260px; background: #ec4899; top: 40%; left: 45%; animation-delay: -10s; }
    @keyframes floatOrb {
      0% { transform: translate(0, 0) scale(1); }
      100% { transform: translate(35px, -28px) scale(1.12); }
    }
    @media (prefers-reduced-motion: reduce) {
      .orb { animation: none; }
    }

    /* গ্লাসমরফিজম ইউটিলিটি */
    .glass {
      background: var(--glass-bg);
      -webkit-backdrop-filter: blur(18px) saturate(160%);
      backdrop-filter: blur(18px) saturate(160%);
      border: 1px solid var(--glass-border);
    }
    @supports not (backdrop-filter: blur(1px)) {
      .glass { background: rgba(15, 23, 42, 0.94); }
    }

    /* বাম পাশের সাইডবার */
    .sidebar {
      position: relative;
      z-index: 2;
      width: 295px;
      border-right: 1px solid var(--glass-border);
      display: flex;
      flex-direction: column;
      padding: 1rem;
      gap: 0.85rem;
      overflow-y: auto;
      flex-shrink: 0;
    }
    .brand {
      display: flex;
      align-items: center;
      gap: 0.6rem;
      font-weight: 700;
      font-size: 1rem;
      padding: 0.2rem 0.1rem;
    }
    .brand-title {
      background: var(--grad-primary);
      -webkit-background-clip: text;
      background-clip: text;
      color: transparent;
    }
    .badge {
      margin-left: auto;
      background: rgba(34, 211, 238, 0.14);
      color: var(--cyan);
      padding: 0.22rem 0.58rem;
      border-radius: 999px;
      font-size: 0.72rem;
      font-weight: 600;
      border: 1px solid rgba(34, 211, 238, 0.35);
    }
    .new-chat-btn {
      width: 100%;
      background: var(--grad-primary);
      color: #fff;
      border: none;
      border-radius: 12px;
      padding: 0.65rem 0.85rem;
      font-size: 0.9rem;
      font-weight: 600;
      cursor: pointer;
      display: flex;
      align-items: center;
      justify-content: center;
      gap: 0.45rem;
      box-shadow: 0 6px 20px rgba(139, 92, 246, 0.3);
      transition: transform 0.15s, opacity 0.15s;
    }
    .new-chat-btn:hover { transform: translateY(-1px); opacity: 0.95; }

    .section-label {
      font-size: 0.7rem;
      text-transform: uppercase;
      letter-spacing: 0.08em;
      color: var(--cyan);
      margin-bottom: 0.25rem;
      font-weight: 700;
    }
    .side-box {
      background: var(--glass-card);
      border: 1px solid var(--glass-border);
      border-radius: 14px;
      padding: 0.8rem;
      display: flex;
      flex-direction: column;
      gap: 0.55rem;
    }
    .mode-pills {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 0.35rem;
      background: rgba(6, 9, 24, 0.55);
      padding: 0.28rem;
      border-radius: 10px;
      border: 1px solid var(--glass-border);
    }
    .pill {
      border: none;
      background: transparent;
      color: var(--text-muted);
      padding: 0.46rem 0.5rem;
      border-radius: 7px;
      font-size: 0.8rem;
      font-weight: 600;
      cursor: pointer;
      transition: all 0.15s;
    }
    .pill.active {
      background: var(--grad-primary);
      color: #fff;
      box-shadow: 0 2px 10px rgba(6, 182, 212, 0.28);
    }
    select, input[type="text"], input[type="url"], input[type="password"], input[type="number"], input[type="file"] {
      width: 100%;
      background: rgba(6, 9, 24, 0.55);
      color: var(--text);
      border: 1px solid var(--glass-border);
      border-radius: 9px;
      padding: 0.48rem 0.62rem;
      font-size: 0.84rem;
      outline: none;
      transition: border-color 0.15s;
    }
    select:focus, input:focus { border-color: var(--cyan); }
    input[type="file"] { padding: 0.35rem; font-size: 0.77rem; }
    .side-btn {
      width: 100%;
      background: rgba(34, 211, 238, 0.12);
      color: var(--text);
      border: 1px solid rgba(34, 211, 238, 0.32);
      border-radius: 9px;
      padding: 0.5rem;
      font-size: 0.82rem;
      font-weight: 600;
      cursor: pointer;
      transition: background 0.15s, transform 0.15s;
    }
    .side-btn:hover { background: rgba(34, 211, 238, 0.22); transform: translateY(-1px); }
    .side-btn:disabled { opacity: 0.5; cursor: not-allowed; transform: none; }
    .status-text { font-size: 0.77rem; color: var(--text-muted); line-height: 1.38; word-break: break-word; }
    .inline-row { display: flex; align-items: center; justify-content: space-between; font-size: 0.84rem; color: var(--text-muted); }

    /* মূল চ্যাট এরিয়া */
    .main {
      position: relative;
      z-index: 2;
      flex: 1;
      display: flex;
      flex-direction: column;
      height: 100vh;
      min-width: 0;
    }
    .topbar {
      padding: 0.8rem 1.35rem;
      border-bottom: 1px solid var(--glass-border);
      display: flex;
      align-items: center;
      justify-content: space-between;
      font-size: 0.9rem;
      background: rgba(6, 9, 24, 0.35);
      -webkit-backdrop-filter: blur(12px);
      backdrop-filter: blur(12px);
    }
    .topbar-title { display: flex; align-items: center; gap: 0.5rem; font-weight: 600; }
    .dot-live {
      width: 8px; height: 8px; border-radius: 50%;
      background: var(--emerald);
      box-shadow: 0 0 10px var(--emerald);
    }
    .messages {
      flex: 1;
      overflow-y: auto;
      padding: 1.5rem 1rem;
      display: flex;
      flex-direction: column;
      gap: 1.15rem;
    }
    .msg-wrap {
      width: 100%;
      max-width: 780px;
      margin: 0 auto;
      display: flex;
      gap: 0.85rem;
      align-items: flex-start;
    }
    .msg-wrap.user { justify-content: flex-end; }
    .avatar {
      width: 34px;
      height: 34px;
      border-radius: 11px;
      background: var(--grad-primary);
      color: #fff;
      font-weight: 700;
      font-size: 0.82rem;
      display: flex;
      align-items: center;
      justify-content: center;
      flex-shrink: 0;
      box-shadow: 0 4px 14px rgba(139, 92, 246, 0.35);
    }
    .avatar.rag { background: var(--grad-rag); box-shadow: 0 4px 14px rgba(16, 185, 129, 0.35); }
    .bubble {
      line-height: 1.62;
      font-size: 0.95rem;
      white-space: pre-wrap;
      word-break: break-word;
      padding: 0.85rem 1.05rem;
      border-radius: 16px;
      background: var(--glass-bg);
      -webkit-backdrop-filter: blur(14px);
      backdrop-filter: blur(14px);
      border: 1px solid var(--glass-border);
    }
    .msg-wrap.user .bubble {
      background: linear-gradient(135deg, rgba(6, 182, 212, 0.25), rgba(139, 92, 246, 0.28));
      border-color: rgba(56, 189, 248, 0.38);
      max-width: 76%;
      border-bottom-right-radius: 4px;
    }
    .msg-wrap.assistant .bubble {
      flex: 1;
      border-top-left-radius: 4px;
    }
    .sources {
      margin-top: 0.8rem;
      display: flex;
      flex-direction: column;
      gap: 0.45rem;
    }
    .source-card {
      background: rgba(6, 9, 24, 0.55);
      border: 1px solid rgba(16, 185, 129, 0.3);
      border-radius: 10px;
      padding: 0.55rem 0.75rem;
      font-size: 0.8rem;
      color: var(--text-muted);
    }
    .source-card strong { color: var(--emerald); }

    /* ওয়েলকাম গ্লাস কার্ড */
    .welcome {
      margin: auto;
      text-align: center;
      max-width: 600px;
      padding: 2rem 1.5rem;
      border-radius: 22px;
      box-shadow: 0 16px 40px rgba(0, 0, 0, 0.35);
    }
    .welcome h1 {
      font-size: 1.75rem;
      font-weight: 700;
      margin: 0.6rem 0 0.5rem;
      background: var(--grad-primary);
      -webkit-background-clip: text;
      background-clip: text;
      color: transparent;
    }
    .welcome p { color: var(--text-muted); font-size: 0.94rem; margin-bottom: 1.25rem; line-height: 1.5; }
    .chips { display: flex; flex-wrap: wrap; gap: 0.55rem; justify-content: center; }
    .chip {
      background: rgba(30, 41, 59, 0.65);
      border: 1px solid rgba(56, 189, 248, 0.3);
      color: var(--text);
      border-radius: 999px;
      padding: 0.48rem 0.9rem;
      font-size: 0.82rem;
      cursor: pointer;
      transition: all 0.15s;
    }
    .chip:hover {
      background: rgba(56, 189, 248, 0.2);
      border-color: var(--cyan);
      transform: translateY(-1px);
    }

    /* নিচের ফ্লোটিং গ্লাস কম্পোজার */
    .composer-area { padding: 0.75rem 1rem 1.2rem; }
    .composer {
      max-width: 780px;
      margin: 0 auto;
      border-radius: 20px;
      padding: 0.65rem 0.75rem 0.65rem 1.05rem;
      display: flex;
      align-items: flex-end;
      gap: 0.65rem;
      box-shadow: 0 10px 32px rgba(0, 0, 0, 0.38);
      border: 1px solid var(--glass-highlight);
    }
    .composer textarea {
      flex: 1;
      background: transparent;
      border: none;
      color: var(--text);
      font-family: inherit;
      font-size: 0.96rem;
      line-height: 1.45;
      resize: none;
      max-height: 180px;
      outline: none;
      padding: 0.22rem 0;
    }
    .composer textarea::placeholder { color: var(--text-muted); }
    .send-btn {
      width: 38px;
      height: 38px;
      border-radius: 12px;
      border: none;
      background: var(--grad-primary);
      color: #fff;
      font-weight: 700;
      font-size: 1.05rem;
      cursor: pointer;
      display: flex;
      align-items: center;
      justify-content: center;
      flex-shrink: 0;
      box-shadow: 0 4px 14px rgba(6, 182, 212, 0.35);
      transition: transform 0.15s, opacity 0.15s;
    }
    .send-btn:hover { transform: scale(1.05); }
    .send-btn:disabled { opacity: 0.45; cursor: not-allowed; transform: none; }
    .hint {
      max-width: 780px;
      margin: 0.45rem auto 0;
      text-align: center;
      font-size: 0.74rem;
      color: var(--text-muted);
    }

    @media (max-width: 768px) {
      body { flex-direction: column; height: auto; min-height: 100vh; overflow: auto; }
      .sidebar { width: 100%; border-right: none; border-bottom: 1px solid var(--glass-border); }
      .main { height: 78vh; }
    }
  </style>
</head>
<body>
  <div class="bg-canvas">
    <div class="orb orb-1"></div>
    <div class="orb orb-2"></div>
    <div class="orb orb-3"></div>
  </div>
  <div class="bg-grid"></div>

  <aside class="sidebar glass">
    <div class="brand">
      <svg width="24" height="24" viewBox="0 0 24 24" fill="none" aria-hidden="true">
        <circle cx="12" cy="12" r="3" stroke="#22d3ee" stroke-width="2"/>
        <ellipse cx="12" cy="12" rx="10" ry="4.2" stroke="#a855f7" stroke-width="1.5" transform="rotate(30 12 12)"/>
        <ellipse cx="12" cy="12" rx="10" ry="4.2" stroke="#ec4899" stroke-width="1.5" transform="rotate(-30 12 12)"/>
      </svg>
      <span class="brand-title">NeuralLab AI</span>
      <span class="badge">CSE / Lab</span>
    </div>

    <button class="new-chat-btn" onclick="clearChat()">+ New Experiment</button>

    <div class="side-box">
      <div class="section-label">Inference Mode</div>
      <div class="mode-pills">
        <button id="pillChat" class="pill active" onclick="setMode('chat')">Direct LLM</button>
        <button id="pillRag" class="pill" onclick="setMode('rag')">RAG Vector</button>
      </div>
      <div id="chatSettings">
        <div class="section-label" style="margin-top:0.35rem">Model</div>
        <select id="model">
          <option value="gemma">gemma (Local)</option>
          <option value="llama">llama (Local)</option>
        </select>
        <label class="inline-row" style="margin-top:0.55rem; cursor:pointer;">
          <span>Token Streaming</span>
          <input type="checkbox" id="stream" checked />
        </label>
      </div>
      <div id="ragSettings" style="display:none">
        <div class="section-label" style="margin-top:0.35rem">Top K Vectors</div>
        <input id="topK" type="number" min="1" max="10" value="3" />
      </div>
    </div>

    <div class="side-box">
      <div class="section-label">Vector Knowledge Base</div>
      <input id="ragFile" type="file" accept=".pdf,.txt,.md" />
      <button id="uploadBtn" class="side-btn" onclick="uploadFile()">Upload PDF / TXT / MD</button>
      <input id="ragUrl" type="url" placeholder="https://example.com/..." />
      <button id="urlBtn" class="side-btn" onclick="indexUrl()">Index Website URL</button>
      <div id="ragStatus" class="status-text">Ready to embed documents or URLs.</div>
    </div>

    <div class="side-box">
      <div class="section-label">Parameters</div>
      <input id="systemPrompt" type="text" value="You are a helpful AI and Computer Science assistant." placeholder="System prompt" />
      <input id="apiKey" type="password" placeholder="X-API-Key (optional)" />
    </div>
  </aside>

  <main class="main">
    <div class="topbar">
      <div class="topbar-title">
        <span class="dot-live"></span>
        <span id="modeTitle">Direct LLM — gemma</span>
      </div>
      <a href="/docs" class="badge" style="text-decoration:none;">Swagger /docs</a>
    </div>

    <div id="messages" class="messages">
      <div id="welcome" class="welcome glass">
        <svg width="42" height="42" viewBox="0 0 24 24" fill="none" aria-hidden="true">
          <circle cx="12" cy="12" r="3" stroke="#22d3ee" stroke-width="2"/>
          <ellipse cx="12" cy="12" rx="10" ry="4.2" stroke="#a855f7" stroke-width="1.5" transform="rotate(30 12 12)"/>
          <ellipse cx="12" cy="12" rx="10" ry="4.2" stroke="#ec4899" stroke-width="1.5" transform="rotate(-30 12 12)"/>
        </svg>
        <h1>AI &amp; CSE Research Studio</h1>
        <p>Run local Gemma inference, compute cosine-similarity RAG over your PDFs &amp; URLs, or explore Computer Science concepts.</p>
        <div class="chips">
          <button class="chip" onclick="usePrompt('Explain vector dot product and cosine similarity simply.')">Vector Dot Product</button>
          <button class="chip" onclick="usePrompt('Explain backpropagation in neural networks step by step.')">Neural Backprop</button>
          <button class="chip" onclick="usePrompt('Compare Big-O time complexity of Merge Sort vs Quick Sort.')">CSE Algorithms</button>
          <button class="chip" onclick="usePrompt('Summarize the key points from my uploaded document.')">Summarize PDF/URL</button>
        </div>
      </div>
    </div>

    <div class="composer-area">
      <div class="composer glass">
        <textarea id="prompt" rows="1" placeholder="Ask about AI, CSE, Algorithms, or your uploaded PDF/URL..." oninput="autoResize(this)" onkeydown="handleKey(event)"></textarea>
        <button id="sendBtn" class="send-btn" onclick="sendPrompt()" title="Send">&#8593;</button>
      </div>
      <div class="hint">Enter to send · Shift + Enter for new line · Powered by Local FastAPI + Uvicorn</div>
    </div>
  </main>

  <script>
    let currentMode = "chat";

    function getHeaders(isJson = true) {
      const headers = {};
      if (isJson) headers["Content-Type"] = "application/json";
      const apiKey = document.getElementById("apiKey").value.trim();
      if (apiKey) headers["X-API-Key"] = apiKey;
      return headers;
    }

    function setMode(mode) {
      currentMode = mode;
      const isRag = mode === "rag";
      document.getElementById("pillChat").classList.toggle("active", !isRag);
      document.getElementById("pillRag").classList.toggle("active", isRag);
      document.getElementById("chatSettings").style.display = isRag ? "none" : "block";
      document.getElementById("ragSettings").style.display = isRag ? "block" : "none";
      updateTopbar();
    }

    function updateTopbar() {
      const model = document.getElementById("model").value;
      document.getElementById("modeTitle").textContent =
        currentMode === "rag" ? "RAG Vector Search — PDF / Website" : `Direct LLM — ${model}`;
    }
    document.getElementById("model").addEventListener("change", updateTopbar);

    function clearChat() {
      const box = document.getElementById("messages");
      box.innerHTML = `
        <div id="welcome" class="welcome glass">
          <h1>AI &amp; CSE Research Studio</h1>
          <p>Run local Gemma inference, compute cosine-similarity RAG over your PDFs &amp; URLs, or explore Computer Science concepts.</p>
        </div>`;
    }

    function usePrompt(text) {
      const ta = document.getElementById("prompt");
      ta.value = text;
      autoResize(ta);
      ta.focus();
    }

    function autoResize(el) {
      el.style.height = "auto";
      el.style.height = Math.min(el.scrollHeight, 180) + "px";
    }

    function handleKey(e) {
      if (e.key === "Enter" && !e.shiftKey) {
        e.preventDefault();
        sendPrompt();
      }
    }

    function appendMessage(role, text, isRag = false) {
      const welcome = document.getElementById("welcome");
      if (welcome) welcome.remove();

      const box = document.getElementById("messages");
      const wrap = document.createElement("div");
      wrap.className = `msg-wrap ${role}`;

      if (role === "assistant") {
        const av = document.createElement("div");
        av.className = isRag ? "avatar rag" : "avatar";
        av.textContent = isRag ? "R" : "AI";
        wrap.appendChild(av);
      }

      const bubble = document.createElement("div");
      bubble.className = "bubble";
      bubble.textContent = text;
      wrap.appendChild(bubble);

      box.appendChild(wrap);
      box.scrollTop = box.scrollHeight;
      return { wrap, bubble };
    }

    async function uploadFile() {
      const fileInput = document.getElementById("ragFile");
      const statusEl = document.getElementById("ragStatus");
      const btn = document.getElementById("uploadBtn");
      if (!fileInput.files.length) {
        statusEl.textContent = "Select a .pdf, .txt, or .md file first.";
        return;
      }
      const formData = new FormData();
      formData.append("file", fileInput.files[0]);
      btn.disabled = true;
      statusEl.textContent = "Embedding & indexing file...";

      try {
        const res = await fetch("/rag/upload", { method: "POST", headers: getHeaders(false), body: formData });
        const raw = await res.text();
        if (!res.ok) { statusEl.textContent = "Error: " + raw; return; }
        const data = JSON.parse(raw);
        statusEl.textContent = `Indexed "${data.filename}" (+${data.chunks_added} chunks, total ${data.total_chunks})`;
        setMode("rag");
      } catch (err) {
        statusEl.textContent = "Upload failed: " + err;
      } finally {
        btn.disabled = false;
      }
    }

    async function indexUrl() {
      const url = document.getElementById("ragUrl").value.trim();
      const statusEl = document.getElementById("ragStatus");
      const btn = document.getElementById("urlBtn");
      if (!url) { statusEl.textContent = "Enter a website URL first."; return; }
      btn.disabled = true;
      statusEl.textContent = "Fetching & embedding URL...";

      try {
        const res = await fetch("/rag/add-url", {
          method: "POST",
          headers: getHeaders(true),
          body: JSON.stringify({ url })
        });
        const raw = await res.text();
        if (!res.ok) { statusEl.textContent = "Error: " + raw; return; }
        const data = JSON.parse(raw);
        statusEl.textContent = `Indexed URL (+${data.chunks_added} chunks, total ${data.total_chunks})`;
        setMode("rag");
      } catch (err) {
        statusEl.textContent = "URL index failed: " + err;
      } finally {
        btn.disabled = false;
      }
    }

    async function sendPrompt() {
      const ta = document.getElementById("prompt");
      const btn = document.getElementById("sendBtn");
      const prompt = ta.value.trim();
      if (!prompt) return;

      ta.value = "";
      autoResize(ta);
      btn.disabled = true;

      appendMessage("user", prompt);
      const { bubble } = appendMessage("assistant", "Computing response...", currentMode === "rag");
      const box = document.getElementById("messages");

      try {
        if (currentMode === "rag") {
          const top_k = parseInt(document.getElementById("topK").value || "3", 10);
          const res = await fetch("/rag/ask", {
            method: "POST",
            headers: getHeaders(true),
            body: JSON.stringify({ question: prompt, top_k })
          });
          if (!res.ok) { bubble.textContent = "Error " + res.status + ": " + await res.text(); return; }
          const data = await res.json();
          bubble.textContent = data.answer;
          if (data.sources && data.sources.length) {
            const srcDiv = document.createElement("div");
            srcDiv.className = "sources";
            data.sources.forEach((s, i) => {
              const card = document.createElement("div");
              card.className = "source-card";
              card.innerHTML = `<strong>[${i + 1}] ${s.source}</strong> (similarity: ${s.score.toFixed(3)})<br/>`;
              card.appendChild(document.createTextNode(s.text));
              srcDiv.appendChild(card);
            });
            bubble.appendChild(srcDiv);
          }
          box.scrollTop = box.scrollHeight;
          return;
        }

        const model = document.getElementById("model").value;
        const stream = document.getElementById("stream").checked;
        const system_prompt = document.getElementById("systemPrompt").value;

        const res = await fetch("/v1/chat/completions", {
          method: "POST",
          headers: getHeaders(true),
          body: JSON.stringify({ model, prompt, system_prompt, stream })
        });
        if (!res.ok) { bubble.textContent = "Error " + res.status + ": " + await res.text(); return; }

        if (stream) {
          bubble.textContent = "";
          const reader = res.body.getReader();
          const decoder = new TextDecoder();
          while (true) {
            const { value, done } = await reader.read();
            if (done) break;
            bubble.textContent += decoder.decode(value, { stream: true });
            box.scrollTop = box.scrollHeight;
          }
        } else {
          const data = await res.json();
          bubble.textContent = data.content;
        }
      } catch (err) {
        bubble.textContent = "Request failed: " + err;
      } finally {
        btn.disabled = false;
        ta.focus();
      }
    }
  </script>
</body>
</html>"""
