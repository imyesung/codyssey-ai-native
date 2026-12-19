"""No COPA calls: test the gate and original bytes with synthetic responses."""
import base64
from concurrent.futures import ThreadPoolExecutor
from http.server import ThreadingHTTPServer
import http.client
import json
from pathlib import Path
from random import Random
import struct
import subprocess
import sys
import tempfile
from threading import Thread
import unittest
import zlib

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "model"))
from start_copa_evaluation import evaluation_source
from copa_cover_trial import ARTICLE, Handler, PROMPT, Trial, local_key, original_png, save_key

KEY = "a" * 32
LOCAL = "b" * 32


def chunk(kind, data):
    return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))


def mock_rows():
    r = Random(1621)
    yield from (r.randbytes(1024) for _ in range(8))
    yield from (bytes(1024) for _ in range(1016))


def png():
    return (b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", struct.pack(">IIBBBBB", 1024, 1024, 8, 0, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(b"".join(b"\x00"+row for row in mock_rows())))
            + chunk(b"IEND", b""))


def reply():
    return {"result": {"images": [{"b64_json": base64.b64encode(png()).decode(),
                                    "url": "https://invalid.test/signed-cookie"}]}}


class CoverTrial(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.calls = []

    def runner(self, implementation=None):
        def fake(key, data):
            self.calls.append((key, json.loads(data)))
            return reply()
        return Trial(KEY, LOCAL, Path(self.tmp.name) / "once", implementation or fake)

    def test_ready_payload_uses_fixed_public_prompt_and_keeps_original_bytes(self):
        code, body = self.runner().run(ARTICLE.copy())
        self.assertEqual(code, 200)
        self.assertEqual(base64.b64decode(body["images"][0]), png())
        self.assertEqual(self.calls, [(KEY, {"model": "gpt-image-2", "prompt": PROMPT,
                                           "size": "1024x1024", "response_format": "b64_json"})])
        self.assertNotIn("url", body)

    def test_unlisted_article_and_arbitrary_prompt_never_leave_machine(self):
        run = self.runner()
        for value in [{**ARTICLE, "article_id": "1"}, {**ARTICLE, "prompt": "private"}]:
            self.assertEqual(run.run(value)[0], 422)
        self.assertFalse(self.calls)

    def test_failure_does_not_retry_even_after_restart(self):
        def lost(*args):
            raise TimeoutError("provider can charge even if payload was lost")
        self.assertEqual(self.runner(lost).run(ARTICLE)[0], 502)
        self.assertEqual(self.runner().run(ARTICLE)[0], 409)
        self.assertFalse(self.calls)

    def test_only_one_concurrent_post(self):
        run = self.runner()
        with ThreadPoolExecutor(max_workers=6) as pool:
            codes = list(pool.map(lambda _: run.run(ARTICLE)[0], range(6)))
        self.assertEqual(codes.count(200), 1)
        self.assertEqual(codes.count(409), 5)
        self.assertEqual(len(self.calls), 1)

    def test_bad_provider_result_rejected(self):
        for value in [
            {"result": {"images": [{"url": "https://invalid.test/only"}]}},
            {"result": {"images": [{"b64_json": base64.b64encode(png()[:-1]).decode()}]}},
            {"result": {"images": [{"b64_json": "not data"}] * 2}},
        ]:
            with self.subTest(value=str(value)[:65]):
                with self.assertRaises((ValueError, KeyError)):
                    original_png(value)

    def test_http_requires_local_token_and_no_browser_origin(self):
        run = self.runner()
        with ThreadingHTTPServer(("127.0.0.1", 0), Handler) as srv:
            srv.trial = run
            t = Thread(target=srv.serve_forever, daemon=True)
            t.start()
            self.addCleanup(t.join)
            self.addCleanup(srv.shutdown)
            def post(path, headers):
                conn = http.client.HTTPConnection("127.0.0.1", srv.server_port)
                with self.subTest(path=path):
                    conn.request("POST", path, json.dumps(ARTICLE), {"Content-Type": "application/json", **headers})
                    res = conn.getresponse()
                    status, body = res.status, res.read()
                    conn.close()
                    self.assertNotIn(KEY.encode(), body)
                    self.assertNotIn(LOCAL.encode(), body)
                    return status
            self.assertEqual(post("/trial/cover", {}), 403)
            self.assertEqual(post("/trial/cover", {"Origin": "https://invalid.test", "X-AIGO-Trial": LOCAL}), 404)
            self.assertEqual(post("/trial/cover", {"X-AIGO-Trial": LOCAL}), 200)
            self.assertEqual(len(self.calls), 1)

    def test_private_key_file_roundtrip_and_no_overwrite(self):
        path = Path(self.tmp.name) / ".env"
        self.assertEqual(local_key(path), "")
        save_key(KEY, path)
        self.assertEqual(path.stat().st_mode & 0o777, 0o600)
        self.assertEqual(local_key(path), KEY)
        with self.assertRaises(FileExistsError):
            save_key(LOCAL, path)
        self.assertEqual(local_key(path), KEY)
        path.chmod(0o644)
        with self.assertRaises(ValueError):
            local_key(path)

    def test_local_key_file_never_executes_input_or_follows_links(self):
        path = Path(self.tmp.name) / ".env"
        path.write_text("CODY_COPA_KEY=$(false)\n")
        path.chmod(0o600)
        with self.assertRaises(ValueError):
            local_key(path)
        link = path.with_name(".linked-env")
        link.symlink_to(path)
        with self.assertRaises(OSError):
            local_key(link)

    def test_rehearsal_pins_edition_and_original(self):
        base = Path(self.tmp.name)
        (base / "editions").mkdir()
        file = base / "editions" / (ARTICLE["day"] + ".json")
        edition = {"day": ARTICLE["day"], "edition": {
            "articleId": ARTICLE["article_id"], "sourceUrl": ARTICLE["source"]}}
        file.write_text(json.dumps(edition))
        self.assertEqual(evaluation_source(base), file)
        edition["edition"]["sourceUrl"] = "https://invalid.test/"
        file.write_text(json.dumps(edition))
        with self.assertRaises(ValueError):
            evaluation_source(base)

    def test_default_cli_cannot_start(self):
        script = Path(__file__).resolve().parents[1] / "model" / "copa_cover_trial.py"
        got = subprocess.run([sys.executable, str(script)], capture_output=True, env={})
        self.assertNotEqual(got.returncode, 0)
        self.assertIn("실사용 승인 전", got.stderr.decode())


if __name__ == "__main__":
    unittest.main(verbosity=2)
