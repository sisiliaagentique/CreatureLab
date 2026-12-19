# ADR-001 · A headless sidecar owns the clock

**Status** — provisional until the packaged desktop starts on all three targets.

The simulation runs on the CPU in a dedicated Python process. A Tauri command
accepts one bounded message and starts the bundled executable next to the app.
Rust serializes calls, rejects multiline input and waits up to 35 seconds on
cold start, then 4 seconds per response. A timeout invalidates the process.
Closing the window closes stdin and gives the engine a chance to exit.

Each UTF-8 line contains a version (1), string request ID, type, Unix timestamp
in milliseconds and an object payload. The engine rejects invalid fields and unknown
commands. The physical clock uses 2 ms steps and samples the controller every 10 ticks.
During live playback the process checks its monotonic clock even without UI requests.
A single wake-up catches up at most 100 ms. Paused stepping integrates exactly one tick.
The client polls at most once per 25 ms with one outstanding poll.

The MJCF defines a free root and four identical two-link legs. Position actuators are
bounded in angle and force. The floor collides with the body. Self-collision is disabled
in this reference model. Cosmetic meshes follow collision geometry and have no mass.
Each pose stores world coordinates in metres and a scalar-first quaternion
`[x,y,z,qw,qx,qy,qz]`. Three.js uses a Z-up camera and scalar-last quaternions.
The browser does not synthesize gait or fallback positions.

The standalone capture embeds eight seconds of data sampled every ten physics ticks
and the built client. It exercises rendering without a native toolchain. It is not a
portable experiment or an editable controller. Cross-platform floating point identity
is not assumed. Revisit the packaging decision if native startup tests fail.
