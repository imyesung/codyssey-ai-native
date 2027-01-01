"""One private, immutable snapshot. Based on 4-B/feeds/feed.py
(blob 3102d819d47fb7947ab0e242d1a6df7bb757cec8), not the lost reader-v2.
"""
import argparse
import hashlib
import json
import os
import time
from collections import deque
from datetime import datetime
from email.utils import format_datetime
from http.client import HTTPException
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import HTTPRedirectHandler, Request, build_opener
from urllib.robotparser import RobotFileParser
from xml.etree import ElementTree as ET
from zoneinfo import ZoneInfo

import records as src

SCHEMA = "aigo-capture-v1"
RSS = "application/rss+xml, application/xml, text/xml"
KST = ZoneInfo("Asia/Seoul")
BAD_SOURCE = (ValueError, LookupError, TypeError, AttributeError, ET.ParseError, RecursionError)


def now():
    return datetime.now(KST).isoformat(timespec="milliseconds")


def digest(data):
    return hashlib.sha256(data).hexdigest()


def save(path, data):
    path.parent.mkdir(exist_ok=True, mode=0o700)
    with path.open("xb") as out:
        out.write(data)
        out.flush()
        os.fsync(out.fileno())
    if path.read_bytes() != data:
        raise OSError("Snapshot readback differs")
    return dict(path=str(path.relative_to(path.parent.parent)), sha256=digest(data), size=len(data))


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def fetch(url, accept):
    request = Request(url, headers={"User-Agent": src.AGENT, "Accept": accept})
    try:
        response = build_opener(NoRedirect()).open(request, timeout=18)
    except HTTPError as exc:
        response = exc
    with response:
        raw = response.read(src.MAX_RESPONSE_BYTES + 1)
        length = response.headers.get("Content-Length")
        if length is not None and int(length) != len(raw):
            raise ValueError("Incomplete body")
        return response.status, raw, now()


class Capture:
    def __init__(self, root, transport):
        self.root = root
        self.transport = transport
        self.requests = []

    def read(self, url, accept, name, parse, policy=None):
        entry = dict(url=url, accept=accept, status=None, error=None)
        self.requests.append(entry)
        if policy is not None and not policy.can_fetch(src.AGENT, url):
            entry.update(error="excluded")
            return None
        try:
            status, data, stamp = self.transport(url, accept)
            entry.update(status=status, observed_at=stamp)
        except (OSError, HTTPException, ValueError) as exc:
            entry.update(error=type(exc).__name__, attempted_at=now())
            return None
        if len(data) > src.MAX_RESPONSE_BYTES:
            entry.update(error="oversize")
            return None
        # Local storage errors must abort the snapshot, never appear as network failures.
        entry.update(save(self.root / "raw" / name, data))
        if status != 200:
            entry.update(error="http")
            return None
        try:
            return parse(data), stamp
        except BAD_SOURCE as exc:
            entry.update(error="invalid_" + type(exc).__name__)
            return None


def policy_for(data):
    policy = RobotFileParser()
    policy.parse(data.decode("utf-8-sig").splitlines())
    if not policy.default_entry and not policy.entries:
        raise ValueError("No robots.txt policy")
    return policy


def meeting_index(raw):
    urls = src.listed_meetings(json.loads(raw))
    if not urls:
        raise ValueError("Missing meeting links")
    return urls


def council(capture, previous, delay):
    # Keep the pinned traversal order and cap. Failed details stay in the queue.
    checked = dict(previous.get("checked", {}))
    front = previous.get("front")
    waiting = previous.get("pending", [])
    sub_backfilled = previous.get("sub_backfilled", False)
    report = dict(state="failed", count=None, checked=checked, front=front,
                  sub_backfilled=sub_backfilled, pending=waiting, failed=[], skipped=0)
    policy = capture.read(src.ORIGIN + "/robots.txt", "text/plain", "robots.txt", policy_for)
    if not policy:
        return [], report
    home = capture.read(src.HOME, "application/json", "home.json", meeting_index, policy[0])
    if not home:
        return [], report
    queue = deque(dict.fromkeys([src.SEED, *([front] if front else []), *waiting]))
    queue.extend(sorted(home[0] - checked.keys()))
    queue.extend(sorted(checked, key=checked.get))
    depth = {} if sub_backfilled else {src.SEED: 4}
    visited, rows = set(), []
    while queue and len(visited) < 38:
        board, num, url = src.reference(queue.popleft())
        if url in visited:
            continue
        if visited:
            time.sleep(delay)
        visited.add(url)
        detail = capture.read(url, "application/json", f"{board}-{num}.json",
                              lambda raw: src.meeting_record(url, json.loads(raw)), policy[0])
        if detail is None:
            report["failed"].append(url)
            continue
        (row, neighbors, minute), stamp = detail
        checked[url] = stamp
        if row:
            receipt = save(capture.root / "minutes" / (row["slug"] + ".md"), minute)
            rows.append(dict(row, observed_at=stamp, minute=receipt))
        else:
            report["skipped"] += 1
        if board == "meeting_sub":
            nxt, prev = neighbors.get("nextBoard"), neighbors.get("prevBoard")
            if nxt and (nxt not in checked or front == url):
                queue.appendleft(nxt)
            if not nxt:
                report["front"] = url
            if depth.get(url) and prev:
                depth[prev] = depth[url] - 1
                queue.appendleft(prev)
            elif url in depth:
                report["sub_backfilled"] = True
    report["pending"] = list(dict.fromkeys(report["failed"] + [u for u in queue if u not in visited]))
    report["attempted"] = len(visited)
    if report["failed"]:
        if rows:
            report.update(state="partial", received=len(rows))
    else:
        report.update(state="ok", count=len(rows))
    return rows, report


