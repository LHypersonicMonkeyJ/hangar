# algorithms

Flight algorithms in plain C++17: no heap, fixed-size types, no PX4, Linux or
other platform dependency. The same code runs in unit tests, in `sim/` and on
the flight controller (through an adapter in `common/`).

Conventions (units, frames, quaternions): `docs/conventions.md`. These match
astra so that shared pieces can later move to a common repo.

| Folder | What will go here |
|---|---|
| `math/` | Vectors, matrices, quaternions, frame rotations |
| `navigation/` | Estimating attitude, altitude, position and velocity from sensors |
| `guidance/` | Where the vehicle should go: hover, translate and landing profiles |
| `control/` | Turning errors into commands: attitude and thrust control, EDF and vane allocation |
| `modes/` | Flight phases and safety: arm, spool-up, hover, land, failsafe |
