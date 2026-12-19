"""Common entry point for Windows and macOS development and CI."""

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
APP = ROOT / "apps/desktop"
WINDOWS = os.name == "nt"
PYTHON = ROOT / ".venv" / ("Scripts/python.exe" if WINDOWS else "bin/python")
NPM = "npm.cmd" if WINDOWS else "npm"
NPX = "npx.cmd" if WINDOWS else "npx"
CLI = [NPX, "--yes", "@tauri-apps/cli@2.9.4"]


def run(*args, cwd=ROOT, timeout=None):
    print("+", *args, flush=True)
    subprocess.run([str(x) for x in args], cwd=cwd, check=True, timeout=timeout)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("task", choices=["bootstrap", "check", "dev", "build"])
    task = parser.parse_args().task
    for cmd in (NPM, NPX, "rustc", "cargo"):
        if not shutil.which(cmd):
            raise SystemExit(f"Missing tool: {cmd}. See docs/INSTALL_WINDOWS.md or INSTALL_MACOS.md")
    if task == "bootstrap":
        if sys.version_info[:2] != (3, 12):
            raise SystemExit("Use Python 3.12 to bootstrap CreatureLab")
        run(sys.executable, "-m", "venv", ROOT / ".venv")
        run(PYTHON, "-m", "pip", "install", "-e", "./engine[dev]")
        run(NPM, "ci", "--no-audit", "--no-fund", cwd=APP)
        run(*CLI, "icon", "mark.svg", "-o", "src-tauri/icons", cwd=APP)
        return
    if not PYTHON.is_file():
        raise SystemExit("Run the bootstrap script first")
    if task == "check":
        run(PYTHON, "-m", "ruff", "check", "creaturelab", "tests", "../scripts", cwd=ROOT / "engine")
        run(PYTHON, "-m", "pytest", "-q", cwd=ROOT / "engine", timeout=90)
        run(NPM, "test", cwd=APP)
        run(NPM, "run", "build", cwd=APP)
        run(PYTHON, "scripts/capture.py")
        return
    run(PYTHON, "scripts/freeze.py")
    run(PYTHON, "scripts/test_bridge.py")
    if task == "dev":
        run(*CLI, "dev", cwd=APP)
    else:
        run(*CLI, "build", "--bundles", "nsis" if WINDOWS else "app", cwd=APP)


if __name__ == "__main__":
    try:
        main()
    except subprocess.CalledProcessError as error:
        raise SystemExit(f"Step failed (exit {error.returncode}): {error.cmd}") from error
