"""Refresh a personal RSS and archive the minutes referenced by its meeting items."""
import argparse
import hashlib
import json
import os
import re
import sys
import tempfile
import threading
import time
from collections import deque
from contextlib import contextmanager
from datetime import datetime, timezone
from email.utils import format_datetime
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from xml.etree import ElementTree as ET
from zoneinfo import ZoneInfo

import sources


ROOT = Path(os.environ.get("AIGO_PERSONAL_DATA", Path(__file__).resolve().parents[2] / "unuse/4-runtime/personal-feed"))
PORT = 18766
NS = "urn:personal-council-feed:meeting"
DC = "http://purl.org/dc/elements/1.1/"
ATOM = "http://www.w3.org/2005/Atom"
CONTENT = "http://purl.org/rss/1.0/modules/content/"
for prefix, uri in (("meeting", NS), ("dc", DC), ("atom", ATOM), ("content", CONTENT)):
    ET.register_namespace(prefix, uri)
SEOUL = ZoneInfo("Asia/Seoul")


@contextmanager
def refresh_lock(path):
    with path.open("a+b") as lock:
        if os.name == "nt":
            import msvcrt
            if lock.tell() == 0:
                lock.write(b"0")
                lock.flush()
            lock.seek(0)
            msvcrt.locking(lock.fileno(), msvcrt.LK_LOCK, 1)
        else:
            import fcntl
            fcntl.flock(lock, fcntl.LOCK_EX)
        yield


