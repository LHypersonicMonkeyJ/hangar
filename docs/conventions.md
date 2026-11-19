# Conventions

These rules apply to all code in hangar. They match the conventions of astra
(the spacecraft sim) so that algorithms can later move into a repo shared by
both, and they match PX4 so nothing needs converting at the PX4 boundary.

## Units

Everything in code is SI: metres (m), seconds (s), kilograms (kg), newtons (N),
newton-metres (N·m), radians (rad), radians per second (rad/s).

- Angles are radians in code. Degrees are allowed only in config files, and are
  converted where the file is read.
- Any exception shows in the name: `alt_cm`, `vane_deg`, `rate_hz`.
- Loop rates in config files are in hertz (Hz).

## Frames

A **frame** is a set of three axes we measure positions and directions in.
Backyard flights are short and slow, so a flat-Earth world frame is enough.

| Frame | Origin | Axes | Used for |
|---|---|---|---|
| **NED** (world) | A fixed point on the ground, usually the take-off spot | **x** north, **y** east, **z** down | Position, velocity, gravity |
| **FRD** (body) | The vehicle's reference point (defined per vehicle) | **x** forward, **y** right, **z** down | Forces, torques, sensor axes |

Both are right-handed. "Down" is positive, so a vehicle 2 m above the ground has
`z = -2 m` in NED. Gravity in NED is `g = [0, 0, +9.81] m/s²`.

For the lander, "forward" is a chosen reference direction on the airframe (marked
on the vehicle), since it has no natural nose.

## Quaternions

A quaternion `q = [w, x, y, z]` stores a rotation in four numbers.

- **Scalar first:** `w` is the first element.
- **Hamilton** convention, right-handed.
- **Naming:** `q_a_b` rotates vectors from frame **b** into frame **a**:
  `v_a = q_a_b ⊗ v_b ⊗ q_a_b*`.
- **Attitude** is `q_ned_frd`: it takes a vector measured in the body frame and
  gives it in the world frame.

Worked example: the vehicle yawed 90° to the right (now facing east).
`q_ned_frd = [cos 45°, 0, 0, sin 45°] = [0.7071, 0, 0, 0.7071]`. A thrust along
body **x** (forward) of 1 N comes out as `[0, 1, 0]` N in NED: pointing east,
as expected.

PX4's `vehicle_attitude.q` uses the same convention (scalar first, body FRD to
world NED), so no conversion is needed at the PX4 boundary.

## Names

- Vectors carry their frame as a suffix: `vel_ned`, `torque_frd`.
- Rotations use the `q_a_b` / `dcm_a_b` pattern above.
- Files and folders: `snake_case`. C++ types: `PascalCase`.
