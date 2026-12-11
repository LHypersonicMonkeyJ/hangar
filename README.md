# hangar

Hobby RC and drone vehicles: flight algorithms, small simulators, hardware
notes and analysis tools, all in one place.

The first vehicle is a backyard **moon-lander analogue**: electric ducted fans
(EDFs) for lift, with jet vanes in the fan exhaust to steer it. It flies on a
Pixhawk 6C Mini running PX4.

## Vehicles

| Vehicle | Status | Folder |
|---|---|---|
| EDF jet-vane lander | Concept and sizing | [`vehicles/edf_lander/`](vehicles/edf_lander/) |

## Folder map

| Folder | What it holds |
|---|---|
| `algorithms/` | Flight algorithms in plain C++17: math, navigation, guidance, control, modes. No PX4, Linux or heap dependency, so the same code runs in tests, in the sim and on the flight controller. |
| `common/` | Code shared by vehicles that is not an algorithm: drivers, radio link, logging, PX4 adapters. |
| `sim/` | Small 6-DOF simulator for developing algorithms before they fly. |
| `tools/` | Python: sizing studies, log reading and plotting. Engineering studies (first: controllability) in `tools/analysis/`. |
| `hardware/` | Parts more than one vehicle may use: flight controllers, fans, ESCs, servos. Specs, pinouts and measured data. |
| `vehicles/<name>/` | One folder per vehicle: `vehicle.toml` (all its numbers), wiring, parts list, notes, CAD. Start a new one by copying `vehicles/_template/`. |
| `docs/` | Conventions (units, frames, quaternions) and PX4 notes. `docs/plans/`: the running plan (`plan.md`: what's done, next and open, plus a decision log) and detailed plans for upcoming work. |

## Where things go

The shared code is the same for every vehicle; each vehicle adds only its own
numbers and parts.

| If it is… | It goes in | Example |
|---|---|---|
| A number for one vehicle | `vehicles/<name>/vehicle.toml` | Lander mass, vane positions, gains |
| An equation for a class of vehicles | `algorithms/` | Jet-vane allocation, PID, quaternion math |
| Glue to PX4, hardware or the OS | `common/` | PX4 adapter |
| A part several vehicles may use | `hardware/` | Pixhawk 6C Mini pinout, a fan's thrust curve |

## Build and test

Nothing to build yet. Each folder's README says what will go there; the build
setup (CMake for algorithms and the sim, PX4 for flight) arrives with the first
code.

## Safety

EDFs spin small blades at very high speed and run from large lithium-polymer
(LiPo) batteries. Both can cause serious injury or fire.

- **Kill switch:** a hardware way to cut motor power that does not depend on
  the flight software.
- **Tether first:** every new vehicle or new control code flies on a tether
  before it flies free.
- **Stand clear:** nobody within reach of the vehicle while it is armed.
- **Batteries:** charge in a LiPo-safe bag or box, never unattended; retire
  puffed or damaged packs.
- **Rules:** check local drone rules before free flight (in the US, recreational
  aircraft over 250 g must be registered with the FAA).

## License

MIT, see [`LICENSE`](LICENSE).
