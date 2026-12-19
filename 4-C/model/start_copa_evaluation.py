"""Start a private, single-image evaluation. Starting never contacts COPA."""
from http.server import ThreadingHTTPServer
import json
import os
from pathlib import Path
import secrets
import shutil
import subprocess
import tempfile
from threading import Thread

from copa_cover_trial import ARTICLE, Handler, Trial, local_key

ROOT = Path(__file__).resolve().parents[1]
PUBLIC = ROOT.parent / "4-A"
DEFAULT_STATE = Path.home() / ".local" / "state" / "aigo-4c"


def evaluation_source(base):
    path = base / "editions" / (ARTICLE["day"] + ".json")
    data = json.loads(path.read_text(encoding="utf-8"))
    edition = data["edition"]
    if (data["day"] != ARTICLE["day"] or
            str(edition["articleId"]) != ARTICLE["article_id"] or
            edition["sourceUrl"] != ARTICLE["source"]):
        raise ValueError("unexpected edition")
    return path


def main():
    nr = ROOT / "node-red" / "node_modules" / "node-red" / "red.js"
    if not nr.is_file() or not shutil.which("node"):
        raise SystemExit("4-C/node-red의 Node.js와 npm 의존성을 먼저 준비해 줘.")
    try:
        source = evaluation_source(PUBLIC)
        token = secrets.token_hex(24)
        state = Path(os.environ.get("XDG_STATE_HOME", DEFAULT_STATE.parent)) / "aigo-4c"
        state.mkdir(mode=0o700, parents=True, exist_ok=True)
        trial = Trial(local_key(), token, state / "copa-3188119-attempt.lock")
    except (OSError, KeyError, TypeError, ValueError):
        raise SystemExit("로컬 키나 키프리스 보관 지면을 확인해 줘.") from None
    if trial.ledger.exists():
        raise SystemExit("이미 시도한 회차야. COPA 사용 기록과 결과를 확인하고 재호출은 멈춰.")
    with tempfile.TemporaryDirectory(prefix="aigo-eval-") as scratch, \
            ThreadingHTTPServer(("127.0.0.1", 18955), Handler) as server:
        root = Path(scratch)
        archive, editor = root / "archive", root / "editor"
        archive.mkdir()
        editor.mkdir()
        shutil.copyfile(source, archive / "today.json")
        (archive / "editions").mkdir()
        shutil.copyfile(source, archive / "editions" / source.name)
        (archive / "media").symlink_to(PUBLIC / "media", target_is_directory=True)
        shutil.copyfile(ROOT / "workflow.json", editor / "flows.json")
        # Never pass the API key, Google tokens, .env files or private drafts to Node-RED.
        env = {k: v for k, v in os.environ.items() if k in ("PATH", "HOME", "LANG", "LC_ALL", "TZ")}
        env.update(C_MODE="local", C_IMAGE_PROVIDER="copa-trial", C_COPA_BRIDGE_TOKEN=token,
                   C_AIGO_ROOT=str(archive), NO_PROXY="127.0.0.1,localhost")
        server.trial = trial
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        print("http://127.0.0.1:18950/4c 에서 12월 19일 당일은 오늘 대표, 이후에는 지난 지면 2026-12-19 선택. 키프리스 표지 1회, Google 저장 없음.", flush=True)
        try:
            return subprocess.call(["node", str(nr), "--no-telemetry", "--userDir", str(editor),
                "--port", "18950", "-D", "uiHost=127.0.0.1",
                "-D", 'contextStorage={"default":{"module":"localfilesystem","config":{"cache":false}}}',
                "flows.json"], env=env, cwd=ROOT / "node-red")
        finally:
            server.shutdown()
            thread.join()


if __name__ == "__main__":
    raise SystemExit(main())
