# <Vehicle name>

How to start a new vehicle: copy this folder to `vehicles/<name>/` (snake_case),
then fill in each file. Add the vehicle to the table in the top-level
`README.md` and give it a section in `docs/plans/plan.md`.

One or two sentences here: what the vehicle is and how it flies.

## Goals, in order

1. First milestone (for example: tethered hover on stock PX4).
2. ...

## Hardware

| Item | Choice |
|---|---|
| Flight controller | e.g. [Pixhawk 6C Mini](../../hardware/flight_controllers/pixhawk_6c_mini.md) |
| Propulsion | |
| Steering | |
| Power | |
| Safety | Hardware kill switch, tether for early flights |

Full parts list: [`bom.md`](bom.md). Output wiring: [`wiring.md`](wiring.md).

## Files in this folder

| File | What it holds |
|---|---|
| `vehicle.toml` | **The config**: mass, geometry, actuators, battery, gains. The single source of truth; code and PX4 params are generated from it. |
| `wiring.md` | Which flight-controller output drives which actuator |
| `bom.md` | Parts list, linking to `hardware/` |
| `px4/` | (later) PX4 airframe file and params |
| `tests/` | (later) sim scenarios run with this vehicle's config |
| `cad/` | (optional) CAD files |

## Open questions

-
