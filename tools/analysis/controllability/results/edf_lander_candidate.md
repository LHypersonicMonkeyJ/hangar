# Controllability results: EDF lander, candidate layout

Results from 2026-12-10 for the candidate layout in
[`vehicles/edf_lander/controllability.toml`](../../../../vehicles/edf_lander/controllability.toml).
The method is in [`controllability.md`](../controllability.md).

This file has two parts. Part 1 explains the results in plain words and works
through the numbers by hand. It ends with recommendations. Part 2 is the
tool's report, unchanged. To update this file, re-run the tool and replace
part 2. Then check that the numbers in part 1 still match it.

**Every input is an estimate.** The layout is a first guess for trying out
the tool, not a design. The numbers will move once the bench checks in
`docs/plans/plan.md` (step 9) replace the estimates.

---

# Part 1: what the results mean

## Short answer

- **Roll and pitch: enough.** The margin is 1.92 at every throttle; the
  requirement is 1.5.
- **Yaw: not enough for fast throttle changes.** At hover the vanes make
  0.172 N·m of yaw torque. A hover-to-full throttle step in 0.2 s needs
  0.598 N·m, so the margin is 0.29.
- **The yaw result depends on how fast the throttle changes.** Roll and pitch
  results don't depend on it at all. If going from hover to full takes
  0.84 s or longer, the vanes can just hold yaw (margin 1.0). From about
  1.46 s, they have the 1.5× margin. Small throttle corrections are fine at
  any speed the fan can manage.
- **In principle every state can be steered.** The Kalman rank test gives
  rank 12 of 12. That test says nothing about how much force there is; the
  authority check above covers that.

## The candidate layout

| Item | Value | Source |
|---|---|---|
| Mass m | 2.14 kg | *estimate*: plan step 4 worked example, 4000 mAh pack |
| Vehicle inertia I_xx = I_yy, I_zz | 0.0214, 0.0107 kg·m² | *estimate*: solid cylinder, radius 0.10 m, height 0.30 m |
| Full thrust T_max | 55 N | rated 5.6 kg; probably optimistic |
| Jet exit area A_e | 5.1×10⁻³ m² | from the outline drawing; tail cone to be measured (bench 9b) |
| Rotor inertia I_r | 8.0×10⁻⁵ kg·m² | *estimate*: fan disc 40 g at r 45 mm, plus motor rotor 200 g at r 20 mm |
| Rotor speed at full Ω_max | 35,000 rpm = 3,665 rad/s | *estimate*: about 40,000 rpm with no load, less under load |
| Vanes | 4 in a cross, each 40 × 25 mm (S = 1.0×10⁻³ m²) | *estimate* |
| Vane lift slope a | 2.5 per radian | *estimate* |
| Vane deflection limit δ_max | ±15° = 0.262 rad | stays below stall |
| Vane distance below the CG, h | 0.15 m | *estimate* |
| Vane distance from the fan axis, r₀ | 0.032 m | midway between the tail cone (20 mm) and the duct wall (45 mm) |
| CG offset from the thrust line, d | 0.01 m | requirement |
| Spool time Δt, hover to full | 0.2 s | *estimate* in the 0.1–0.3 s range (bench 9d) |
| Swirl torque at full throttle | 0.1 N·m | a guess (bench 9e) |
| Required margin | 1.5 | requirement |

Hover thrust is T_h = m·g = 2.14 × 9.81 = 21.0 N. That is 38.2% of full
thrust, so the thrust-to-weight ratio is 55 / 21.0 = 2.62.

## Step 0: how hard one vane pushes

All the other numbers start here.

The jet's **dynamic pressure** q measures how hard the air hits whatever is in
its way. Thrust equals the momentum the jet carries away each second, so
q = T / (2·A_e). At hover:

    q = 21.0 / (2 × 0.0051) ≈ 2,060 Pa

A vane turned by an angle δ makes a side force F = q·S·a·δ. Per radian of
deflection, at hover:

    q·S·a = 2,060 × 0.001 × 2.5 = 5.15 N/rad

At the full 15° that is 5.15 × 0.262 = 1.35 N per vane.

**Vane force grows in step with thrust,** because q is proportional to T. At
full thrust every vane number is 55 / 21.0 = 2.62 times larger. At 30%
thrust it is 0.79 times the hover value.

