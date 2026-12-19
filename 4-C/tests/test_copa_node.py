"""Run actual Node-RED, fake text and fake COPA. No live credentials or network."""
import base64
from http.server import ThreadingHTTPServer
import json
from pathlib import Path
import shutil
import tempfile
from threading import Thread
import unittest

from harness import ROOT, Editor, Memory, request, serve
from test_copa_cover_trial import KEY, LOCAL, Handler, Trial, reply, png


class NodeTrial(unittest.TestCase):
    def test_exact_public_round_only_and_no_google(self):
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            archive = t / "aigo"
            archive.mkdir()
            live = ROOT.parent / "4-A"
            source = live / "editions" / "2026-12-19.json"
            data = json.loads(source.read_text())
            shutil.copyfile(source, archive / "today.json")
            video = data["edition"]["videoUrl"]
            dest = archive / video
            dest.parent.mkdir(parents=True)
            shutil.copyfile(live / video, dest)
            calls = []
            def fake(key, payload):
                self.assertEqual(key, KEY)
                calls.append(json.loads(payload))
                return reply()
            mem = Memory((ROOT / "docs/주제입력.png").read_bytes())
            services = serve(mem)
            editor = Editor(ROOT, t / "editor", t / "node.log", mode="local")
            editor.aigo = archive
            editor.copa_mock_token = LOCAL
            with ThreadingHTTPServer(("127.0.0.1", 18955), Handler) as trial_server:
                trial_server.trial = Trial(KEY, LOCAL, t / "attempt", fake)
                thread = Thread(target=trial_server.serve_forever, daemon=True)
                thread.start()
                try:
                    editor.start()
                    key = editor.submit_aigo()
                    job = editor.wait(key, timeout=65)
                    self.assertEqual(job.get("phase"), "preview", job.get("problem"))
                    self.assertEqual(request("/cover/" + key)[2], png())
                    self.assertEqual(len(calls), 1)
                    self.assertNotIn("카카오", json.dumps(calls, ensure_ascii=False))
                    self.assertFalse(mem.files)
                    self.assertFalse(mem.grid)
                    self.assertEqual(mem.calls["image"], 0)
                    rerun = editor.wait(editor.submit_aigo(), timeout=40, after=job["changed"])
                    self.assertEqual(rerun.get("key"), key)
                    self.assertEqual(len(calls), 1)
                    private = editor.wait(editor.submit("수동 입력 테스트"), timeout=45)
                    self.assertTrue(private.get("problem"))
                    self.assertEqual(len(calls), 1)
                    ledger = (editor.userdir / "context/global/global.json").read_text()
                    self.assertNotIn(KEY, ledger)
                    self.assertNotIn(LOCAL, ledger)
                    self.assertFalse(mem.err)
                finally:
                    editor.close()
                    trial_server.shutdown()
                    thread.join()
                    for service in services:
                        service.shutdown()
                        service.server_close()


if __name__ == "__main__":
    unittest.main(verbosity=2)
