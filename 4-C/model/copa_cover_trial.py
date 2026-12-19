"""Loopback-only, one-attempt COPA cover trial. The key never enters Node-RED."""
import base64
import argparse
import getpass
import stat
import warnings
import binascii
import hmac
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import re
import struct
import urllib.error
import urllib.request
import zlib

URL = "https://copa.codyssey.kr/api/v1/images"
ARTICLE = {
    "article_id": "3188119",
    "day": "2026-12-19",
    "source": "https://www.msit.go.kr/bbs/view.do?sCode=user&bbsSeqNo=94&nttSeqNo=3188119",
}
PROMPT = (
    "Square editorial cover for a Korean public-science article about searching patents by function. "
    "One half-open brushed-metal hinge and its matching graphite drawing at the same angle on ivory drafting paper. "
    "The hinge pivot is the focal point, under warm side light. Keep it legible at 180px. "
    "No labels, lettering, logos, fake search interface, official seal or symbols for success."
)
LIMIT = 9 * 1024 * 1024
TOKEN = re.compile(r"[A-Za-z0-9._~+/-]{24,256}={0,2}", re.ASCII)


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def request_cover(key, encoded):
    req = urllib.request.Request(URL, data=encoded, method="POST", headers={
        "Authorization": "Bearer " + key,
        "Content-Type": "application/json", "Accept": "application/json",
    })
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect())
    with opener.open(req, timeout=150) as reply:
        if reply.status != 200 or reply.headers.get_content_type() != "application/json":
            raise ValueError("unexpected response")
        data = reply.read(LIMIT + 1)
    if len(data) > LIMIT:
        raise ValueError("response too large")
    return json.loads(data)


def original_png(response):
    images = response["result"]["images"]
    if not isinstance(images, list) or len(images) != 1:
        raise ValueError("expected one image")
    value = images[0]["b64_json"]
    if not isinstance(value, str) or len(value) > LIMIT:
        raise ValueError("expected image bytes")
    data = base64.b64decode(value, validate=True)
    if len(data) < 45 or data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("expected PNG")
    if data[8:16] != b"\x00\x00\x00\x0dIHDR" or struct.unpack(">II", data[16:24]) != (1024, 1024):
        raise ValueError("unexpected dimensions")
    offset, image_data = 8, False
    while offset + 12 <= len(data):
        size, kind = struct.unpack_from(">I4s", data, offset)
        end = offset + size + 12
        if end > len(data) or zlib.crc32(data[offset + 4:end - 4]) != struct.unpack_from(">I", data, end - 4)[0]:
            raise ValueError("invalid PNG chunk")
        if kind == b"IDAT":
            image_data = image_data or size > 0
        if kind == b"IEND":
            if size == 0 and image_data and end == len(data):
                return value
            break
        offset = end
    raise ValueError("incomplete PNG")


class Trial:
    def __init__(self, key, token, ledger, fetch=request_cover):
        if not TOKEN.fullmatch(key) or not TOKEN.fullmatch(token) or key == token:
            raise ValueError("missing or invalid trial credentials")
        self.key, self.token = key, token
        self.ledger, self.fetch = Path(ledger), fetch

    def run(self, metadata):
        if metadata != ARTICLE:
            return 422, {"error": "public_article_only"}
        try:
            fd = os.open(self.ledger, os.O_CREAT | os.O_EXCL | os.O_WRONLY | os.O_NOFOLLOW, 0o600)
        except OSError:
            return 409, {"error": "used_or_unavailable_check_provider_usage"}
        # Reserve before sending: on interruption, never automatically issue another POST.
        with os.fdopen(fd, "w") as f:
            f.write("dispatched_or_uncertain\n")
            f.flush()
            os.fsync(f.fileno())
        encoded = json.dumps({
            "model": "gpt-image-2",
            "prompt": PROMPT,
            "size": "1024x1024",
            "response_format": "b64_json",
        }, ensure_ascii=False).encode("utf-8")
        try:
            img = original_png(self.fetch(self.key, encoded))
        except urllib.error.HTTPError as e:
            return (429 if e.code == 429 else 502), {"error": "provider_rejected_check_usage"}
        except (OSError, ValueError, TypeError, KeyError, AttributeError, IndexError, binascii.Error):
            return 502, {"error": "image_unconfirmed_check_provider_usage"}
        return 200, {"images": [img]}


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *_):
        pass

    def emit(self, status, data):
        body = json.dumps(data, separators=(",", ":")).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        trial = self.server.trial
        if self.path != "/trial/cover" or self.headers.get("Origin") is not None:
            return self.emit(404, {"error": "route"})
        token = self.headers.get("X-AIGO-Trial", "")
        if not hmac.compare_digest(token.encode("utf-8"), trial.token.encode("utf-8")):
            return self.emit(403, {"error": "local_trial_auth"})
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 1 <= length <= 1024 or self.headers.get_content_type() != "application/json":
                raise ValueError()
            meta = json.loads(self.rfile.read(length))
        except (ValueError, OSError):
            return self.emit(400, {"error": "request_shape"})
        self.emit(*trial.run(meta))


