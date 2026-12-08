"""Download the pinned Docker Model Catalog edition of Qwen3-4B-Instruct-2507."""

import argparse
import hashlib
import json
import os
import time
from pathlib import Path
from urllib.request import HTTPRedirectHandler, Request, build_opener

REPO = "ai/qwen3"
TAG = "4b-instruct-2507-q4_K_M"
WEIGHT = "3605803b982cb64aead44f6c1b2ae36e3acdb41d8e46c8a94c6533bc4c67e597"
NAME = "Qwen3-4B-Instruct-2507-Q4_K_M.gguf"


class RegistryRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, *args):
        redirected = super().redirect_request(req, *args)
        if redirected and req.host != redirected.host:
            redirected.remove_header("Authorization")
        return redirected


CLIENT = build_opener(RegistryRedirect())


def download(folder):
    folder.mkdir(parents=True, exist_ok=True)
    destination = folder / NAME
    if destination.exists():
        with destination.open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() == WEIGHT:
                return destination
        raise ValueError("기존 모델의 SHA-256이 다르다.")
    host = "https://registry-1.docker.io/v2/" + REPO
    auth = "https://auth.docker.io/token?service=registry.docker.io&scope=repository:" + REPO + ":pull"
    with CLIENT.open(auth, timeout=30) as f:
        token = json.load(f)["token"]
    headers = {
        "Authorization": "Bearer " + token,
        "Accept": "application/vnd.oci.image.manifest.v1+json",
    }
    with CLIENT.open(Request(host + "/manifests/" + TAG, headers=headers), timeout=30) as f:
        manifest = json.load(f)
    target = next(l for l in manifest["layers"] if l["digest"] == "sha256:" + WEIGHT)
    tmp = destination.with_suffix(".part")
    for attempt in range(3):
        offset = tmp.stat().st_size if tmp.exists() else 0
        if offset == target["size"]:
            with tmp.open("rb") as stream:
                if hashlib.file_digest(stream, "sha256").hexdigest() == WEIGHT:
                    os.replace(tmp, destination)
                    return destination
        if offset >= target["size"]:
            offset = 0
        request = Request(
            host + "/blobs/" + target["digest"],
            headers={
                "Authorization": headers["Authorization"],
                **({"Range": f"bytes={offset}-"} if offset else {}),
            },
        )
        try:
            with CLIENT.open(request, timeout=90) as source:
                if (
                    source.status == 206
                    and source.headers.get("Content-Range")
                    != f"bytes {offset}-{target['size'] - 1}/{target['size']}"
                ):
                    raise OSError("다운로드 범위가 요청과 다르다.")
                mode = "ab" if offset and source.status == 206 else "wb"
                with tmp.open(mode) as dest:
                    while chunk := source.read(1024 * 1024):
                        dest.write(chunk)
            if tmp.stat().st_size == target["size"]:
                break
        except OSError:
            if attempt == 2:
                raise
            time.sleep(2**attempt)
    with tmp.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != WEIGHT:
            raise ValueError("다운로드한 가중치의 SHA-256이 일치하지 않는다.")
    os.replace(tmp, destination)
    return destination


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    print(download(p.parse_args().folder))
