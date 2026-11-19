# hardware

Parts that more than one vehicle might use: flight controllers, fans, motors,
ESCs, servos and batteries. One file per part with its specs, our measured data
(for example a fan's thrust at each throttle) and the gotchas we found.

Vehicles link to parts here from their `bom.md`. Write part notes in our own
words and link to the maker's page instead of copying it, because this repo is
public.

| Folder | What it holds |
|---|---|
| `flight_controllers/` | Boards and their pinouts, e.g. [`pixhawk_6c_mini.md`](flight_controllers/pixhawk_6c_mini.md) |
| `propulsion/` | EDFs, motors, propellers, ESCs: specs and measured thrust curves |
| `servos/` | Servo specs: torque, speed, PWM range, update rate |
