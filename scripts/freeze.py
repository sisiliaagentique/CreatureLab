"""Freeze the engine for this host and test the resulting binary over stdio."""

import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "apps/desktop/src-tauri/binaries"


def main():
    rust = subprocess.check_output(["rustc", "-vV"], text=True)
    target = next(line[6:] for line in rust.splitlines() if line.startswith("host: "))
    name = "creaturelab-engine-" + target
    binary = OUT / (name + (".exe" if os.name == "nt" else ""))
    env = dict(os.environ, PYINSTALLER_CONFIG_DIR=str(ROOT / "build/cache"))
    subprocess.run([
        sys.executable, "-m", "PyInstaller", "--noconfirm", "--onefile", "--noupx",
        "--name", name, "--distpath", str(OUT), "--workpath", "build/sidecar",
        "--specpath", "build", "--paths", "engine", "--collect-binaries", "mujoco",
        "--collect-data", "mujoco", "--exclude-module", "mujoco.viewer",
        "--exclude-module", "mujoco.usd", "engine/creaturelab/__main__.py"
    ], cwd=ROOT, env=env, check=True)
    subprocess.run([
        sys.executable, "-m", "unittest", "discover", "-s", "tests", "-p", "test_ipc.py"
    ], cwd=ROOT / "engine", env=dict(env, CREATURELAB_TEST_BINARY=str(binary)),
        timeout=90, check=True)
    print(f"Verified sidecar: {binary.name}")


if __name__ == "__main__":
    main()
