"""Fetch the text-only Qwen3.5 GGUF for the local Node-RED example."""
import os
import sys
from pathlib import Path
from prepare_image import fetch

FILENAME = "Qwen3.5-4B-Q4_K_M.gguf"
URL = ("https://huggingface.co/unsloth/Qwen3.5-4B-GGUF/resolve/"
       "e87f176479d0855a907a41277aca2f8ee7a09523/" + FILENAME)
SHA256 = "00fe7986ff5f6b463e62455821146049db6f9313603938a70800d1fb69ef11a4"

if __name__ == "__main__":
    folder = Path(sys.argv[1])
    folder.mkdir(parents=True, exist_ok=True)
    fetch(folder / FILENAME, URL, 2740937888, SHA256)
    print("글 모델을 확인했습니다.")
