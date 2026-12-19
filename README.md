# CreatureLab

[![Physics and desktop](https://github.com/sisiliaagentique/CreatureLab/actions/workflows/ci.yml/badge.svg)](https://github.com/sisiliaagentique/CreatureLab/actions/workflows/ci.yml)

A desktop lab for studying how articulated creatures move and, eventually, evolve.

**Phase 0 · Physical prototype.** K-01 is a free-floating quadruped with eight
position servos. MuJoCo integrates gravity, contacts and motor forces on the CPU.
The controller alternates diagonal leg pairs at 1.6 Hz. It has no learned weights.
The viewer shows the resulting motion, torso height, ground contacts and joint angles.

### Explore the motion

Open the **CreatureLab-K01** artifact from a successful [Actions run](https://github.com/sisiliaagentique/CreatureLab/actions),
extract the HTML file and open it in a WebGL 2 browser. Alternatively, generate it locally
using the commands below. The file embeds 401 measured poses from an eight-second run.
Drag to orbit, scroll to zoom, pause to inspect a frame or scrub the time slider.
The browser capture replays a recorded trial. Changing the drive requires the live desktop.

### Run from source

Use Python 3.12, Node 24, Rust stable and the platform build tools.
Follow the [Windows](docs/INSTALL_WINDOWS.md) or [macOS](docs/INSTALL_MACOS.md) notes.
These are development recipes. See the [verification log](docs/PROGRESS.md) before relying on a platform.

| Task | Windows PowerShell | macOS |
|---|---|---|
| Install dependencies | `./scripts/bootstrap.ps1` | `sh scripts/bootstrap.sh` |
| Tests + standalone HTML | `.venv/Scripts/python.exe scripts/project.py check` | `.venv/bin/python scripts/project.py check` |
| Desktop | `./scripts/dev.ps1` | `sh scripts/dev.sh` |
| Native package | `./scripts/build.ps1` | `sh scripts/build.sh` |

For the engine alone, from the repository root in an activated Python 3.12 environment:

```sh
python -m pip install -e "./engine[dev]"
python -m creaturelab --health
python -m unittest discover -s engine/tests -v
python -m creaturelab --benchmark
```

The check command writes `dist/CreatureLab-K01.html`. The app uses a private
stdin/stdout channel. It has no server, accounts or telemetry.

### What has been checked

- Windows x64: headless physics, process controls, frozen Python executable, Rust bridge,
  TypeScript build and interactive playback in Brave.
- Full Tauri startup, clean-machine installation and native macOS builds require separate validation.
- One local throughput measurement was about 97,646 physics steps/s for the fixed K-01 model,
  without rendering or IPC. [Conditions and limitations](docs/PROGRESS.md#benchmarks).

### Roadmap

The [architecture decision](docs/ADR/001-engine.md) describes the simulation clock and pose format.
Next comes a fixed-body controller evolution experiment with baselines, repeated seeds and checkpoints.
Morphology search, the editor, obstacles, survival, portable runs and release packaging follow later.

No redistribution license has been selected for the project. Dependencies retain their own licenses.
