# ATLAS Rust engine

The Rust crate is intentionally small and dependency-free so it is easy to read while the engine is being built.

## Plot a simulation path

Export telemetry from Python as CSV, including `x_m`, `y_m`, and `altitude_m`, then run:

```powershell
cargo run --manifest-path rust\Cargo.toml --bin atlas-plot -- telemetry-f16.csv telemetry-f22.csv trajectory.html
```

The command accepts one or more input files; each file becomes a labeled line. Open `trajectory.html` in a browser. Horizontal position is `x_m`/`y_m`, and height is `altitude_m`.