ENV_FILE = Path(__file__).resolve().parents[1] / ".env"
KEY_VAR = "CODY_COPA_KEY"


def local_key(path=None):
    path = ENV_FILE if path is None else path
    try:
        fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    except FileNotFoundError:
        return ""
    with os.fdopen(fd, encoding="utf-8") as reader:
        info = os.fstat(reader.fileno())
        if (not stat.S_ISREG(info.st_mode) or info.st_uid != os.getuid()
                or info.st_mode & 0o077 or info.st_nlink != 1 or info.st_size > 4096):
            raise ValueError("unsafe local key file")
        values = []
        for line in reader.read(4097).splitlines():
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            name, sep, value = line.partition("=")
            if sep and name.strip() == KEY_VAR:
                values.append(value.strip())
        if len(values) != 1 or not TOKEN.fullmatch(values[0]):
            raise ValueError("invalid local key file")
        return values[0]


def save_key(key, path=None):
    if not TOKEN.fullmatch(key):
        raise ValueError("invalid key format")
    path = ENV_FILE if path is None else path
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as stream:
        stream.write(f"{KEY_VAR}={key}\n")


def setup_key():
    import sys
    if ENV_FILE.exists() or ENV_FILE.is_symlink():
        raise SystemExit("기존 4-C/.env는 그대로 뒀어.")
    if not sys.stdin.isatty() or not sys.stderr.isatty():
        raise SystemExit("키 설정은 맥 터미널에서 실행해 줘.")
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("error", getpass.GetPassWarning)
            key = getpass.getpass("네이토 API 키 (화면에 표시되지 않음): ").strip()
        save_key(key)
    except (ValueError, OSError, EOFError, KeyboardInterrupt, getpass.GetPassWarning):
        raise SystemExit("키를 저장하지 못했어. 입력과 파일 권한을 확인해 줘.") from None
    print("4-C/.env에 저장했어. 네이토에는 요청하지 않았어.")


def main():
    parser = argparse.ArgumentParser(description="AIGO 4-C 네이토 표지 브리지")
    parser.add_argument("--setup-key", action="store_true", help="로컬 키만 저장하고 종료")
    if parser.parse_args().setup_key:
        return setup_key()
    if os.environ.get("C_COPA_ENABLE_ONE") != "approved":
        raise SystemExit("실사용 승인 전에는 COPA 시험 서버를 시작할 수 없습니다.")
    folder = Path(os.environ.get("XDG_STATE_HOME", Path.home() / ".local/state")) / "aigo-4c"
    try:
        key = os.environ.get(KEY_VAR) or local_key() or os.environ.get("C_COPA_KEY", "")
        trial = Trial(key, os.environ.get("C_COPA_BRIDGE_TOKEN", ""),
                      folder / "copa-3188119-attempt.lock")
        folder.mkdir(parents=True, exist_ok=True, mode=0o700)
    except (ValueError, OSError):
        raise SystemExit("4-C/.env의 CODY_COPA_KEY, 파일 권한과 로컬 요청 인증값을 확인하세요.") from None
    with ThreadingHTTPServer(("127.0.0.1", 18955), Handler) as server:
        server.trial = trial
        server.serve_forever()


if __name__ == "__main__":
    main()