def personal_xml(rows, state):
    # Use the same first-event GUIDs as 4-B. The source date has no time of day.
    dc = "http://purl.org/dc/elements/1.1/"
    meeting = "urn:personal-council-feed:meeting"
    ET.register_namespace("dc", dc)
    ET.register_namespace("meeting", meeting)
    rss = ET.Element("rss", version="2.0")
    channel = ET.SubElement(rss, "channel")
    ET.SubElement(channel, "title").text = "AIGO 개인 RSS" + (" (일부 수집)" if state == "partial" else "")
    ET.SubElement(channel, "link").text = src.ORIGIN
    ET.SubElement(channel, "description").text = "위원회 공개 회의록과 과기정통부 AI 보도자료"
    for row in rows:
        item = ET.SubElement(channel, "item")
        press = row["scope"] == "Ministry"
        key = row["slug"] if press else row["url"]
        event = "Press Release" if press else "New Meeting"
        ET.SubElement(item, "title").text = f"[{event}] " + row["title"]
        ET.SubElement(item, "link").text = row["url"]
        ET.SubElement(item, "guid", isPermaLink="false").text = "urn:sha256:" + digest((key + "\nfirst").encode())
        ET.SubElement(item, "pubDate").text = format_datetime(datetime.fromisoformat(row["first_seen"]))
        ET.SubElement(item, f"{{{dc}}}date").text = row["source_date"]
        ET.SubElement(item, f"{{{dc}}}publisher").text = "과학기술정보통신부" if press else src.AGENCY
        ET.SubElement(item, f"{{{meeting}}}event").text = event
        for key in ("slug", "scope", "title"):
            ET.SubElement(item, f"{{{meeting}}}" + key).text = row[key]
    return ET.tostring(rss, encoding="utf-8", xml_declaration=True)


def collect(root, previous=None, transport=fetch, delay=0.25):
    root = root.resolve()
    if any((p / ".git").exists() for p in [root, *root.parents]):
        raise ValueError("Use a private directory outside Git")
    prior = {}
    if previous:
        prior = json.loads(previous.read_bytes())
        if prior["schema"] != SCHEMA:
            raise ValueError("Unexpected previous snapshot")
    root.mkdir(mode=0o700, parents=True, exist_ok=False)
    capture = Capture(root, transport)
    releases = capture.read(src.MSIT, RSS, "official.xml", src.press_releases)
    official = dict(state="failed", count=None)
    items = []
    if releases:
        (items, duplicates), stamp = releases
        for row in items:
            row["observed_at"] = stamp
        official.update(state="ok", count=len(items), duplicates=duplicates,
                        ai_titles=sum("meetings" in row["feeds"] for row in items))
    minutes, report = council(capture, prior.get("council", {}), delay)
    items.extend(minutes)
    first = prior.get("first_seen", {})
    for row in items:
        row["first_seen"] = first.setdefault(row["url"], row["observed_at"])
    selected = [row for row in items if "meetings" in row["feeds"]]
    ok = official["state"] == report["state"] == "ok"
    state = "ok" if ok else "partial" if selected else "failed"
    personal = dict(state=state, count=len(selected) if ok else None)
    if selected or ok:
        xml = personal_xml(selected, state)
        ET.fromstring(xml)
        receipt = save(root / "rss" / "personal.xml", xml)
        personal.update(received=len(selected), **receipt)
    result = dict(schema=SCHEMA, generated_at=now(), official=official, council=report,
                  personal=personal, items=items, first_seen=first, requests=capture.requests)
    save(root / "manifest.json", (json.dumps(result, ensure_ascii=False, indent=2) + "\n").encode())
    return result


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("output", type=Path, help="New private directory outside the repository")
    cli.add_argument("--previous", type=Path, help="Previous private manifest.json")
    args = cli.parse_args()
    os.umask(0o077)
    snapshot = collect(args.output, args.previous)
    for key in ("official", "council", "personal"):
        source = snapshot[key]
        print(key, source["state"], source["count"])
    print("pending", len(snapshot["council"]["pending"]))
    raise SystemExit(0 if snapshot["personal"]["state"] == "ok" else 1)
