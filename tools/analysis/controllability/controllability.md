# Controllability study: method

This page explains what [`controllability.py`](controllability.py) works out
and how. The tool takes a vehicle with one ducted fan and jet vanes in its
exhaust, and answers three questions about hover:

1. **Effectiveness:** which axes can the inputs push, and what else moves with
   them?
2. **Kalman rank test:** can the inputs steer every state (position, velocity,
   attitude, rates), or are some out of reach?
3. **Authority:** is there enough torque on each axis, with margin, across the
   throttle range?

Run it:

    python3 tools/analysis/controllability/controllability.py vehicles/edf_lander/controllability.toml

It prints a Markdown report. Tests: `python3 -m pytest tools/analysis`.
The worked numbers below are the made-up round numbers the tests use, not the
lander's.

## Symbols

| Symbol | Meaning | Unit |
|---|---|---|
| T | Fan thrust | N |
| T_max, T_h | Thrust at full throttle; at hover, T_h = m·g | N |
| m, g | Vehicle mass; gravity, 9.81 | kg; m/s² |
| A_e | Jet area at the duct exit | m² |
| q | Dynamic pressure of the jet | Pa |
| S | Vane planform area | m² |
| a | Vane lift slope: side force per unit q·S per radian of deflection | 1/rad |
| δ, δ_max | Vane deflection; its limit either side of centre | rad |
| h | Distance from the CG down to a vane's centre of pressure | m |
| r₀ | Distance from the fan axis out to a vane's centre of pressure | m |
| d | Distance between the CG and the thrust line (CG offset) | m |
| I | Vehicle inertia about the CG, I_xx, I_yy, I_zz on the diagonal | kg·m² |
| I_r, Ω | Rotor inertia about its spin axis; rotor speed | kg·m²; rad/s |
| H | Rotor angular momentum, I_r·Ω | N·m·s |
| B | Effectiveness matrix: inputs to force and torque | — |

Frames and signs follow [`docs/conventions.md`](../../../docs/conventions.md):
body FRD (x forward, y right, z down), world NED.

## The vane model

The fan's exhaust is a jet with speed V. Thrust is the momentum the jet carries
away each second, T = ρ·A_e·V², so the jet's dynamic pressure is

    q = ½·ρ·V² = T / (2·A_e)

A vane in the jet acts like a small wing. Turned by a small angle δ, it makes
a side force

    F = q·S·a·δ

This holds while δ stays below stall (about 15°). Because q is proportional to
T, **vane force grows with throttle**: at low throttle the vanes have little
grip.

**Direction.** A positive δ is a right-hand turn about the vane's hinge axis.
It tilts the vane's chord towards (hinge × jet). The air is turned that way, so
the vane is pushed the opposite way, along (jet × hinge). Example: jet going
down (+z), hinge pointing forward (+x): the force is along z × x = +y, to the
right.

**Torque** about the CG is r × F, where r runs from the CG to the vane's
centre of pressure.

**Worked numbers.** T = 40 N, A_e = 0.005 m², S = 0.002 m², a = 3 /rad,
δ = 0.1 rad:

- q = 40 / (2 × 0.005) = 4000 Pa
- F = 4000 × 0.002 × 3 × 0.1 = 2.4 N
- at h = 0.15 m below the CG: torque = 0.15 × 2.4 = 0.36 N·m (roll)

## Check 1: effectiveness

The **effectiveness matrix B** lists, for each input, the force
[F_x, F_y, F_z] and torque [M_x, M_y, M_z] it makes. The inputs are
u = [T, δ₁ … δₙ]. B is worked out at a given thrust, with every vane centred.
The thrust column is per newton; the vane columns are per radian.

**Rank.** Take the rows that matter for hover: F_z (altitude) and the three
torques. If those four rows have rank 4, every one of those axes can be pushed
on its own. A rank of 3 means one is missing or tied to another.

**Side force.** A vane can't make a torque without also making a side force.
For each pure torque, the tool finds the smallest set of deflections that
makes it (the pseudo-inverse of B) and reports the side force that comes with
it. For a pair of vanes at arm h, a roll torque M comes with a side force of
M / h. With h = 0.15 m that is 6.7 N for every N·m. The side force pushes the
vehicle sideways while it rolls, so the position controller has to allow for
it.

