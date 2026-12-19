"""Check the exact Rust bridge against the host-specific frozen sidecar."""

import os
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TAURI = ROOT / "apps/desktop/src-tauri"
suffix = ".exe" if os.name == "nt" else ""
host = subprocess.check_output(["rustc", "-vV"], text=True).split("host: ")[1].splitlines()[0]
binary = TAURI / "binaries" / ("creaturelab-engine-" + host + suffix)
if not binary.is_file():
    raise SystemExit("Run scripts/freeze.py first")
test = ROOT / "build" / ("test_bridge" + suffix)
test.parent.mkdir(exist_ok=True)
subprocess.run(["rustc", "--edition=2021", "--test", str(TAURI / "src/bridge.rs"),
                "-o", str(test)], check=True)
subprocess.run([str(test)], check=True, env=dict(os.environ, CREATURELAB_TEST_BINARY=str(binary)),
               timeout=60)
