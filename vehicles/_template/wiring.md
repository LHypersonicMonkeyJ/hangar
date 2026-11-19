# Wiring

Which flight-controller output drives which actuator, and how it is powered.
Keep this in step with the `output` keys in `vehicle.toml`.

| Output | Actuator (`name` in vehicle.toml) | Protocol | Power from |
|---|---|---|---|
| AUX1 | | | |

Notes:

- Outputs on the same timer must use the same protocol and rate. On the
  Pixhawk 6C Mini, AUX 1–4 share one timer and AUX 5–6 share another.
- Servo power comes from a BEC on the servo rail, not from the flight
  controller.
