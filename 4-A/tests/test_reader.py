"""Synthetic fixtures only. These tests make no HTTP requests."""
import hashlib
import io
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from xml.etree import ElementTree as ET

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "reader"))
import collect
import records as src

STAMP = "2027-01-01T09:30:00+09:00"
ROBOTS = src.ORIGIN + "/robots.txt"
SECOND = src.meeting_url("meeting_all", 20)


def detail(num="1171", title="가상 분과 회의", menu="sub_meet", text="가상<br>기록"):
    return json.dumps(dict(brd=dict(num=num, title=title, menu_id=menu,
                                    write_dt="2026-12-30", cont=text))).encode()


def rss(*items):
    entries = "".join(
        f"<item><title>{title}</title><link>https://www.msit.go.kr/bbs/view.do?"
        f"bbsSeqNo=94&amp;nttSeqNo={num}</link><pubDate>2026.12.31</pubDate></item>"
        for num, title in items)
    return ("<rss><channel>" + entries + "</channel></rss>").encode()


class Reader(unittest.TestCase):
    def setUp(self):
        if os.getenv("AIGO_TEST_OUTPUT"):
            self.root = Path(os.environ["AIGO_TEST_OUTPUT"]) / self._testMethodName
        else:
            temporary = tempfile.TemporaryDirectory()
            self.addCleanup(temporary.cleanup)
            self.root = Path(temporary.name)
        self.stamp = STAMP
        self.calls = []
        self.fixtures = {
            src.MSIT: rss((1, "AI 안내"), (2, "RAIL 공지"), (1, "AI 안내")),
            ROBOTS: b"User-agent: *\nAllow: /",
            src.HOME: b'{"mainData":{"links":[{"url":"/operation/meeting_all_view.html?num=20"}]}}',
            src.SEED: detail(),
            SECOND: detail("20", "가상 전체 회의", "full_meet"),
        }

    def transport(self, url, accept):
        self.calls.append(url)
        value = self.fixtures[url]
        if isinstance(value, Exception):
            raise value
        if isinstance(value, tuple):
            return *value, self.stamp
        return 200, value, self.stamp

    def snapshot(self, name="one", previous=None):
        root = self.root / name
        result = collect.collect(root, previous, self.transport, delay=0)
        self.assertEqual(result, json.loads((root / "manifest.json").read_bytes()))
        return result

    def test_two_feeds_and_hashes(self):
        d = self.snapshot()
        self.assertEqual(d["official"], dict(state="ok", count=2, duplicates=1, ai_titles=1))
        self.assertEqual(d["council"]["count"], 2)
        self.assertEqual(d["personal"]["count"], 3)
        self.assertEqual(len({i["url"] for i in d["items"]}), 4)
        self.assertEqual(d["items"][0]["feeds"], ["official", "meetings"])
        self.assertEqual(d["items"][1]["feeds"], ["official"])
        self.assertEqual(d["items"][0]["source_date"], "2026-12-31")
        self.assertEqual(d["items"][0]["observed_at"], STAMP)
        for receipt in d["requests"]:
            body = (self.root / "one" / receipt["path"]).read_bytes()
            self.assertEqual(body, self.fixtures[receipt["url"]])
            self.assertEqual(receipt["sha256"], hashlib.sha256(body).hexdigest())
        self.assertEqual((self.root / "one/minutes/sub-1171.md").read_text(), "가상\n기록")
        entries = ET.parse(self.root / "one/rss/personal.xml").findall("./channel/item")
        self.assertEqual(len({e.findtext("guid") for e in entries}), 3)
        self.assertEqual(entries[0].findtext("{http://purl.org/dc/elements/1.1/}date"), "2026-12-31")

    def test_official_failures_keep_minutes(self):
        for n, problem in enumerate([(503, b"busy"), TimeoutError(), b"<html/>", b"<rss>", rss(),
                                     rss((1, "AI"), (1, "changed")), rss((1, "AI"), ("bad", "invalid")),
                                     b'<?xml version="1.0" encoding="unknown"?><rss/>']):
            with self.subTest(case=n):
                self.fixtures[src.MSIT] = problem
                d = self.snapshot(str(n))
                self.assertEqual(d["official"], dict(state="failed", count=None))
                self.assertEqual(d["council"]["count"], 2)
                self.assertEqual(d["personal"]["state"], "partial")
                self.assertIsNone(d["personal"]["count"])
                self.assertEqual(d["personal"]["received"], 2)
                self.assertTrue(all(i["feeds"] == ["meetings"] for i in d["items"]))

    def test_robots_policy_or_empty_index_keeps_ministry(self):
        for n, (url, problem) in enumerate([(ROBOTS, b"User-agent: *\nDisallow: /"),
                                            (ROBOTS, (403, b"denied")), (src.HOME, b'{"mainData":{}}')]):
            self.fixtures[url] = problem
            d = self.snapshot(str(n))
            self.assertNotIn(src.SEED, self.calls)
            if url == ROBOTS:
                self.assertNotIn(src.HOME, self.calls)
            self.assertEqual(d["official"]["count"], 2)
            self.assertIsNone(d["council"]["count"])
            self.assertEqual(d["personal"]["received"], 1)
            self.fixtures[ROBOTS] = b"User-agent: *\nAllow: /"

    def test_both_fail_without_empty_feed(self):
        self.fixtures.update({src.MSIT: (429, b""), ROBOTS: TimeoutError()})
        d = self.snapshot()
        for key in ("official", "council", "personal"):
            self.assertEqual(d[key]["state"], "failed")
            self.assertIsNone(d[key]["count"])
        self.assertFalse((self.root / "one/rss/personal.xml").exists())

    def test_failed_detail_pending_then_retry(self):
        for n, problem in enumerate([detail("999"), detail(text=""), detail(title="\x00분과"),
                                     (503, b"busy"), b"not JSON"]):
            self.fixtures[src.SEED] = problem
            d = self.snapshot(str(n))
            self.assertEqual(d["council"]["pending"], [src.SEED])
            self.assertEqual(d["council"]["state"], "partial")
            self.assertIsNone(d["council"]["count"])
            self.assertEqual(d["council"]["received"], 1)
        self.stamp = "2027-01-02T09:30:00+09:00"
        self.fixtures[src.SEED] = detail()
        new = self.snapshot("retry", self.root / "4/manifest.json")
        self.assertEqual(new["council"]["pending"], [])
        self.assertEqual(new["first_seen"][SECOND], STAMP)
        self.assertEqual(new["first_seen"][src.SEED], self.stamp)
        self.assertEqual(len(new["first_seen"]), 4)
        self.assertTrue(all(row["observed_at"] == self.stamp for row in new["items"]))

    def test_excludes_other_committees(self):
        self.fixtures[src.SEED] = detail(title="가상 특별위원회")
        d = self.snapshot()
        self.assertEqual(d["council"]["skipped"], 1)
        self.assertEqual(d["council"]["count"], 1)

    def test_bounded_queue_resumes_before_rechecking_old_posts(self):
        links = []
        for num in range(1, 41):
            url = src.meeting_url("meeting_all", num)
            links.append({"url": url.removeprefix(src.ORIGIN)})
            self.fixtures[url] = detail(str(num), "가상 전체 회의", "full_meet")
        self.fixtures[src.HOME] = json.dumps({"mainData": {"links": links * 2}}).encode()
        first = self.snapshot()
        self.assertEqual(first["council"]["attempted"], 38)
        self.assertEqual(len(set(first["council"]["pending"])), 3)
        self.assertEqual(len(self.calls), len(set(self.calls)))
        self.calls.clear()
        self.stamp = "2027-01-02T09:30:00+09:00"
        new = self.snapshot("second", self.root / "one/manifest.json")
        self.assertEqual(self.calls[4:7], first["council"]["pending"])
        self.assertEqual(len(new["first_seen"]), 43)
        self.assertEqual(new["first_seen"][src.SEED], STAMP)

    def test_no_overwrite_or_git_output(self):
        self.snapshot()
        with self.assertRaises(FileExistsError):
            self.snapshot()
        with self.assertRaises(ValueError):
            collect.collect(Path(__file__).parent / "private", transport=self.transport)
        self.assertEqual(len(self.calls), 5)

    def test_fetch_headers_and_short_read(self):
        for length in ("3", "4"):
            response = io.BytesIO(b"abc")
            response.status, response.headers = 200, {"Content-Length": length}
            with patch("urllib.request.OpenerDirector.open", return_value=response) as send:
                if length == "3":
                    self.assertEqual(collect.fetch(src.MSIT, collect.RSS)[:2], (200, b"abc"))
                else:
                    with self.assertRaises(ValueError):
                        collect.fetch(src.MSIT, collect.RSS)
                req = send.call_args.args[0]
                self.assertEqual(req.get_header("User-agent"), "PersonalMeetingReader")
                self.assertEqual(req.get_header("Accept"), "application/rss+xml, application/xml, text/xml")
                self.assertEqual(send.call_args.kwargs["timeout"], 18)


if __name__ == "__main__":
    unittest.main()
