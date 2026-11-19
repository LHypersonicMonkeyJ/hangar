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
| Lift | EDFs (count and size from the sizing study) |
| Steering | Jet vanes on servos in the fan exhaust |
| Power | LiPo battery (size from the sizing study) |
| Safety | Hardware kill switch, tether for early flights |

All numbers live in [`vehicle.toml`](vehicle.toml); most are placeholders until
the sizing study is done. Planned output use: ESCs on AUX 1–4 (DShot), vane
servos on MAIN (PWM). The reasons are in `docs/px4_notes.md`, "Outputs on the
6C Mini".

## Open questions

- How many EDFs, and what size? (sizing study, `tools/`)
- How many vanes per fan, and how much torque do they give?
- Battery size for a useful hover time.
- PX4 allocation for the vanes: see `docs/px4_notes.md`.