## Check 1: which axes the inputs can push

The tool builds the **effectiveness matrix**: for each input (thrust and the
four vanes), the force and torque it makes about the CG. Part 2 shows it.
Its numbers come from step 0:

- **Roll and pitch:** a vane 0.15 m below the CG makes
  5.15 × 0.15 = 0.772 N·m per radian.
- **Yaw:** the same vane is only 0.032 m from the fan axis, so it makes
  5.15 × 0.032 = 0.165 N·m per radian. **The yaw lever is about 5 times
  shorter than the roll and pitch lever.** That is the root of the yaw
  problem.

The rows for altitude, roll, pitch and yaw have rank 4. So each of those can
be pushed on its own, without moving the others.

**Roll and pitch come with a sideways push.** A vane can't make a torque
without also making a side force. For a vane pair at h = 0.15 m, each N·m of
roll torque comes with 1 / 0.15 = 6.67 N of side force. Holding the 1 cm CG
offset takes 0.21 N·m. That means about 1.4 N sideways all the time. To
cancel it, the vehicle has to lean by about 1.4 / 21 ≈ 0.07 rad (about 4°),
so the position controller must allow for this. Yaw makes no side force,
because the four vanes' side forces cancel.

## Check 2: can every state be reached?

The tool describes hover with 12 states: position (3), velocity (3),
attitude angles (3) and body rates (3). The **Kalman rank test** asks whether
thrust and the vanes together can drive all 12 anywhere. The rank is 12 of
12, so they can.

This only says that each state can be reached somehow. It says nothing about
whether there is enough force. Check 3 answers that.

**Gyroscopic coupling.** The spinning rotor has angular momentum
H = I_r·Ω_h:

- Ω_h is the rotor speed at hover. Thrust goes as speed squared, so
  Ω_h = Ω_max·√(T_h / T_max) = 3,665 × √0.382 ≈ 2,265 rad/s (about
  21,600 rpm).
- H = 8×10⁻⁵ × 2,265 = 0.181 N·m·s.

When the vehicle rolls, this H makes a pitch torque, and a pitch rate makes a
roll torque. The coupling rate is H / I_xx = 0.181 / 0.0214 = 8.5 rad/s, about
1.3 Hz. An attitude loop running at a few Hz is close to this, so the
controller should cancel the coupling rather than ignore it.

## Check 3: is there enough torque?

The tool compares two numbers for each axis:

- **Authority:** the largest torque the vanes can make on that axis while
  holding the other two at zero, with every vane within ±15°.
- **Need:** the torque the axis has to cancel.

**Margin = authority / need.** The axis passes when the margin is at least
1.5. The extra 50% covers errors in the estimates, gusts, and the controller
needing room to correct.

### Roll and pitch: pass, and the speed of throttle changes doesn't matter

- **Authority:** two vanes push on each of these axes, so at hover
  2 × 5.15 × 0.15 × 0.262 = 0.404 N·m.
- **Need:** a CG that sits d = 1 cm off the thrust line makes a torque T·d.
  At hover that is 21.0 × 0.01 = 0.21 N·m.
- **Margin:** 0.404 / 0.21 = 1.92.

**Why the margin is the same at every throttle.** The disturbance T·d and the
vane force both grow in step with T, so their ratio stays fixed. That is why
every row of the table in part 2 shows 1.92 for roll and pitch. Neither
number involves the spool time Δt, so these results don't depend on it.

### Yaw: fails, and it depends on the throttle speed Δt

**Authority.** All four vanes push on yaw. At hover that gives
4 × 5.15 × 0.032 × 0.262 = 0.172 N·m. This doesn't depend on Δt either. It
grows with thrust: 0.136 N·m at 30%, 0.452 N·m at full.

**Need.** Yaw has two loads:

