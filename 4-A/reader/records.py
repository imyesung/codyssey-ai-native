"""AIGO snapshot parser, adapted from 4-B/feeds/sources.py
(blob 5bd03ef601843c7d8765a30565ea7f654d2497ea). No live 4-B imports.
"""
import html
import re
from datetime import date
from urllib.parse import parse_qs, urljoin, urlsplit
from xml.etree import ElementTree as ET

ORIGIN = "https://www.aikorea.go.kr"
HOME = ORIGIN + "/web/main.do"
MSIT = "https://www.msit.go.kr/user/rss/rss.do?bbsSeqNo=94"
AGENCY = "국가인공지능전략위원회"
AGENT = "PersonalMeetingReader"
MAX_RESPONSE_BYTES = 4 * 1024 * 1024
BOARDS = {
    "meeting_all": ("Plenary", "full_meet"),
    "meeting_sub": ("Subcommittee", "sub_meet"),
    "meeting_operation": ("Steering Committee", "operate_meet"),
    "meeting_caio": ("CAIO Council", "caio_meet"),
}
SEED = ORIGIN + "/operation/meeting_sub_view.html?num=1171"
AI = re.compile(r"인공\s*지능|(?<![A-Za-z])AI(?![A-Za-z])", re.I)


def meeting_url(board, num):
    if board not in BOARDS or not re.fullmatch(r"[1-9]\d{0,9}", str(num)):
        raise ValueError("Invalid meeting reference")
    return f"{ORIGIN}/operation/{board}_view.html?num={num}"


def reference(url):
    parsed = urlsplit(urljoin(ORIGIN, url))
    match = re.fullmatch(r"/operation/(meeting_\w+)_view\.html", parsed.path)
    if parsed.scheme != "https" or parsed.hostname not in {"aikorea.go.kr", "www.aikorea.go.kr"} or not match:
        raise ValueError("Unexpected meeting link")
    board = match[1]
    nums = parse_qs(parsed.query).get("num", [])
    if len(nums) != 1:
        raise ValueError("Missing meeting number")
    return board, nums[0], meeting_url(board, nums[0])


def listed_meetings(data):
    return {reference(row["url"])[2] for rows in data["mainData"].values() if isinstance(rows, list)
            for row in rows if isinstance(row, dict) and
            re.fullmatch(r"/operation/meeting_(?:all|caio|operation|sub)_view\.html\?num=\d+", row.get("url", ""))}


def clean(text):
    title = " ".join(text.split())
    if not title or re.search(r"[\x00-\x1f\ud800-\udfff\ufffe\uffff]", title):
        raise ValueError("Invalid RSS title")
    return title


def download_text(body):
    # Match renewMdText / renewDecode, including textarea newline normalization.
    s = re.sub(r"<br\s*/?>", "\n", body.replace("\r\n", "\n").replace("\r", "\n"), flags=re.I)
    s = re.sub(r"&nbsp;|&#160;|&#xA0;", " ", s, flags=re.I)
    for entity in ("lt", "gt", "quot", "#34", "apos", "#39", "mdash", "ndash", "hellip",
                   "ldquo", "rdquo", "lsquo", "rsquo"):
        s = s.replace("&" + entity + ";", html.unescape("&" + entity + ";"))
    s = re.sub(r"&#(\d+);", lambda m: chr(int(m[1]) % 65536), s)
    s = re.sub(r"&#x([\da-f]+);", lambda m: chr(int(m[1], 16) % 65536), s, flags=re.I)
    return s.replace("&amp;", "&").encode("utf-16-le", errors="surrogatepass").decode("utf-16-le", errors="replace")


def press_releases(raw):
    """Validate the whole official channel before applying the personal filter."""
    root = ET.fromstring(raw)
    items = root.findall("./channel/item")
    if root.tag != "rss" or len(root.findall("channel")) != 1 or not items:
        raise ValueError("Missing ministry RSS or empty channel")
    rows = {}
    for item in items:
        title = clean(html.unescape(item.findtext("title", "")))
        link = (item.findtext("link") or "").strip()
        p = urlsplit(link)
        query = parse_qs(p.query, keep_blank_values=True)
        ids = query.get("nttSeqNo", [])
        if (p.scheme != "https" or p.netloc != "www.msit.go.kr"
                or p.path != "/bbs/view.do" or query.get("bbsSeqNo") != ["94"]
                or len(ids) != 1 or not re.fullmatch("[0-9]+", ids[0])):
            raise ValueError("Invalid ministry item")
        day = date.fromisoformat(item.findtext("pubDate", "").strip().replace(".", "-"))
        url = "https://www.msit.go.kr/bbs/view.do?sCode=user&bbsSeqNo=94&nttSeqNo=" + ids[0]
        feeds = ["official", "meetings"] if AI.search(title) else ["official"]
        record = dict(url=url, slug="msit-" + ids[0], title=title, scope="Ministry",
                      source_date=day.isoformat(), feeds=feeds)
        if rows.setdefault(url, record) != record:
            raise ValueError("Conflicting duplicate ministry item")
    return list(rows.values()), len(items) - len(rows)


def meeting_record(url, payload):
    board, num, url = reference(url)
    scope, expected = BOARDS[board]
    b = payload["brd"]
    if b.get("menu_id") != expected or str(b.get("num")) != num:
        raise ValueError("Meeting identity did not match its public link")
    neighbors = {}
    for direction in ("prevBoard", "nextBoard"):
        row = payload.get(direction)
        if row and row.get("num"):
            neighbors[direction] = meeting_url(board, row["num"])
    title = clean(html.unescape(b["title"]))
    if board == "meeting_sub" and ("분과" not in title or re.search(r"특별위원회|특위|\bTF\b|전담반", title, re.I)):
        return None, neighbors, None
    text = download_text(b.get("cont") or "")
    if not text.strip():
        raise ValueError("No minutes yet")
    stamp = date.fromisoformat(b.get("disp_write_dt") or b["write_dt"]).isoformat()
    slug = board.removeprefix("meeting_") + "-" + num
    short = re.sub(r"^\s*\([’‘']?\s*\d{2,4}\s*\.\s*\d{1,2}\s*\.\s*\d{1,2}\s*\.?\s*\)\s*", "", title)
    return dict(url=url, slug=slug, title=short or title, scope=scope,
                source_date=stamp, feeds=["meetings"]), neighbors, text.encode("utf-8")
