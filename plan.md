# Plan

A running list of what's done, what's next and what's open: one section for
shared work and one per vehicle. Update it when something lands or a decision
is made. The decision log at the bottom is newest first.

Status: [x] done · [ ] to do · [~] in progress

## Shared

### Now

- [x] First commit of the skeleton (README, CLAUDE.md, docs, hardware,
      vehicle template, folder READMEs).

### Next

- [ ] Build setup: CMake + a unit-test framework for `algorithms/` and `sim/`.
      CMake loops over `vehicles/*/` and runs every vehicle's sim tests, so a
      change to shared code can't silently break one vehicle.
- [ ] `tools/gen_config.py`: read `vehicles/<name>/vehicle.toml` and generate a
      `constexpr` C++ header (for the sim and tests) and a PX4 params file.
      Use `tomllib` if present, else `tomli` (Python 3.10 here); list it in a
      `tools/requirements.txt`.
- [ ] `algorithms/math`: fixed-size vector, matrix, quaternion and frame
      rotations, with tests (including the 90° yaw example in
      `docs/conventions.md`).
- [ ] `sim/`: minimal 6-DOF rigid body with gravity and ground contact, then
      plug-in actuator models (first: EDF thrust with spool lag).
- [ ] `common/px4/`: one out-of-tree PX4 module for all vehicles, with the
      vehicle chosen at build time.

### Open questions

- `vehicle.toml` layout: settle it once the lander's numbers are filled in,
  before a second vehicle copies it.

## EDF lander

### Now

- [ ] Sizing study (`tools/`): from candidate fans, battery and mass, work out
      thrust-to-weight, hover time and vane torque. Answers "how many fans,
      what size, what battery" and fills in `vehicles/edf_lander/vehicle.toml`.

### Next

- [ ] Bench check on the Pixhawk 6C Mini (`docs/px4_notes.md`, "Outputs"):
      confirm AUX 1–6 = FMU channels 1–6 with the QGroundControl actuator test
      (one servo, no fans connected), and fit a BEC on the servo rail.
- [ ] `wiring.md` and `bom.md` for the lander (copy from `vehicles/_template/`)
      once parts are chosen.
- [ ] PX4: work out how the control allocator could describe jet vanes.

### Later

- [ ] Stock PX4 tethered hover (goal 1).
- [ ] Our own PX4 module: attitude, then altitude, then position (goals 2–3).
- [ ] Companion computer and vision landing (goal 4).

### Open questions

- Can PX4's allocator handle vane force that changes with throttle?
- Does stock PX4 hover tolerably with 0.1–0.3 s EDF spool lag?

## Decision log

- 2026-11-19 — **Repo layout for several vehicles.** A number for one vehicle
  goes in `vehicles/<name>/`, an equation in `algorithms/`, glue in `common/`,
  a reusable part in `hardware/`. One `vehicle.toml` per vehicle: TOML because
  it is easy to read and comment, and Python reads it with the built-in
  `tomllib` (Python 3.11+) or the small `tomli` package (3.10, as on Ubuntu
  22.04). C++ and PX4 params get generated from it. All vehicles are built and tested together. One PX4 module, with the
  vehicle chosen at build time. New vehicles copy `vehicles/_template/`.
- 2026-11-19 — **6C Mini outputs.** ESCs on AUX (the only DShot outputs, timer
  groups AUX 1–4 and 5–6), servos on MAIN (PWM). Servo rail powered by a BEC.
- 2026-11-19 — **Pinout moved** from `docs/datasheet/` to
  `hardware/flight_controllers/pixhawk_6c_mini.md` and rewritten in our own
  words with source links (the earlier file was a copy of Holybro's page).
- 2026-11-19 — Added this plan.
- (earlier) — Flight controller: Pixhawk 6C Mini on PX4. Raspberry Pi
  rejected for flight control; it may join later as a companion computer.