## Check 2: Kalman rank test

The tool linearises the vehicle about hover: level, yaw zero, thrust = m·g,
vanes centred. The model has 12 states:

- position (3) and velocity (3), NED
- small attitude angles roll φ, pitch θ, yaw ψ (3)
- body rates p, q, r (3)

Its equations are ẋ = A·x + B·u:

- position changes with velocity
- velocity changes when the thrust tilts: v̇_x = −g·θ, v̇_y = +g·φ. The vanes'
  side forces also act on it directly (F / m).
- for small angles, the angles change with the rates
- the rates change with torque, ω̇ = I⁻¹·M, plus the **gyroscopic** term
  I⁻¹·(H × ω) from the spinning rotor

A system is **controllable** when its inputs can drive it from any state to
any other. The **Kalman test** checks this: stack [B, A·B, A²·B, …, A¹¹·B]
side by side and find the rank of the result. Rank 12 means controllable. If
the rank is lower, the directions it misses are the states the inputs cannot
reach, and the report names them. Each block is scaled to unit size first;
this doesn't change the rank, and it stops the large powers of A from hiding
the small ones.

Example: put the vanes on the fan axis (r₀ = 0). They can still roll and pitch,
but they have no lever arm for yaw. The rank drops to 10, and the two states
out of reach are yaw and yaw rate.

**Gyroscopic coupling.** The rotor's angular momentum H points along the fan
axis. When the vehicle rolls, H × ω makes a pitch torque, and the other way
round. The report gives H / I_xx: the size of this coupling as a rate. Compare
it with the attitude loop's bandwidth. If the two are close, the controller has
to cancel the coupling.

## Check 3: authority and margin

**Authority** is the largest torque the vanes can make on one axis while
holding the other two at zero, with every vane inside ±δ_max. The tool finds
it with a small linear program. It tries both directions and keeps the weaker
one. Thrust is left out, since it is busy holding altitude.

**Need** is the torque each axis has to cancel:

- **Roll and pitch:** a CG that sits d off the thrust line makes a torque
  T·d. Gravity acts at the CG, so it adds no torque about it. Both the
  disturbance and the vane force grow with T, so **the roll and pitch margin
  is the same at every throttle**. (Plan step 5b's m·g·d is the same thing at
  hover.)
- **Yaw:** when the rotor speeds up, the motor pushes the body the other way
  with a torque I_r·dΩ/dt. Here dΩ/dt = (Ω_max − Ω_h) / t_spool, for a step
  from hover to full throttle, where Ω_h = Ω_max·√(T_h / T_max). On top of
  that comes any leftover swirl torque, scaled with thrust. The spin-up part
  doesn't shrink at low throttle, but vane force does, so **yaw is weakest at
  low throttle**.

**Margin** = authority / need. An axis passes when the margin is at least the
required factor (1.5 for the lander). The report also gives the fastest rotor
spin-up the vanes can hold in yaw at hover. That is a limit on how quickly the
controller may change throttle.

**Worked numbers.** (These are the test's made-up numbers.)

- dF/dδ = 4000 × 0.002 × 3 = 24 N/rad
- δ_max = 15° = 0.262 rad
- Roll (two vanes at h = 0.15 m): 2 × 24 × 0.15 × 0.262 = 1.89 N·m
- Yaw (four vanes at r₀ = 0.03 m): 4 × 24 × 0.03 × 0.262 = 0.75 N·m
- Need for roll, with m = 2.14 kg and d = 1 cm at hover: 2.14 × 9.81 × 0.01 =
  0.21 N·m

## What the model leaves out

- **Vane drag.** Each vane also takes a little thrust away. This is small at
  δ ≤ 15° and ignored here.
- **Stall and non-linear lift** above about 15°. The tool keeps δ within
  δ_max.
- **Servo speed and spool lag.** These are about how fast the vanes and the
  fan respond. This check only asks whether they have the authority.
- **Ground effect, wind, and the jet's spread** before it reaches the vanes.
- **Trim.** If the CG is off the thrust line, the vanes sit slightly
  deflected at hover. The linearisation still uses centred vanes. Because B
  scales with T, the rank results don't change.
