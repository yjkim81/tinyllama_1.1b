#!/usr/bin/env python3
"""
TinyLlama GGUF 모델 다운로드 스크립트
실행: python download_model.py
"""

import os
import sys
import urllib.request

MODEL_DIR  = "./models"
MODEL_FILE = "tinyllama-1.1b-chat-v1.0.Q4_K_M.gguf"
MODEL_URL  = (
    "https://huggingface.co/TheBloke/TinyLlama-1.1B-Chat-v1.0-GGUF"
    "/resolve/main/tinyllama-1.1b-chat-v1.0.Q4_K_M.gguf"
)

def download():
    os.makedirs(MODEL_DIR, exist_ok=True)
    dest = os.path.join(MODEL_DIR, MODEL_FILE)

    if os.path.exists(dest):
        size_mb = os.path.getsize(dest) / 1024 / 1024
        print(f"✅ 이미 존재: {dest} ({size_mb:.1f} MB)")
        return

    print(f"⬇️  다운로드 중: {MODEL_URL}")
    print(f"   저장 위치: {dest}")
    print("   (약 650MB, 잠시 기다려 주세요...)\n")

    def progress(count, block_size, total_size):
        pct = count * block_size * 100 // total_size
        bar = "█" * (pct // 5) + "░" * (20 - pct // 5)
        sys.stdout.write(f"\r  [{bar}] {pct}%")
        sys.stdout.flush()

    urllib.request.urlretrieve(MODEL_URL, dest, reporthook=progress)
    print(f"\n✅ 다운로드 완료: {dest}")

if __name__ == "__main__":
    download()
