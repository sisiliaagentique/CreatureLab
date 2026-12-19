"""Embed a fresh eight-second MuJoCo trace into the locally built viewport."""

import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "apps/desktop/dist"


def build(destination):
    trace = subprocess.check_output(
        [sys.executable, "-m", "creaturelab", "--record"], cwd=ROOT / "engine", timeout=60
    )
    recording = json.loads(trace)
    if len(recording["frames"]) != 401 or recording["frames"][-1]["ticks"] != 4000:
        raise ValueError("Incomplete MuJoCo recording")
    html = (DIST / "index.html").read_text(encoding="utf-8")
    bundle = next((DIST / "assets").glob("*.js")).read_text(encoding="utf-8")
    css = next((DIST / "assets").glob("*.css")).read_text(encoding="utf-8")
    data = json.dumps(recording, separators=(",", ":"), allow_nan=False).replace("<", "\\u003c")
    html = re.sub(r'<link [^>]+\.css"[^>]*>', lambda _: f"<style>{css}</style>", html)
    script = f"<script>window.__CAPTURE__={data}</script><script type=module>{bundle}</script>"
    html = re.sub(r'<script [^>]+\.js"[^>]*></script>', lambda _: script, html)
    if "__CAPTURE__=" not in html or "src=\"/assets/" in html:
        raise ValueError("Unexpected Vite output")
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(html, encoding="utf-8")
    print(f"{destination.name}: 401 poses, 8 s, {destination.stat().st_size} bytes")


if __name__ == "__main__":
    build(Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "dist/CreatureLab-K01.html")
