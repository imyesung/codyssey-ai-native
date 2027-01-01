"""Offline fixtures for the actual inline Actions step. No feed data needed."""
import io
import json
import textwrap
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError

WORKFLOW = Path(__file__).resolve().parents[2] / ".github/workflows/aigo-rss-network-check.yml"
YAML = WORKFLOW.read_text(encoding="utf-8")
STEP = compile(textwrap.dedent(YAML.split("run: |\n", 1)[1]), str(WORKFLOW), "exec")
RSS = "https://www.msit.go.kr/user/rss/rss.do?bbsSeqNo=94"
ROBOTS = "https://www.aikorea.go.kr/robots.txt"
HOME = "https://www.aikorea.go.kr/web/main.do"
ACCEPT = {RSS: "application/rss+xml, application/xml, text/xml", ROBOTS: "text/plain", HOME: "application/json"}
FIXTURES = {
    RSS: (b"<rss><channel><item><title>PRIVATE</title><link>https://www.msit.go.kr/bbs/view.do?nttSeqNo=1"
          b"</link><pubDate>2026.12.01</pubDate></item></channel></rss>"),
    ROBOTS: b"User-agent: *\nAllow: /",
    HOME: b'{"mainData":{"example":[{"url":"/operation/meeting_all_view.html?num=1"}]}}',
}


def replay(fixtures):
    requests = []

    def fake_open(opener, request, timeout):
        url = request.full_url
        requests.append((url, request.get_header("User-agent"), request.get_header("Accept"), timeout))
        payload = fixtures[url]
        if isinstance(payload, Exception):
            raise payload
        response = io.BytesIO(payload)
        response.status = 200
        response.headers = {"Content-Length": str(len(payload)), "Retry-After": "PRIVATE"}
        return response

    log = io.StringIO()
    with (patch("urllib.request.OpenerDirector.open", fake_open),
          patch("socket.create_connection", side_effect=AssertionError("network disabled")),
          redirect_stdout(log), redirect_stderr(log)):
        try:
            exec(STEP, {})
        except SystemExit as exit_status:
            return exit_status.code, requests, log.getvalue()
    raise AssertionError("Missing step exit code")


class NetworkProbe(unittest.TestCase):
    def check_result(self, fixtures, msit, council, home=True):
        code, calls, log = replay(fixtures)
        self.assertEqual(code, int(not (msit and council)))
        self.assertEqual(calls, [(url, "PersonalMeetingReader", ACCEPT[url], 18)
                                 for url in ([RSS, ROBOTS, HOME] if home else [RSS, ROBOTS])])
        self.assertNotIn("PRIVATE", log)
        self.assertNotIn("meeting_all_view", log)
        self.assertNotIn("<rss>", log)
        *requests, result = map(json.loads, log.splitlines())
        self.assertEqual(result["msit"]["ok"], msit)
        self.assertEqual(result["council_index"]["ok"], council)
        self.assertFalse(result["full_personal_feed_validated"])
        return requests, result

    def test_valid(self):
        _, result = self.check_result(FIXTURES, True, True)
        self.assertEqual(result["msit"]["rss_items"], 1)
        self.assertEqual(result["council_index"]["meeting_links_discovered"], 1)

    def test_http_503(self):
        failed = HTTPError(RSS, 503, "PRIVATE", {}, io.BytesIO(b"PRIVATE"))
        requests, result = self.check_result({**FIXTURES, RSS: failed}, False, True)
        self.assertEqual(requests[0]["status"], 503)
        self.assertNotIn("rss_items", result["msit"])

    def test_empty_feed(self):
        self.check_result({**FIXTURES, RSS: b"<rss><channel/></rss>"}, False, True)

    def test_robots_deny(self):
        self.check_result({**FIXTURES, ROBOTS: b"User-agent: *\nDisallow: /"}, True, False, home=False)

    def test_invalid_council_json(self):
        self.check_result({**FIXTURES, HOME: b"PRIVATE"}, True, False)

    def test_both_unavailable(self):
        self.check_result({**FIXTURES, RSS: TimeoutError("PRIVATE"), ROBOTS: b"<html/>"},
                          False, False, home=False)

    def test_size_limit(self):
        self.check_result({**FIXTURES, RSS: b"x" * (4 * 1024 * 1024 + 1)}, False, True)


if __name__ == "__main__":
    unittest.main()
