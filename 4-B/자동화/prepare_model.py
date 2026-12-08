"""Verify and unpack the pinned llama.cpp CPU runtime from the TriPilot npm distribution."""
import hashlib
import json
import platform
import sys
import tarfile
from pathlib import Path

modules, output = map(Path, sys.argv[1:3])
output.mkdir(parents=True, exist_ok=True)
systems = {"Linux": "ubuntu", "Darwin": "macos"}
machines = {"x86_64": "x64", "arm64": "arm64", "aarch64": "arm64"}
suffix = f'{systems[platform.system()]}-{machines[platform.machine()]}.tar.gz'
runtime = modules / "tripilot-runtime"
artifacts = json.loads((runtime / "provenance.json").read_text())["artifacts"]
entry = next(item for item in artifacts if item["file"].endswith(suffix))
archive = runtime / entry["file"]
with archive.open("rb") as stream:
    digest = hashlib.file_digest(stream, "sha256").hexdigest()
if archive.stat().st_size != entry["bytes"] or digest != entry["sha256"]:
    raise ValueError("The llama.cpp runtime archive failed verification")
with tarfile.open(archive) as bundle:
    bundle.extractall(output, filter="data")
print(f"Verified {archive.name}")