1. **The reaction to the rotor speeding up.** The motor turns the rotor one
   way, so it pushes the body the other way with torque I_r·dΩ/dt. Here
   dΩ/dt is how fast the rotor speed changes. The tool uses the hardest
   ordinary case, a step from hover to full throttle in Δt seconds:

       ΔΩ = Ω_max − Ω_h = 3,665 − 2,265 = 1,400 rad/s
       dΩ/dt = ΔΩ / Δt = 1,400 / 0.2 = 7,004 rad/s²
       spin-up torque = I_r · dΩ/dt = 8×10⁻⁵ × 7,004 = 0.560 N·m

   **This is the term that depends on Δt.** Halve Δt and this torque
   doubles. It also helps to think of the total: the rotor gains angular
   momentum I_r·ΔΩ = 8×10⁻⁵ × 1,400 = 0.112 N·m·s, and the vanes must soak up
   the same amount from the body. Δt only decides how fast it arrives.
   Spread over 0.2 s it is 0.56 N·m; over 1 s, 0.112 N·m.
2. **Swirl.** The fan leaves some spin in the jet, which twists the body
   steadily. The guess is 0.1 N·m at full, scaled with thrust, so
   0.1 × 0.382 = 0.038 N·m at hover. This doesn't depend on Δt.

At hover: need = 0.560 + 0.038 = 0.598 N·m. Margin = 0.172 / 0.598 = **0.29**.

**How the yaw margin at hover changes with Δt.** Each row is the same sum
with a different Δt:

| Δt, hover to full | dΩ/dt (rad/s²) | Spin-up torque (N·m) | Need with swirl (N·m) | Margin (authority 0.172 N·m) |
|---|---|---|---|---|
| 0.1 s | 14,000 | 1.121 | 1.159 | 0.15 ✗ |
| **0.2 s (used here)** | **7,004** | **0.560** | **0.598** | **0.29 ✗** |
| 0.3 s | 4,670 | 0.374 | 0.412 | 0.42 ✗ |
| 0.5 s | 2,800 | 0.224 | 0.262 | 0.66 ✗ |
| 0.84 s | 1,670 | 0.134 | 0.172 | 1.00 (just holds) |
| 1.0 s | 1,400 | 0.112 | 0.150 | 1.15 |
| 1.46 s | 960 | 0.077 | 0.115 | 1.50 ✓ |
| 2.0 s | 700 | 0.056 | 0.094 | 1.83 ✓ |

The last line of the tool report comes from turning this round. With the 1.5
margin, the vanes can spend 0.172 / 1.5 = 0.115 N·m. Swirl takes 0.038 N·m of
that, which leaves 0.077 N·m for spin-up. So the rotor may speed up at most
0.077 / 8×10⁻⁵ ≈ 960 rad/s², and hover to full takes at least
1,400 / 960 = 1.46 s.

**Δt is partly a choice.** The fan and ESC set a lower limit: the rotor can't
spool faster than that (estimated 0.1–0.3 s). The controller can always
change throttle more slowly than the fan's limit. So the yaw problem is
really about how fast the controller is allowed to change throttle, and that
limit can be set in software.

**The size of the throttle step matters as much as Δt.** A smaller step needs
a smaller change in rotor speed. Here each step starts at hover and takes
0.2 s:

| Step from hover to | Rotor speed change ΔΩ (rad/s) | Need (N·m) | Margin |
|---|---|---|---|
| 45% thrust (+18%) | 194 | 0.116 | 1.49 |
| 50% thrust (+31%) | 327 | 0.169 | 1.02 |
| 60% thrust | 575 | 0.268 | 0.64 |
| 80% thrust | 1,014 | 0.444 | 0.39 |
| 100% thrust | 1,400 | 0.598 | 0.29 |

A +10% thrust correction, the size an altitude controller makes all the time,
needs ΔΩ ≈ 110 rad/s. At 960 rad/s² that takes 0.12 s, about as fast as the
fan can spool anyway. **So only large, fast throttle changes run out of yaw
authority.**

**Reading the yaw column in part 2.** Each row shows the vanes' authority at
that thrust. Against it, the tool sets the same hover-to-full spin-up torque
(0.560 N·m), plus the swirl at that thrust. The need column therefore
barely changes (0.59 to 0.66 N·m), while authority grows with thrust. That is
why the margin climbs from 0.23 at 30% to 0.68 at full but never reaches 1.5.
Each row answers: "if the rotor took the hover-to-full speed change while
running at this thrust, would the vanes hold yaw?" It is a simple, safe-side
test, not an exact model of a real step.

### What a failing yaw margin looks like in flight

