# hangar — notes for Claude

Public hobby repo (MIT) for RC and drone vehicles. First vehicle: EDF jet-vane
lander on a Pixhawk 6C Mini running PX4. Folder map: `README.md`.

## How to work with the user

- **Plan first, edit after approval.** Read-only investigation is fine at any
  time. For any change, present the plan (files, what changes, how it will be
  verified) and wait for an explicit go-ahead.
- The user runs hardware tests, PX4 builds and flashing. Give step-by-step
  commands, the expected output and a "how to verify" check. You may compile and
  run unit tests in a scratch build directory to check your own work; say that
  you did.
- Write docs in plain words: a short intro per section, define every symbol,
  include worked numbers.
- Commit only when asked. Commit directly on `main`.
- Keep `docs/plans/plan.md` current: tick items when they land, add new ones
  as they come up.

## Rules

1. **Algorithms are portable.** Everything in `algorithms/` is plain C++17: no
   heap, fixed-size types, no PX4, Linux or other platform dependency. A thin
   adapter in `common/` connects them to PX4, so the same code runs in unit
   tests, in `sim/` and on the flight controller.
2. **Same conventions as astra** (the user's private spacecraft-sim repo), so
   shared algorithms can later move to a common repo used by both. See
   `docs/conventions.md`. **Never copy code from astra**: it is private and
   unlicensed, and this repo is public. Re-derive instead.
3. **Tested before flown.** Every feature lands with a test. Flight code does not
   fly until it has passed in the sim; new control code flies tethered first.
4. **Safety is explicit.** No change to arming, failsafe, kill-switch or motor
   output limits without saying so in the plan.
5. **Vehicles are config.** Vehicle-specific numbers (mass, geometry, actuator
   layout, gains) live in `vehicles/<name>/vehicle.toml`, not in algorithm code.
   Placement: a number for one vehicle → `vehicles/<name>/`; an equation for a
   class of vehicles → `algorithms/`; glue to PX4, hardware or OS → `common/`; a
   part several vehicles may use → `hardware/`. New vehicles start as a copy of
   `vehicles/_template/`. A change to shared code must keep every vehicle's tests
   passing.
6. **Own words for third-party docs.** Hardware notes summarise datasheets and
   link to the source; don't paste vendor pages or hot-link their images.