def atomic(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as f:
        temp = Path(f.name)
        try:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        except BaseException:
            temp.unlink(missing_ok=True)
            raise
    temp.replace(path)


def load(root):
    db = root / ".state.json"
    if db.exists():
        return json.loads(db.read_text())
    return {"known": {}, "pending": [], "events": {}, "last_refresh": "", "front": ""}


def observe(state, data, observed, initial):
    url = data["url"]
    known = state["known"].get(url, {})
    previous = known.get("files", {})
    first_key = data["slug"] if data["scope"] == "Ministry" else url
    original_id = hashlib.sha256((first_key + "\nfirst").encode()).hexdigest()
    original = state["events"].get(original_id)
    has_minutes = bool(data["minute"] and data.get("minute_format") != "source-index")
    additions = {key: val for key, val in data["files"].items() if key not in previous}
    if has_minutes and known.get("has_minutes") is False:
        additions[url] = "회의록 원문 (Markdown)"
    state["known"][url] = {"files": {**previous, **data["files"]}, "checked": observed,
                           "has_minutes": has_minutes or known.get("has_minutes", False)}
    if original:
        original["group"] = data["group"]
        if data["minute"]:
            original["minute_format"] = data["minute_format"]
        if not original["topics"]:
            original["topics"] = data["topics"]
        if not original.get("followup") and data.get("followup"):
            original["followup"] = data["followup"]
        if not additions:
            return
        event_type = "Materials Added"
        signature = "\n".join(sorted(additions))
    else:
        event_type = "Press Release" if data["scope"] == "Ministry" else "New Meeting"
        signature = "first"
    digest = hashlib.sha256((first_key + "\n" + signature).encode()).hexdigest()
    state["events"].setdefault(digest, {**data, "event": event_type, "observed": observed,
        "initial": initial, "files": {**data["files"], **additions}, "added": additions if original else {}})


def write_feed(root, state, base):
    doc = ET.Element("rss", version="2.0")
    chan = ET.SubElement(doc, "channel")
    def field(parent, tag, val):
        ET.SubElement(parent, tag).text = val
    field(chan, "title", "Korea AI Policy | Meeting Notes")
    field(chan, "link", base + "/")
    field(chan, "description", "국가인공지능전략위원회 공개 회의와 과기정통부 AI 보도자료를 모은 개인 피드.")
    field(chan, "language", "ko")
    ET.SubElement(chan, f"{{{ATOM}}}link", href=base + "/feed.xml", rel="self", type="application/rss+xml")
    records = sorted(state["events"].items(), key=lambda p: (p[1]["observed"], p[1]["date"], p[1]["title"]), reverse=True)
    for guid, row in records:
        item = ET.SubElement(chan, "item")
        field(item, "title", f"[{row['event']}] {row['title']}")
        field(item, "link", row["url"])
        ET.SubElement(item, "guid", isPermaLink="false").text = "urn:sha256:" + guid
        field(item, "pubDate", format_datetime(datetime.fromisoformat(row["observed"])))
        field(item, f"{{{DC}}}date", row["date"])
        field(item, f"{{{DC}}}publisher", row["agency"])
        for label in (row["event"], row["scope"], row["group"]):
            if label:
                field(item, "category", label)
        names = list(dict.fromkeys(row["added"].values())) if row["added"] else row["topics"]
        description = f"{row['agency']} | {row['date']} | {row['title']}"
        if names:
            description += "\n" + "\n".join("• " + n for n in names)
        if row.get("followup"):
            description += "\n" + row["followup"]
        field(item, "description", description)
        if row.get("minute_format") == "original-markdown" and row["event"] == "New Meeting":
            minute_file = root / "public/minutes" / row["minute"]
            if minute_file.is_file():
                sections = minute_file.read_text().partition("## 주요 논의")[2]
                statements = re.findall(r"(?m)^\s*[-*]\s+(.+)$", sections)
                if statements:
                    field(item, f"{{{CONTENT}}}encoded", description + "\n" + "\n".join(statements)[:3600])
        for key in ("event", "scope", "group", "slug", "title"):
            if row[key]:
                field(item, f"{{{NS}}}" + key, row[key])
        if row["initial"]:
            field(item, f"{{{NS}}}initialSnapshot", "true")
        for topic in row["topics"]:
            field(item, f"{{{NS}}}agenda", topic)
        if row.get("followup"):
            field(item, f"{{{NS}}}followup", row["followup"])
        for href, name in row["files"].items():
            attrs = {"href": href}
            if href in row["added"]:
                attrs["added"] = "true"
            ET.SubElement(item, f"{{{NS}}}material", attrs).text = name
        if row["minute"]:
            ET.SubElement(item, f"{{{NS}}}minutes", href=base + "/minutes/" + row["minute"], format=row["minute_format"])
    ET.indent(doc, space="  ")
    atomic(root / "public/feed.xml", ET.tostring(doc, encoding="utf-8", xml_declaration=True))


def collect_council(root, state, stamp, initial, more_seeds):
    policy = sources.council_policy()
    home = sources.listed_meetings(sources.council_json(sources.HOME, policy))
    if not home:
        raise ValueError("Empty meeting index")
    # Check new links and the last subcommittee post first. Revisit known posts in rotation.
    pending = deque(dict.fromkeys([sources.SEED, *more_seeds, *filter(None, [state["front"]]), *state["pending"]]))
    pending.extend(sorted(home - state["known"].keys()))
    previous = {sources.SEED: 4} if not state.get("sub_backfilled") else {}
    known_urls = (u for u in state["known"] if u.startswith(sources.ORIGIN + "/operation/"))
    pending.extend(sorted(known_urls, key=lambda u: state["known"][u]["checked"]))
    visited, failures = set(), []
    while pending and len(visited) < 38:
        url = pending.popleft()
        if url in visited:
            continue
        visited.add(url)
        try:
            board, _, url = sources.reference(url)
            response = sources.council_json(url, policy)
            data, neighbors, minute = sources.meeting_record(url, response)
            if data:
                path = root / "public/minutes" / data["minute"]
                raw = minute.encode("utf-8")
                if not path.is_file() or path.read_bytes() != raw:
                    atomic(path, raw)
                observe(state, data, stamp, initial)
            else:
                state["known"][url] = {"files": {}, "checked": stamp}
            if board == "meeting_sub":
                nxt = neighbors.get("nextBoard")
                if nxt and (nxt not in state["known"] or state["front"] == url):
                    pending.appendleft(nxt)
                if not nxt:
                    state["front"] = url
                prev = neighbors.get("prevBoard")
                depth = previous.get(url, 0)
                if depth and prev:
                    previous[prev] = depth - 1
                    pending.appendleft(prev)
                elif url in previous:
                    state["sub_backfilled"] = True
        except (ValueError, OSError, KeyError) as exc:
            failures.append(url)
            print(f"Source will be retried: {url} ({exc})", file=sys.stderr)
        time.sleep(0.25)
    state["pending"] = list(dict.fromkeys(failures + [u for u in pending if u not in visited]))
    return not failures


def refresh(root, base, seeds=(), check_due=False):
    root.mkdir(parents=True, exist_ok=True)
    with refresh_lock(root / ".lock"):
        state = load(root)
        now = datetime.now(timezone.utc)
        stamp = now.isoformat(timespec="seconds")
        today = now.astimezone(SEOUL).date().isoformat()
        if state.get("attempt_day") != today:
            state.update(attempt_day=today, attempts=0)
        due = state.get("last_success_day") != today and state.get("attempts", 0) < 3
        if not check_due or due:
            state["attempts"] = state.get("attempts", 0) + 1
            before = len(state["events"])
            ok = {}
            try:
                ok["council"] = collect_council(root, state, stamp, not state.get("council_initialized"), seeds)
                if ok["council"]:
                    state["council_initialized"] = True
            except (OSError, ValueError, KeyError) as exc:
                ok["council"] = False
                print("Council source will be retried:", exc, file=sys.stderr)
            try:
                rss = sources.read(sources.MSIT, "application/rss+xml, application/xml, text/xml")
                for data in sources.press_releases(rss):
                    observe(state, data, stamp, not state.get("ministry_initialized"))
                ok["ministry"] = True
                state["ministry_initialized"] = True
            except (OSError, ValueError, KeyError, ET.ParseError) as exc:
                ok["ministry"] = False
                print("Ministry source will be retried:", exc, file=sys.stderr)
            if all(ok.values()):
                state["last_success_day"] = today
            state["last_refresh"] = stamp
            atomic(root / ".state.json", json.dumps(state, ensure_ascii=False).encode())
            print(f"RSS: {len(state['events'])} items, {len(state['events']) - before} added; sources {ok}", flush=True)
        write_feed(root, state, base)


class LocalReader(SimpleHTTPRequestHandler):
    extensions_map = {**SimpleHTTPRequestHandler.extensions_map, ".xml": "application/rss+xml; charset=utf-8",
                      ".md": "text/markdown; charset=utf-8"}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("action", choices=("refresh", "serve"))
    p.add_argument("--port", type=int, default=PORT)
    p.add_argument("--sub-url", action="append", default=[], help="A public subcommittee meeting, including its num.")
    args = p.parse_args()
    seeds = []
    for value in args.sub_url:
        b, _, u = sources.reference(value)
        if b != "meeting_sub":
            p.error("--sub-url requires a subcommittee detail page")
        seeds.append(u)
    base = f"http://127.0.0.1:{args.port}"
    if args.action == "refresh":
        refresh(ROOT, base, seeds)
        return
    server = ThreadingHTTPServer(("127.0.0.1", args.port), partial(LocalReader, directory=str(ROOT / "public")))
    def tick():
        while True:
            try:
                refresh(ROOT, base, seeds, check_due=True)
                # Once a Seoul calendar day, plus bounded, hourly retries on source failure.
            except Exception as exc:
                print("Local reader will retry:", exc, file=sys.stderr, flush=True)
            time.sleep(3600)
    threading.Thread(target=tick, daemon=True).start()
    print(base + "/feed.xml", flush=True)
    server.serve_forever()


if __name__ == "__main__":
    main()
