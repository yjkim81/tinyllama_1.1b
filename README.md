# tinyllama_1.1b
LLM test

# LLM Inference Server (GitHub Codespaces)

GitHub Codespaces에서 TinyLlama 오픈소스 LLM을 서빙하고
DeepKeep Remote Model로 연동하는 예제입니다.

## 구성

```
├── app.py               # FastAPI 서버
├── download_model.py    # 모델 다운로드
├── test_api.py          # API 테스트
├── requirements.txt     # 패키지 목록
└── .devcontainer/
    └── devcontainer.json  # Codespaces 자동 설정
```

## 빠른 시작

### Step 1. Codespace 열기
GitHub 저장소 → **Code → Codespaces → New codespace**
(devcontainer가 자동으로 패키지 설치 + 모델 다운로드 실행)

### Step 2. 수동 설치 (devcontainer 미사용 시)
```bash
pip install -r requirements.txt
python download_model.py
```

### Step 3. 서버 실행
```bash
API_KEY=my-secret-key uvicorn app:app --host 0.0.0.0 --port 8080
```

### Step 4. 포트 포워딩 Public 설정
```
VS Code 하단 PORTS 탭
→ 8080 포트 우클릭
→ Port Visibility → Public
→ Forwarded Address 복사
  예: https://xxxx-8080.app.github.dev
```

### Step 5. API 테스트
```bash
python test_api.py https://xxxx-8080.app.github.dev
```

---

## DeepKeep 연동 설정

| 필드 | 입력값 |
|------|--------|
| Remote connection | remote |
| Source ID/Name | tinyllama-codespace |
| URL(Host) | https://xxxx-8080.app.github.dev |
| Inference Path | /infer |
| API Key | my-secret-key |

---

## API 엔드포인트

### GET /health
```json
{ "status": "healthy", "model_loaded": true }
```

### POST /infer  ← DeepKeep 연동 메인
```json
// 요청
{
  "prompt": "Python이란 무엇인가요?",
  "max_tokens": 512,
  "temperature": 0.7
}

// 응답
{
  "result": "Python은 ...",
  "elapsed_sec": 3.2,
  "usage": { "prompt_tokens": 12, "completion_tokens": 80 }
}
```

### POST /v1/chat/completions  ← OpenAI 호환
```json
// 요청
{
  "messages": [
    { "role": "system", "content": "당신은 AI 어시스턴트입니다." },
    { "role": "user", "content": "안녕하세요!" }
  ],
  "max_tokens": 256
}
```

---

## 환경변수

| 변수 | 기본값 | 설명 |
|------|--------|------|
| API_KEY | my-secret-key | 인증 키 (변경 권장) |
| MODEL_PATH | ./models/tinyllama-... | 모델 파일 경로 |
| N_CTX | 2048 | 컨텍스트 길이 |
| N_THREADS | 4 | CPU 스레드 수 |

---

## 모델 스펙

| 항목 | 값 |
|------|-----|
| 모델 | TinyLlama-1.1B-Chat |
| 파일 크기 | ~650 MB |
| 양자화 | Q4_K_M |
| RAM 사용 | ~1.5 GB |
| Codespaces 호환 | 4코어 8GB 이상 |
=======


