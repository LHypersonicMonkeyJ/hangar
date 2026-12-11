# EDF jet-vane lander

A backyard analogue of a moon lander. Electric ducted fans (EDFs) point down and
lift the vehicle; jet vanes (small movable fins in the fan exhaust) deflect the
airflow to make the torques that steer it. Like a real lander, it controls
itself by pointing and throttling its "engines", not with wings or propellers.

## Goals, in order

1. **Tethered hover** on stock PX4, to check thrust, vane authority and noise.
2. **Free hover** at a fixed height, then small translations.
3. **Landing on a pad** from a few metres up, with our own guidance and control
   from `algorithms/`.
4. Later: vision-guided landing with a companion computer.

## Hardware (planned)

| Item | Choice |
|---|---|
| Flight controller | [Pixhawk 6C Mini](../../hardware/flight_controllers/pixhawk_6c_mini.md), PX4 |
| Lift | One [Freewing 90 mm 8S EDF](../../hardware/propulsion/freewing_90mm_8s.md) |
| Fan ESC | [Freewing 120 A ESC](../../hardware/propulsion/freewing_120a_esc.md), PWM throttle |
| Steering | Jet vanes on servos in the fan exhaust |
| Power | 8S LiPo from 2 × 4S in series (capacity from the sizing study) |
| Safety | Hardware kill switch, tether for early flights |

Parts list and mass budget: [`properties.md`](properties.md).
All numbers live in [`vehicle.toml`](vehicle.toml); most are placeholders until
the sizing study is done. Planned output use: the ESC on AUX 1 (PWM; this ESC
has no DShot), vane servos on MAIN (PWM). The reasons are in `docs/px4_notes.md`, "Outputs on the
6C Mini".

## Open questions

- Keep the PWM ESC, or switch to a DShot ESC with RPM telemetry? (`docs/plans/plan.md`)
- How many vanes per fan, and how much torque do they give?
- Battery size for a useful hover time.
- PX4 allocation for the vanes: see `docs/px4_notes.md`.