A margin below 1 doesn't mean the vehicle tips over. It means the vanes hit
their 15° limit and **the heading swings** until the rotor stops speeding up.
After that the vanes bring the heading back. Roll and pitch are not affected,
since they have their own vane pairs and keep their margin of 1.92.

To get a feel for the size of the swing, I ran a rough model (a scratch
script, not part of the tool). It has one yaw axis, a hover-to-full step,
vanes that respond instantly and stop at ±15°, vane force growing with thrust
during the step, and an ideal controller:

| Δt, hover to full | Peak heading error |
|---|---|
| 0.2 s | about 70° |
| 0.3 s | about 55° |
| 0.5 s | about 18° |
| 0.84 s or more | close to 0° |

A real controller and servos are slower, so real swings would be bigger than
these. The model also shows that the tool's 1.46 s is on the safe side: it
uses only the hover grip, but the grip grows as thrust rises during the step.

## Which estimates matter most

| Estimate | What it changes | How it changes the yaw margin | Replaced by |
|---|---|---|---|
| Spool time Δt | Yaw need | spin-up torque ∝ 1/Δt | bench 9d |
| Rotor inertia I_r | Yaw need, gyro coupling | spin-up torque ∝ I_r | bench 9e (yaw torque on the stand) |
| Rotor speed Ω_max | Yaw need, gyro coupling | spin-up torque ∝ ΔΩ | bench 9c and 9d |
| Swirl torque | Yaw need | small at hover (0.038 of 0.598 N·m) | bench 9e |
| Lift slope a | All authority | authority ∝ a | a vane test later |
| Exit area A_e | All authority | authority ∝ 1/A_e | bench 9b |
| Thrust T_max | Hover point, Ω_h | changes ΔΩ | bench 9c |

Example: if the real spool time is 0.3 s and I_r is 30% lower, the spin-up
torque drops to 0.56 × (0.2 / 0.3) × 0.7 = 0.26 N·m. The margin rises to
about 0.172 / 0.30 = 0.58. That is still short, but the gap shrinks from
about 5× to about 2.6×.

## Recommendations

In order: cheapest and most certain first.

1. **Measure before changing hardware.** Do bench checks 9d (spool time),
   9e (yaw torque on the stand during steady running and throttle steps) and
   9b (tail cone, which sets A_e). Then re-run the tool and replace part 2.
2. **Handle yaw in the controller.** It costs nothing and is needed anyway:
   - **Limit how fast the rotor may speed up** to what the vanes can hold.
     Today's estimate is about 960 rad/s², which is hover to full in about
     1.5 s. Small altitude corrections are not slowed (see above). A lander
     rarely needs a hover-to-full step faster than that, but check the abort
     and climb-out cases against it.
   - **Feed forward the known reaction torque.** The controller knows the
     throttle command, so it can work out I_r·dΩ/dt and turn the vanes ahead
     of time. It doesn't have to wait for heading error to build.
   - **Give roll and pitch priority over yaw when the vanes saturate.** A
     heading swing is tolerable; losing roll or pitch is not. PX4's
     allocator needs checking for this with jet vanes (open question in
     `docs/plans/plan.md`).
3. **Cheap hardware changes, if 1 and 2 are not enough:**
   - **A longer vane chord,** for example 40 → 60 mm, gives 1.5× authority.
     The span is already the full 25 mm between the tail cone and the duct
     wall, and r₀ can't grow past the duct wall.
   - **A fixed anti-swirl stator** cancels the steady swirl, so the vanes
     don't spend authority on it.
   - Both add mass and drag, which go into sizing step 5.
4. **Change the core layout only as a last resort:** a reaction wheel for
   yaw, or two counter-rotating fans. Either would reopen the core-parts
   decision of 2026-12-06.

A useful addition to the tool would be a **yaw step-response check**: a tested
version of the rough model above, giving the peak heading swing for a chosen
throttle limit. The peak swing is what matters in flight; a static margin of
0.29 sounds worse than the real effect.

## After the bench checks

1. Put the measured numbers into
   `vehicles/edf_lander/controllability.toml`, with a comment saying where
   each one came from.
2. Run `python3 tools/analysis/controllability/controllability.py vehicles/edf_lander/controllability.toml`.
3. Save the report as a new results file. Keep this one, so the estimate-based
   and measured results can be compared.

---

# Part 2: tool report (generated, not edited by hand)

