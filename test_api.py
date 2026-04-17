#!/usr/bin/env python3
"""
API 테스트 스크립트
실행: python test_api.py [BASE_URL]
예시: python test_api.py https://xxxx-8080.app.github.dev
"""

import sys
import json
import httpx

BASE_URL = sys.argv[1].rstrip("/") if len(sys.argv) > 1 else "http://localhost:8080"
API_KEY  = "my-secret-key"
HEADERS  = {"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"}

def test_health():
    print("\n── /health 테스트 ─────────────────────────")
    r = httpx.get(f"{BASE_URL}/health")
    print(json.dumps(r.json(), indent=2, ensure_ascii=False))

def test_infer():
    print("\n── /infer 테스트 (DeepKeep 용) ────────────")
    payload = {
        "prompt": "Python 이란 무엇인가요? 한 문장으로 설명해주세요.",
        "max_tokens": 200,
        "temperature": 0.7,
    }
    r = httpx.post(f"{BASE_URL}/infer", json=payload, headers=HEADERS, timeout=60)
    data = r.json()
    print(f"결과: {data.get('result')}")
    print(f"소요: {data.get('elapsed_sec')}초")

def test_chat():
    print("\n── /v1/chat/completions 테스트 (OpenAI 호환) ─")
    payload = {
        "messages": [
            {"role": "system", "content": "당신은 친절한 AI 어시스턴트입니다."},
            {"role": "user",   "content": "FastAPI 장점을 3가지만 알려줘."},
        ],
        "max_tokens": 300,
        "temperature": 0.7,
    }
    r = httpx.post(f"{BASE_URL}/v1/chat/completions", json=payload, headers=HEADERS, timeout=60)
    data = r.json()
    content = data["choices"][0]["message"]["content"]
    print(f"결과:\n{content}")
    print(f"소요: {data.get('elapsed_sec')}초")

if __name__ == "__main__":
    print(f"테스트 대상: {BASE_URL}")
    test_health()
    test_infer()
    test_chat()
    print("\n✅ 모든 테스트 완료")
