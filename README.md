# ATLAS

**ATLAS** is a Python framework for exploring aircraft performance and low-Earth-orbit satellite dynamics. It combines reusable aerospace calculations with small, time-stepped simulation engines, scenario runners, sample datasets, and export utilities.

It is intended for engineering education, prototyping, and experimentation. The models are deliberately approachable; ATLAS is not a flight-certified or mission-certified analysis tool.

## What it can simulate

### Aircraft

- ISA temperature and density at the simulated altitude
- Lift, parasite drag, induced drag, wave drag, stall, trim, Mach number, and Reynolds number
- Thrust-driven acceleration, fuel burn, climb/descent, and two-dimensional position updates
- Flight profiles, mission phases, and waypoint steering

### Satellites

- Circular-orbit velocity, period, specific orbital energy, and semi-major axis
- Simplified atmospheric drag and altitude-decay propagation
- Ground-track latitude and longitude from inclination and true anomaly
- Orbit-raise and station-keeping maneuvers
- Multiple simulations through `ConstellationSimulation`

## Repository layout

```text
aerospace/       Aircraft, satellite, atmosphere, physics, and navigation models
simulation/      Core mechanics plus aircraft, satellite, and scenario simulators
analytics/       CSV/JSON export and plotting helpers
datasets/        Aircraft and satellite CSV datasets used by the examples
examples/        Runnable aircraft and satellite simulations
tests/           Unit, integration, and physics/regression validation
rust/            Planned Rust simulation engine crates
```

## Quick start

ATLAS can be used directly on your host machine or inside the provided Docker container. Python 3.10+ is recommended for local runs; the Docker workflow uses Python 3.14 via the image defined in the Dockerfile.

### Local Python setup

```bash
git clone <repository-url>
cd ATLAS

# Optional but recommended
python -m venv .venv
source .venv/bin/activate

# Install the project and its runtime dependencies
python -m pip install .
```

Run an aircraft scenario from the repository root:

```bash
python examples/aircraft/scenario_demo.py
```

This loads the F-16 from `datasets/aircraft/military.csv`, simulates 1,000 one-second steps, and prints the first and last `AircraftResult`.

For a quick orbital calculation:

```bash
python examples/satellite/orbital_parameters.py
```

To run the F-22 performance example and write a CSV to the outputs directory:

```bash
python examples/aircraft/f22_performance.py
```

### PPO aircraft control

ATLAS includes a small Gymnasium-compatible PPO workflow. It trains a controller
inside the aircraft simulator, then runs a deterministic policy rollout to
produce the final trajectory CSV.

```bash
python -m pip install ".[rl-train]"
python examples/aircraft/rl_baseline.py
python scripts/train_aircraft_rl.py
python scripts/optimize_aircraft.py
python scripts/compare_aircraft_rollouts.py
```

The current example uses the F-22 record from
`datasets/aircraft/military.csv`. It writes `outputs/f22_baseline.csv` and
`outputs/f22_optimized.csv`; both contain time, 3D position, altitude, actions,
reward, waypoint distance, and success/failure fields.

### Docker Compose workflow

The repository includes a simple Compose service named `atlas` in `docker-compose.yml`. It builds the image from the local Dockerfile, mounts the repository into `/app`, and starts an interactive shell by default.

```bash
docker compose build atlas
docker compose run --rm atlas
```

From inside the container, you can run the examples or tests directly:

```bash
python -m pip install .
python examples/aircraft/scenario_demo.py
python examples/satellite/orbital_parameters.py
python examples/aircraft/f22_performance.py
pytest -q
```

Because the project root is bind-mounted into `/app`, changes made on the host are available immediately inside the container.

## Telemetry and output

ATLAS records simulation telemetry as a sequence of immutable snapshots during each time step. The recorder lives in `simulation/core/telemetry.py` and stores values such as time, altitude, velocity, fuel, heading, climb rate, and current mission/waypoint state in a `TelemetryRecord` list.

Telemetry is captured automatically as the simulator advances, but it is not written to the console by default. There is no active logging configuration that sends telemetry to stdout or stderr, so a normal run does not emit a telemetry stream unless you configure logging separately.

## Simulation imports

Use the domain subpackages when importing simulation components:

```python
from simulation.aircraft.simulator import AircraftSimulation
from simulation.core.state import AircraftState
from simulation.satellite.simulator import SatelliteSimulation
```

The top-level `simulation` package also exposes its stable public types through lazy exports. The subpackage paths are preferred for new code because they make ownership explicit.

## Testing

Install the package and test dependencies first, then run the full suite from the repository root:

```bash
python -m pip install .
python -m pip install pytest
python -m pytest -q
```

The suite includes physics checks plus focused aircraft and satellite tests for mission profiles, aerodynamics, decay, maneuver handling, and simulation state updates.

The RL environment can be imported with:

```python
from simulation.rl import AircraftWaypointEnv, AircraftEnvConfig
```

## Documentation

- [Architecture](docs/architecture.md)
- [Aircraft model](docs/aircraft-model.md)
- [Satellite model](docs/satellite-model.md)
- [Datasets](docs/datasets.md)
- [Validation](docs/validation.md)
- [Contributing](docs/contributing.md)

## Current model boundaries

ATLAS favors transparent models over high-fidelity ones. In particular:

- The aircraft engine is a point-mass, time-stepped performance model; it does not solve full six-degree-of-freedom rigid-body dynamics or include a detailed propulsion model.
- The ISA model uses one simple formula for how temperature changes with altitude. It does not model all the different atmospheric layers separately.
- Satellite propagation assumes circular-orbit quantities and uses a simplified drag-to-altitude-decay relationship. It does not model a full perturbation environment, Earth rotation in longitude, other orbital disturbances, or highly accurate orbital data.
- Mission profiles own the control policy for aircraft and satellites. The simulators apply physics and advance time.
- API, database, and terminal UI directories are present as basic placeholders and are not yet product interfaces.

These limitations make the code suitable for teaching, experiments, and extension work, but results should be independently validated before any operational use.

## Next directions

Useful extensions include full flight-envelope and autopilot support, richer atmospheric and orbital perturbation models, orbital-element propagation, visualization, and a production API/UI layer.

## License

See [LICENSE](LICENSE).
