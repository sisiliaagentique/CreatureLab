# Contributing

Keep simulation inputs reproducible. State the engine version, OS, CPU architecture,
seed (if any), and the smallest failing case. Never include personal paths or credentials.

Use small commits with a descriptive subject. Add regression tests for changed behavior,
keep protocol changes versioned and update docs/PROGRESS.md with checks you actually ran.
Use snake_case in Python and Rust and camelCase in TypeScript. Keep the physics clock
independent from drawing. Do not silently substitute synthetic poses when the engine fails.
