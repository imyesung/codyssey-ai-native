"""Read public meeting records and the ministry's own RSS."""
import html
import json
import re
from datetime import date
from urllib.parse import parse_qs, urljoin, urlsplit
from urllib.request import Request, urlopen
from urllib.robotparser import RobotFileParser
from xml.etree import ElementTree as ET

from lxml import html as dom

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
DOC = re.compile(r"/fileDownload/\d+\.do$|\.(?:pdf|hwpx?|docx?|pptx?|xlsx?|zip)$", re.I)


def read(url, accept):
    req = Request(url, headers={"User-Agent": AGENT, "Accept": accept})
    with urlopen(req, timeout=18) as response:
        length = response.headers.get("Content-Length")
        expected = int(length) if length is not None else None
        if expected is not None and not 0 <= expected <= MAX_RESPONSE_BYTES:
            raise ValueError("Source response length is outside the 4 MiB limit")
        data = response.read(MAX_RESPONSE_BYTES + 1)
        if len(data) > MAX_RESPONSE_BYTES:
            raise ValueError("Source response exceeds 4 MiB")
        if expected is not None and len(data) != expected:
            raise ValueError("Source response length differs from Content-Length")
        return data


def council_policy():
    rp = RobotFileParser()
    rp.parse(read(ORIGIN + "/robots.txt", "text/plain").decode("utf-8-sig").splitlines())
    return rp


def council_json(url, policy):
    if not policy.can_fetch(AGENT, url):
        raise ValueError("Publication rules exclude " + url)
    return json.loads(read(url, "application/json"))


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
    return " ".join(str(text or "").split())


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


def material_url(href):
    target = urlsplit(urljoin(ORIGIN, href))
    if target.scheme == "https" and target.hostname in {"www.aikorea.go.kr", "aikorea.go.kr"} and DOC.search(target.path):
        return target._replace(netloc="www.aikorea.go.kr", fragment="").geturl()
    return ""


def document_links(content, files, meeting_id, markdown):
    links = {}
    for a in content.xpath(".//a[@href]"):
        url = material_url(a.get("href"))
        if not url:
            continue
        rows = a.xpath('ancestor::*[contains(concat(" ",normalize-space(@class)," ")," file_row ")][1]')
        names = rows[0].xpath('.//*[contains(concat(" ",normalize-space(@class)," ")," file_title ")]') if rows else []
        fmt = clean(a.text_content())
        label = clean(names[0].text_content()).strip("📂📰 ") if names else ""
        links[url] = f"{label} ({fmt})" if label and fmt else label or fmt or urlsplit(url).path.split("/")[-1]
    for label, href in re.findall(r"(?<!!)\[([^]\n]+)\]\(<?((?:https?://|/)[^\s)>]+)>?\)", markdown):
        url = material_url(href)
        if url:
            links.setdefault(url, clean(label))
    for f in files:
        if str(f.get("tpl_seq")) == meeting_id and str(f.get("num", "")).isdigit() and f.get("file_org"):
            links[f"{ORIGIN}/web/board/fileDownload/{f['num']}.do"] = clean(f["file_org"])
    return links


def agenda_items(text, content):
    if text.lstrip().startswith("<"):
        readable = dom.fragment_fromstring(dom.tostring(content, encoding="unicode"), create_parent="div")
        for element in readable.xpath(".//style|.//script"):
            element.drop_tree()
        for element in readable.xpath(".//br|.//p|.//div|.//li"):
            element.tail = "\n" + (element.tail or "")
        text = readable.text_content().replace("\xa0", " ")
    line = re.search(r"(?m)^\s*(?:[-*]\s*)?\*{0,2}(?:주요\s*)?안\s*건\*{0,2}\s*[:：]\s*(.+)$", text)
    if line and "<" not in line[1]:
        parts = re.split(r"(?:^|(?:[,;，]\s*|\s+))\d+\\?[.)]\s*", line[1])
        topics = [clean(p).rstrip(",") for p in parts if clean(p) and not re.fullmatch(r"총?\s*\d+\s*건", clean(p))]
        if topics:
            return topics[:8]
    nodes = content.xpath('//*[contains(concat(" ",normalize-space(@class)," ")," file_section_title ") '
                          'or contains(concat(" ",normalize-space(@class)," ")," file_title ")]')
    topics = []
    for node in nodes:
        m = re.match(r"^[📂\s]*안건\s*\d+[.\s:)]+(.+)", clean(node.text_content()))
        if m and m[1] not in topics:
            topics.append(m[1])
    return topics[:8]


def published_followup(text):
    # Only use a complete bullet explicitly filed under a follow-up heading.
    rows = re.findall(r"(?im)^#{2,6}\s+결정\s*및\s*후속\s*조치(?:\s*사항)?\s*\n\s*[-*]\s+([^\n]+)", text)
    for row in reversed(rows):
        line = clean(row)
        if 9 <= len(line) <= 105:
            return re.sub(r"기로 함[.]?$", "기로 했습니다.", line)
    return ""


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
    body = b.get("cont") or ""
    content = dom.fragment_fromstring(body or "<div></div>", create_parent="div")
    text = download_text(body)
    topics = agenda_items(text, content)
    files = document_links(content, payload.get("fileList") or [], num, text)
    stamp = date.fromisoformat(b.get("disp_write_dt") or b["write_dt"]).isoformat()
    slug = board.removeprefix("meeting_") + "-" + num
    short_title = re.sub(r"^\s*\([’‘']?\s*\d{2,4}\s*\.\s*\d{1,2}\s*\.\s*\d{1,2}\s*\.?\s*\)\s*", "", title)
    group = ""
    if scope == "Subcommittee":
        m = re.search(r"(?:^|\d+차\s+)([가-힣A-Za-z··ㆍ‧&\s]+?\s*분과)(?:위원회|위|\s|$)", short_title)
        if m:
            group = clean(m[1])
    data = dict(url=url, slug=slug, title=short_title or title, agency=AGENCY, scope=scope,
                group=group, date=stamp, topics=topics, files=files, minute=slug + ".md",
                followup=published_followup(text))
    if text.strip():
        minute = text
        data["minute_format"] = "original-with-html" if text.lstrip().startswith("<") else "original-markdown"
    else:
        lines = [f"# {data['title']}", "", f"{stamp} | {AGENCY}", "", f"[공식 원문]({url})"]
        if topics:
            lines.extend(["", "## 안건", ""] + [f"- {v}" for v in topics])
        if files:
            lines.extend(["", "## 공식 자료", ""] + [f"- [{name}]({link})" for link, name in files.items()])
        minute = "\n".join(lines) + "\n"
        data["minute_format"] = "source-index"
    return data, neighbors, minute


def press_releases(raw):
    root = ET.fromstring(raw)
    if root.tag != "rss" or root.find("channel") is None:
        raise ValueError("Expected the ministry RSS")
    for item in root.findall("./channel/item"):
        title = clean(html.unescape(item.findtext("title", "")))
        url = (item.findtext("link") or "").strip()
        p = urlsplit(url)
        nums = parse_qs(p.query).get("nttSeqNo", [])
        if not AI.search(title) or p.hostname != "www.msit.go.kr" or p.scheme != "https" or len(nums) != 1 or not nums[0].isdigit():
            continue
        day = date.fromisoformat(item.findtext("pubDate", "").strip().replace(".", "-")).isoformat()
        yield dict(url=url, slug="msit-" + nums[0], title=title, agency="과학기술정보통신부",
                   scope="Ministry", group="", date=day, topics=[], files={}, minute="")
