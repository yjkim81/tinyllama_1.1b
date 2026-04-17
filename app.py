"""
LLM Inference Server (GitHub Codespaces용)
- 모델: TinyLlama-1.1B-Chat (GGUF, ~650MB)
- 서버: FastAPI + llama-cpp-python
- 호환: OpenAI API 형식 + DeepKeep Remote Model
"""

import os
import time
import logging
from contextlib import asynccontextmanager
from typing import Optional

from fastapi import FastAPI, HTTPException, Header
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from llama_cpp import Llama

# ── 로깅 ──────────────────────────────────────────────
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

# ── 설정 ──────────────────────────────────────────────
MODEL_PATH = os.getenv("MODEL_PATH", "./models/tinyllama-1.1b-chat-v1.0.Q4_K_M.gguf")
API_KEY    = os.getenv("API_KEY", "my-secret-key")   # DeepKeep API Key 필드에 입력할 값
N_CTX      = int(os.getenv("N_CTX", "2048"))
N_THREADS  = int(os.getenv("N_THREADS", "4"))

llm: Optional[Llama] = None

# ── 앱 시작/종료 ───────────────────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    global llm
    logger.info(f"모델 로딩 중: {MODEL_PATH}")
    llm = Llama(
        model_path=MODEL_PATH,
        n_ctx=N_CTX,
        n_threads=N_THREADS,
        verbose=False,
    )
    logger.info("모델 로딩 완료 ✅")
    yield
    logger.info("서버 종료")

app = FastAPI(
    title="LLM Inference Server",
    description="GitHub Codespaces에서 실행하는 오픈소스 LLM 서버",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── 인증 헬퍼 ──────────────────────────────────────────
def verify_api_key(authorization: Optional[str] = None):
    """Bearer 토큰 또는 x-api-key 헤더 검증"""
    if not API_KEY:
        return  # API_KEY 미설정 시 인증 생략
    token = None
    if authorization:
        token = authorization.removeprefix("Bearer ").strip()
    if token != API_KEY:
        raise HTTPException(status_code=401, detail="Invalid API Key")

# ── 요청/응답 스키마 ───────────────────────────────────
class Message(BaseModel):
    role: str      # system | user | assistant
    content: str

class ChatRequest(BaseModel):
    messages: list[Message]
    max_tokens: int = 512
    temperature: float = 0.7
    top_p: float = 0.9
    stream: bool = False

class InferRequest(BaseModel):
    """DeepKeep 단순 infer 엔드포인트용"""
    prompt: str
    max_tokens: int = 512
    temperature: float = 0.7

# ── 엔드포인트 ─────────────────────────────────────────
@app.get("/")
def root():
    return {"status": "ok", "model": MODEL_PATH, "server": "LLM Inference Server"}

@app.get("/health")
def health():
    return {"status": "healthy", "model_loaded": llm is not None}

@app.post("/infer")
def infer(req: InferRequest, authorization: Optional[str] = Header(None)):
    """DeepKeep Inference Path 용 단순 엔드포인트"""
    verify_api_key(authorization)
    if llm is None:
        raise HTTPException(status_code=503, detail="Model not loaded")

    start = time.time()
    output = llm(
        req.prompt,
        max_tokens=req.max_tokens,
        temperature=req.temperature,
        stop=["</s>", "<|user|>"],
    )
    elapsed = round(time.time() - start, 2)
    text = output["choices"][0]["text"].strip()

    logger.info(f"Inference 완료 ({elapsed}s) | 입력:{len(req.prompt)}자 출력:{len(text)}자")
    return {
        "result": text,
        "elapsed_sec": elapsed,
        "usage": output.get("usage", {}),
    }

@app.post("/v1/chat/completions")
def chat_completions(req: ChatRequest, authorization: Optional[str] = Header(None)):
    """OpenAI 호환 Chat API"""
    verify_api_key(authorization)
    if llm is None:
        raise HTTPException(status_code=503, detail="Model not loaded")

    # TinyLlama ChatML 프롬프트 포맷 구성
    prompt = ""
    for msg in req.messages:
        if msg.role == "system":
            prompt += f"<|system|>\n{msg.content}</s>\n"
        elif msg.role == "user":
            prompt += f"<|user|>\n{msg.content}</s>\n"
        elif msg.role == "assistant":
            prompt += f"<|assistant|>\n{msg.content}</s>\n"
    prompt += "<|assistant|>\n"

    start = time.time()
    output = llm(
        prompt,
        max_tokens=req.max_tokens,
        temperature=req.temperature,
        top_p=req.top_p,
        stop=["</s>", "<|user|>"],
    )
    elapsed = round(time.time() - start, 2)
    text = output["choices"][0]["text"].strip()

    # OpenAI 형식으로 응답
    return {
        "id": f"chatcmpl-{int(time.time())}",
        "object": "chat.completion",
        "model": "tinyllama-1.1b",
        "choices": [{
            "index": 0,
            "message": {"role": "assistant", "content": text},
            "finish_reason": "stop",
        }],
        "usage": output.get("usage", {}),
        "elapsed_sec": elapsed,
    }