Produced by
`python3 tools/analysis/controllability/controllability.py vehicles/edf_lander/controllability.toml`
on 2026-12-10.

# Controllability: edf_lander

Inputs are estimates unless the input file says otherwise. Method: `tools/analysis/controllability/controllability.md`.

- Mass 2.14 kg, hover thrust T_h = m·g = 21 N, max thrust 55 N (thrust-to-weight 2.62, hover at 38.2 % of max thrust)
- 4 vanes, deflection limit ±15°

## 1. Effectiveness at hover

Force (N) and torque (N·m) per newton of thrust (T) or per radian of vane deflection, body FRD, about the CG.

| | T | vane_px | vane_nx | vane_py | vane_ny |
|---|---|---|---|---|---|
| F_x | 0 | 0 | 0 | -5.15 | -5.15 |
| F_y | 0 | 5.15 | 5.15 | 0 | 0 |
| F_z | -1 | 0 | 0 | 0 | 0 |
| M_x | 0 | -0.772 | -0.772 | 0 | 0 |
| M_y | 0 | 0 | 0 | -0.772 | -0.772 |
| M_z | 0 | 0.165 | -0.165 | 0.165 | -0.165 |

Rank of [F_z, M_x, M_y, M_z]: **4 of 4** — altitude, roll, pitch and yaw each have authority.

Side force that comes with a pure torque (smallest-deflection allocation):

| Torque axis | F_x per N·m | F_y per N·m |
|---|---|---|
| roll | 0 | -6.67 |
| pitch | 6.67 | 0 |
| yaw | 0 | 0 |

## 2. Kalman rank test, hover

Rank of [B, AB, …, A¹¹B]: **12 of 12** — **controllable**: the inputs can reach every state.

Rotor angular momentum at hover H = I_r·Ω_h = 0.181 N·m·s. It couples roll and pitch: H / I_xx ≈ 8.47 rad/s, so a roll rate makes a pitch acceleration (and back). The attitude controller has to allow for it.

## 3. Torque authority across throttle

Authority = largest torque the vanes make on one axis with the other two at zero. Need: roll/pitch T·d with d = 1 cm CG offset; yaw I_r·dΩ/dt (hover to full in 0.2 s, dΩ/dt = 7,004 rad/s²) plus swirl. Pass when margin ≥ 1.5.

| Thrust | T (N) | Roll auth / need (N·m) | margin | Pitch auth / need | margin | Yaw auth / need | margin |
|---|---|---|---|---|---|---|---|
| 30 % | 16.5 | 0.318 / 0.165 | 1.92 ✓ | 0.318 / 0.165 | 1.92 ✓ | 0.136 / 0.59 | 0.23 ✗ |
| 38.2 % (hover) | 21 | 0.404 / 0.21 | 1.92 ✓ | 0.404 / 0.21 | 1.92 ✓ | 0.172 / 0.598 | 0.288 ✗ |
| 50 % | 27.5 | 0.529 / 0.275 | 1.92 ✓ | 0.529 / 0.275 | 1.92 ✓ | 0.226 / 0.61 | 0.37 ✗ |
| 60 % | 33 | 0.635 / 0.33 | 1.92 ✓ | 0.635 / 0.33 | 1.92 ✓ | 0.271 / 0.62 | 0.437 ✗ |
| 70 % | 38.5 | 0.741 / 0.385 | 1.92 ✓ | 0.741 / 0.385 | 1.92 ✓ | 0.316 / 0.63 | 0.502 ✗ |
| 80 % | 44 | 0.847 / 0.44 | 1.92 ✓ | 0.847 / 0.44 | 1.92 ✓ | 0.361 / 0.64 | 0.564 ✗ |
| 90 % | 49.5 | 0.953 / 0.495 | 1.92 ✓ | 0.953 / 0.495 | 1.92 ✓ | 0.407 / 0.65 | 0.625 ✗ |
| 100 % | 55 | 1.06 / 0.55 | 1.92 ✓ | 1.06 / 0.55 | 1.92 ✓ | 0.452 / 0.66 | 0.684 ✗ |

Every axis passes from **no thrust level** in the sweep.
At hover the vanes can hold a rotor acceleration of 960 rad/s² in yaw (hover to full in no less than 1.46 s).

