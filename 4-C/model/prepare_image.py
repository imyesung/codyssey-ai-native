"""Install only the two verified image assets used by the CPU example."""
import hashlib
import os
import platform
import sys
import time
import zipfile
from pathlib import Path
from urllib.request import Request, urlopen

RELEASE = "https://github.com/leejet/stable-diffusion.cpp/releases/download/master-1247-bb5af6a/sd-master-bb5af6a-bin-Linux-Ubuntu-24.04-x86_64.zip"
MODEL = "https://huggingface.co/Lykon/DreamShaper/resolve/228d79cb20811466f5c5710aa91f05dabd0b8a14/DreamShaper8_LCM.safetensors"

def fetch(path, url, size, expected):
    def valid(candidate):
        if not candidate.exists() or candidate.stat().st_size != size:
            return False
        with candidate.open("rb") as source:
            return hashlib.file_digest(source, "sha256").hexdigest() == expected

    if path.exists():
        if not valid(path):
            raise ValueError(f"다른 파일이 있습니다. 별도 캐시 경로를 지정하세요. {path.name}")
        return
    temp = path.with_suffix(".partial")
    for attempt in range(4):
        try:
            offset = temp.stat().st_size if temp.exists() else 0
            if offset >= size:
                if valid(temp):
                    break
                offset = 0
            headers = {"Range": f"bytes={offset}-{size-1}"} if offset else {}
            with urlopen(Request(url, headers=headers), timeout=180) as stream:
                if stream.status == 206:
                    if stream.getheader("Content-Range") != f"bytes {offset}-{size - 1}/{size}":
                        raise OSError("요청한 파일 범위가 다릅니다.")
                elif stream.status == 200:
                    offset = 0
                else:
                    raise OSError("파일 응답을 확인하세요.")
                with temp.open("ab" if offset else "wb") as out:
                    while chunk := stream.read(2**20):
                        out.write(chunk)
                        if out.tell() > size:
                            raise ValueError("받은 파일이 공개된 크기를 초과합니다.")
            if valid(temp):
                break
        except OSError:
            if attempt == 3:
                raise
            time.sleep(1 + attempt)
    if not valid(temp):
        raise ValueError(f"SHA-256 확인 실패. {path.name}")
    os.replace(temp, path)

def install(folder):
    if platform.system() != "Linux" or platform.machine() not in ("x86_64", "AMD64"):
        raise SystemExit("이 설치 예시는 Linux x86_64용입니다. 다른 환경은 setup.md를 확인하세요.")
    folder.mkdir(mode=0o700, parents=True, exist_ok=True)
    archive = folder / "sd.zip"
    fetch(archive, RELEASE, 35377312, "4324c505189a32cffefe0317af798e6f03a172d2ae577b7bf573b9c1bde2d690")
    with zipfile.ZipFile(archive) as sources:
        for n in sources.namelist():
            name = Path(n).name
            if name == "sd-server" or ".so" in name:
                target = folder / name
                data = sources.read(n)
                if target.is_symlink() or (target.exists() and target.read_bytes() != data):
                    raise ValueError(f"기존 파일이 다릅니다. {name}")
                if not target.exists():
                    target.write_bytes(data)
                target.chmod(0o700)
    fetch(folder / "DreamShaper8_LCM.safetensors", MODEL, 2133804992,
          "a4f3e1526c5dc4fcbe342f5c410d83ae202c7a415fcefcbb92e0f93fcd0a87c3")
    print("이미지 모델과 실행 파일을 확인했습니다.")

if __name__ == "__main__":
    install(Path(sys.argv[1]))
