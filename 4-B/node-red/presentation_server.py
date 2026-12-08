"""'npm run present'로 RSS 발표와 두 피드 원문을 내 컴퓨터에서 연다."""

import os
import stat
from functools import partial
from http.client import HTTPException
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Lock
from time import monotonic
from urllib.error import HTTPError, URLError
from urllib.request import HTTPRedirectHandler, ProxyHandler, Request, build_opener
from xml.etree import ElementTree


PROJECT = Path(__file__).resolve().parents[1]
SLIDES = PROJECT / "docs/rss-briefing.html"
PERSONAL_DATA = PROJECT.parent / "unuse/4-runtime/personal-feed"
OFFICIAL = "https://www.msit.go.kr/user/rss/rss.do?bbsSeqNo=94"
PERSONAL = "http://127.0.0.1:18766/feed.xml"
MAX_BYTES = 4 * 1024 * 1024
TEXT = "text/plain; charset=utf-8"
XML = "application/xml; charset=utf-8"


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


WEB = build_opener(NoRedirect())
LOOPBACK = build_opener(ProxyHandler({}), NoRedirect())


def read_remote(url, opener):
    request = Request(url, headers={
        "Accept": "application/rss+xml, application/xml, text/xml",
        "Accept-Encoding": "identity",
        "User-Agent": "PersonalMeetingReader",
    })
    deadline = monotonic() + 15
    with opener.open(request, timeout=6) as response:
        if response.status != 200:
            raise ValueError("원본이 HTTP 200 응답을 반환하지 않았다.")
        length = response.headers.get("Content-Length")
        expected = int(length) if length is not None else None
        if expected is not None and not 0 <= expected <= MAX_BYTES:
            raise ValueError("원본의 길이가 열람 한도를 벗어났다.")
        data = bytearray()
        while True:
            if monotonic() >= deadline:
                raise TimeoutError
            chunk = response.read1(min(65536, MAX_BYTES + 1 - len(data)))
            if not chunk:
                break
            data.extend(chunk)
            if len(data) > MAX_BYTES:
                raise ValueError("원본이 열람 한도 4 MiB를 넘었다.")
        if expected is not None and len(data) != expected:
            raise HTTPException("응답이 예고한 길이보다 짧다.")
    return bytes(data), "upstream"


def read_copy(directory):
    # 데이터 폴더에서 발행한 public/feed.xml 일반 파일 한 개만 연다.
    public = os.open(directory / "public", os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        flags = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK
        with os.fdopen(os.open("feed.xml", flags, dir_fd=public), "rb") as feed:
            if not stat.S_ISREG(os.fstat(feed.fileno()).st_mode):
                raise ValueError("개인 RSS 사본은 일반 파일이어야 한다.")
            data = feed.read(MAX_BYTES + 1)
            if len(data) > MAX_BYTES:
                raise ValueError("사본이 열람 한도 4 MiB를 넘었다.")
            return data, "local-file"
    finally:
        os.close(public)


def read_personal():
    directory = os.environ.get("AIGO_PERSONAL_DATA")
    if directory:
        return read_copy(Path(directory))
    try:
        return read_remote(PERSONAL, LOOPBACK)
    except URLError as exc:
        if not isinstance(exc.reason, ConnectionRefusedError):
            raise
        try:
            return read_copy(PERSONAL_DATA)
        except FileNotFoundError:
            raise exc from None


class Feed:
    def __init__(self, load, ttl):
        self.load = load
        self.ttl = ttl
        self.lock = Lock()
        self.expires = 0
        self.result = None

    def read(self):
        # 여러 창을 동시에 열어도 같은 원본에 한 번만 요청한다.
        with self.lock:
            if monotonic() < self.expires:
                return self.result
            source = None
            try:
                raw, origin = self.load()
                root = ElementTree.fromstring(raw.decode("utf-8-sig"))
                if root.tag != "rss" or root.find("channel") is None:
                    raise ValueError("RSS 채널이 없다.")
                status, body, source = 200, raw, origin
            except HTTPError as exc:
                exc.close()
                status, body = 502, f"원본 RSS 서버가 HTTP {exc.code}로 응답했다.".encode()
            except (TimeoutError, URLError) as exc:
                if isinstance(getattr(exc, "reason", exc), TimeoutError):
                    status, body = 504, "원본 RSS를 기다리는 시간이 초과됐다.".encode()
                else:
                    status, body = 502, "원본 RSS 서버에 연결할 수 없다.".encode()
            except (ValueError, ElementTree.ParseError):
                status, body = 502, "원본을 열 수 없다. 4 MiB 이내의 UTF-8 RSS가 필요하다.".encode()
            except (HTTPException, OSError):
                status, body = 502, "RSS 원본이나 사본을 전부 읽지 못했다.".encode()
            self.result = status, body, source
            self.expires = monotonic() + (self.ttl if status == 200 else 10)
            return self.result


FEEDS = {
    "/msit.xml": Feed(partial(read_remote, OFFICIAL, WEB), 60),
    "/meetings.xml": Feed(read_personal, 15),
}


class Presentation(BaseHTTPRequestHandler):
    timeout = 15

    def do_HEAD(self):
        self.do_GET()

    def do_GET(self):
        source = None
        if self.path in FEEDS:
            status, body, source = FEEDS[self.path].read()
            mime = XML if status == 200 else TEXT
        elif self.path.partition("?")[0] in ("/", "/index.html"):
            try:
                status, mime = 200, "text/html; charset=utf-8"
                body = SLIDES.read_bytes().replace(
                    b"</head>", b'<meta name="rss-live-service" content="local"></head>', 1
                )
            except OSError:
                status, mime, body = 404, TEXT, "발표 파일을 열 수 없다.".encode()
        else:
            status, mime, body = 404, TEXT, "요청한 경로가 없다.".encode()
        self.send_response(status)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Cross-Origin-Resource-Policy", "same-origin")
        if mime == XML:
            self.send_header("Content-Security-Policy", "sandbox; default-src 'none'")
        if source:
            self.send_header("X-RSS-Source", source)
        self.end_headers()
        if self.command == "GET":
            self.wfile.write(body)


if __name__ == "__main__":
    try:
        port = int(os.environ.get("B_PRESENTATION_PORT") or 8784)
        if not 0 <= port <= 65535:
            raise ValueError
    except ValueError:
        raise SystemExit("B_PRESENTATION_PORT에 0부터 65535 사이의 포트 번호를 넣어야 한다.")
    with ThreadingHTTPServer(("127.0.0.1", port), Presentation) as server:
        print(f"RSS 발표  http://127.0.0.1:{server.server_port}/#feeds", flush=True)
        server.serve_forever()
