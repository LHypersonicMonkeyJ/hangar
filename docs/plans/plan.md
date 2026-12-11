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

- [x] Controllability study tool (2026-12-09):
      `tools/analysis/controllability/controllability.py`, method in
      `controllability.md` next to it, candidate inputs (all estimates)
      in `vehicles/edf_lander/controllability.toml`. Three checks:
      effectiveness matrix rank, Kalman rank test at hover, torque authority
      and margin per axis across throttle.
      First run on the candidate layout (4 vanes, 40 × 25 mm, 15 cm below
      the CG): controllable (rank 12 of 12); roll and pitch margin 1.9 at
      every throttle; **yaw fails everywhere** (margin 0.29 at hover, 0.68
      at full), because spinning the rotor up from hover to full in 0.2 s
      needs about 0.56 N·m. The vanes can hold that only if hover to full
      takes at least about 1.5 s. Rotor gyroscopic coupling between roll and
      pitch is about 8.5 rad/s. All of this rests on estimates (rotor
      inertia, spool time, swirl, lift slope). Report saved as
      `tools/analysis/controllability/results/edf_lander_candidate.md`.
- [ ] Yaw authority: decide between a throttle slew limit, bigger or
      further-out vanes, or another yaw source. Needs bench numbers 9d and
      9e first; re-run the controllability tool with them.
      Explanation and recommendations (2026-12-10) in
      `tools/analysis/controllability/results/edf_lander_candidate.md`:
      only yaw depends on the spool time Δt (the spin-up torque is
      I_r·ΔΩ/Δt). In order: measure (9b, 9d, 9e); a rotor-acceleration limit
      (about 960 rad/s², hover to full ≥ 1.5 s), feed-forward of the reaction
      torque, and roll/pitch priority over yaw in the controller; then a
      longer vane chord or an anti-swirl stator; a reaction wheel or
      counter-rotating fans only as a last resort.
- [ ] Yaw step-response check in the controllability tool: peak heading
      swing for a throttle step at a chosen rotor-acceleration limit, with
      vanes saturating at ±15° and vane force growing with thrust. Method
      page section and tests with hand-worked numbers. A rough scratch model
      gave about 70° at 0.2 s and about 18° at 0.5 s for hover to full.
- [~] Sizing study. The core parts are fixed (decision log, 2026-12-06): one
      Freewing 90 mm 8S EDF, its 120 A ESC, an 8S battery (2 × 4S) and the
      Pixhawk 6C Mini. The study works out the remaining parts and the
      vehicle's performance, one step at a time. Each step is planned and
      approved before it starts. Estimates are marked *estimate* until they
      are measured.

  **Step 1: write down the known parts.** Done 2026-12-06. Notes in our own words, with links
  to the sources (rule 6).
  - [x] 1a. Rewrite `hardware/propulsion/freewing_90mm_8s.md`: specs
        (KV 1350, 4075 inrunner, 552 g, 8S, 110–119 A, 5.6–5.9 kg thrust),
        geometry from the outline drawing (93 mm duct outside, about 90 mm
        inside, 102 mm inlet lip, 127 mm long, mounting holes), and worked
        numbers: about 3.4 kW electrical at full throttle, about 40,000 rpm
        no-load, exit area A_e ≈ 5.1×10⁻³ m² (tail cone about 40 mm, to be
        measured), exhaust speed about 95 m/s at full thrust. The rated
        thrust implies 0.79 overall efficiency, so it is probably
        optimistic (check in 9c).
  - [x] 1b. New `hardware/propulsion/freewing_120a_esc.md`: 120 A continuous /
        140 A peak, 3–8S, PWM throttle (not DShot), built-in BEC
        (5.2/6.0/7.4 V, 8 A continuous / 20 A peak), programmable settings, and
        protections. Gotchas for a lander: low-voltage and over-temperature
        protection drop output to 50%; 0.25 s of lost signal stops the motor;
        the manual advises soft start for large fans. Notes only, no settings
        are changed (rule 4).
  - [x] 1c. `hardware/flight_controllers/pixhawk_6c_mini.md`: add the mass
        (39.2 g) and its source.
  - [x] 1d. `vehicles/edf_lander/properties.md`: fan and ESC set to *chosen*,
        qty 1, linked to their notes; fill in the known masses.
  - [x] 1e. Vendor files (`Freewing_120A_ESC_Manual.pdf`,
        `Freewing_90mm8S_outline.jpg`): local copies only, in
        `hardware/propulsion/` and ignored by git (2026-12-10; see the
        decision log). The notes name each document; add the maker's URLs
        once we have them.
  - [x] 1f. Fix `vehicles/edf_lander/README.md`, `docs/px4_notes.md` and
        `vehicle.toml` where they say the ESC uses DShot. The ESC stays on
        AUX 1, now as PWM. Log the PWM-vs-DShot question (below).
  - Check: links resolve; numbers match the manual and drawing; no vendor
    text copied.

  **Step 2: tool and inputs.** The study code, with nothing sized yet.
  Detailed plan for 2b–2d, waiting for approval:
  [`docs/plans/sizing_step2.md`](sizing_step2.md).
  - [x] 2a. `tools/requirements.txt`: `tomli` for Python < 3.11, `pytest`,
        plus `numpy` and `scipy` (landed with the controllability study,
        2026-12-09).
  - [ ] 2b. `vehicles/edf_lander/sizing.toml`: the known parts from step 1,
        the requirements (thrust-to-weight ≥ 2.0, CG offset 1 cm with 1.5×
        margin, servo margin 3×) and constants (g, ρ, usable battery 80%).
  - [ ] 2c. `tools/analysis/edf_sizing/edf_sizing.py`: reads the TOML, one
        pure function per equation, prints a Markdown report.
  - [ ] 2d. `tools/analysis/edf_sizing/tests/test_edf_sizing.py`: loading the
        inputs, and the step 1 worked numbers (power, exit area, exhaust
        speed).
  - Check: `python3 -m pytest tools/analysis` passes.

  **Step 3: mass budget for the parts not yet chosen.** Estimates for
  avionics (receiver, GPS, power module), servos, vanes, kill switch, frame,
  legs and wiring, each with its reasoning, in `sizing.toml` and
  `properties.md`. The battery's mass comes from its energy (about 6 g per Wh,
  *estimate*).
  - [ ] 3a. List each part with its estimated mass and where the estimate
        comes from.
  - [ ] 3b. Mass function in the tool, with a test using made-up round
        numbers.
  - Check: the all-up mass without a battery comes out about 1.4 kg.

  **Step 4: battery.** 8S is fixed; choose the capacity.
  - [ ] 4a. Hover current I_h = I_max · (T_h/T_max)^1.5 (momentum theory),
        where T_h is thrust at hover = m·g, and hover time
        t = 0.8 · C / I_h, where C is capacity in Ah.
  - [ ] 4b. Sweep 3000–6000 mAh: mass, thrust-to-weight, hover throttle, hover
        time, minimum C-rating (140 A / C).
  - [ ] 4c. Recommend a capacity: the longest hover with thrust-to-weight
        ≥ 2.0. Worked example: 4000 mAh gives about 2.14 kg, thrust-to-weight
        2.7, hover current about 26 A, about 7 min of hover, battery 35C or more.
  - Check: tests reproduce the worked example; you choose the pack.

  **Step 5: vanes.** Four vanes in a cross at the duct exit.
  - [ ] 5a. Force from one vane F = q · S · a · δ, where q = T / (2·A_e) is the
        jet's dynamic pressure, S the vane area, a the lift slope per radian
        and δ the deflection (≤ 15° to stay below stall). The force grows with
        throttle.
  - [ ] 5b. Roll and pitch: a pair of vanes at arm h below the CG must cancel
        a 1 cm CG offset (torque m·g·0.01) with 1.5× margin. Solve for S.
        (Strictly the torque is T·d, which is m·g·d at hover; since vane
        force also grows with T, the margin is the same at every throttle.
        See `tools/analysis/controllability/controllability.md`.)
  - [ ] 5c. Yaw: four vanes at radius r from the fan axis must cancel the
        reaction to the rotor speeding up (I_rotor · dω/dt) plus any leftover
        swirl. Both are estimates until step 9; yaw is expected to be the
        tight axis.
  - [ ] 5d. Choose vane size, hinge position and the vane mount's distance
        below the CG.
  - Check: tests for force and torque against a hand-worked case.
  - Use `tools/analysis/controllability/controllability.py` (vane model, authority and
    margin per axis) for 5a–5d; move the chosen numbers from
    `controllability.toml` into `sizing.toml` / `vehicle.toml`.

  **Step 6: servos.**
  - [ ] 6a. Hinge moment at full throttle = F × (distance from hinge to centre
        of pressure); required servo torque = 3 × that. Worked example: about
        0.17 kg·cm, so under 1 kg·cm with margin.
  - [ ] 6b. Speed and update rate: fast enough that the vanes don't limit the
        attitude loop (target ≤ 0.1 s per 60°); PWM rate PX4 can drive on MAIN.
  - [ ] 6c. Power: four servos' stall current against the ESC BEC's 8 A
        continuous. Decide: power the servo rail from the ESC BEC, or fit a
        separate one.
  - [ ] 6d. Write the requirements into `hardware/servos/` and pick a servo.

  **Step 7: electrical parts.** Ratings from 8S (33.6 V full) and 140 A
  peak.
  - [ ] 7a. Power module: 8S, and either carries 140 A or senses it, plus
        5 V for the Pixhawk.
  - [ ] 7b. Hardware kill switch: rated above 140 A at 34 V (rule 4: safety).
  - [ ] 7c. Battery connector and wires: connector rated 120 A or more
        continuous; wire gauge for 120 A over short runs.
  - [ ] 7d. Add the chosen parts to `properties.md`; start `wiring.md`.

  **Step 8: performance and config.**
  - [ ] 8a. Summary: mass, thrust-to-weight, hover throttle/current/power,
        hover time, maximum climb acceleration (T_max/m − g), exhaust speed,
        torque margin per axis, how long full throttle can last.
  - [ ] 8b. ESC 50% cut (rule 4: safety): check thrust at 50% power
        (≈ 0.5^(2/3) · T_max ≈ 35 N) against the weight (≈ 21 N), and
        recommend ESC settings for the lander.
  - [ ] 8c. Write `vehicles/edf_lander/sizing.md` (method, symbols, worked
        numbers, results).
  - [ ] 8d. Fill `vehicle.toml`: mass, battery, fan and vane positions;
        mark estimates.

  **Step 9: bench checks that replace estimates.** You run these on the bench.
  - [ ] 9a. Weigh the ESC and every part as it arrives.
  - [ ] 9b. Measure the tail-cone diameter (sets A_e).
  - [ ] 9c. Thrust stand: thrust and current at each throttle step (confirms
        the rated 5.6–5.9 kg and the 1.5 power law).
  - [ ] 9d. Spool time from hover to full and back (the spool lag question).
  - [ ] 9e. Yaw torque on the stand during steady running and throttle steps
        (sets the yaw requirement in 5c).
  - Then re-run the tool with measured numbers and update `sizing.md`.

### Next

- [ ] Bench check on the Pixhawk 6C Mini (`docs/px4_notes.md`, "Outputs"):
      confirm AUX 1–6 = FMU channels 1–6 with the QGroundControl actuator test
      (one servo, no fans connected), and fit a BEC on the servo rail.
- [x] `properties.md` for the lander: parts list and mass budget (masses TBD).
      Used instead of the template's `bom.md`.
- [ ] Fill in `properties.md` masses once parts are chosen and weighed; copy
      the total into `vehicle.toml`.
- [ ] `wiring.md` for the lander (copy from `vehicles/_template/`) once parts
      are chosen.
- [ ] PX4: work out how the control allocator could describe jet vanes.

### Later

- [ ] Stock PX4 tethered hover (goal 1).
- [ ] Our own PX4 module: attitude, then altitude, then position (goals 2–3).
- [ ] Companion computer and vision landing (goal 4).

### Open questions

- Can PX4's allocator handle vane force that changes with throttle?
- Does stock PX4 hover tolerably with 0.1–0.3 s EDF spool lag?
- The Freewing 120 A ESC takes PWM throttle, not DShot, so it gives no RPM
  telemetry. Keep it, or switch to an 8S, ≥ 120 A DShot ESC with telemetry?
  This changes the "ESCs on AUX for DShot" decision (2026-11-19).
- With one fan, is yaw authority from the vanes enough against rotor spin-up
  torque and swirl? (Sizing step 5c, bench step 9e.)

## Decision log

- 2026-12-10 — **Plans live in `docs/plans/`.** This running plan moved from
  the repo root to `docs/plans/plan.md`; each detailed plan for upcoming work
  gets its own file next to it (first: `sizing_step2.md`).
- 2026-12-10 — **Vendor documents stay out of the repo.** Manuals,
  drawings and datasheets are the maker's copyright, and this repo is public
  (MIT). Keep local copies next to the notes and list them in `.gitignore`.
  The notes name each document (title, document code) and link to the
  maker's or seller's page. This replaces the 2026-12-06 choice to keep them
  in `hardware/propulsion/`.
- 2026-12-10 — **One folder per study** in `tools/analysis/`: script,
  method page, `tests/` and `results/` (saved reports) together, for example
  `tools/analysis/controllability/`. Models shared by several studies, such
  as `vane_model.py`, stay in `tools/analysis/`. Vehicle inputs stay in
  `vehicles/<name>/` (rule 5).
- 2026-12-09 — **`tools/analysis/` for engineering studies.** Each study
  reads a vehicle TOML, has one pure function per equation, prints a Markdown
  report, and has a method page and tests. The sizing study moves there too
  (`tools/analysis/edf_sizing.py`). Plain scripts for now; notebooks may come
  later and would only call the tested functions. Flight-log tools get their
  own folder when they arrive.
- 2026-12-06 — **Lander core parts fixed.** One Freewing 90 mm 12-blade 8S
  EDF (single fan; roll, pitch and yaw all from vanes), the Freewing 120 A
  ESC, an 8S battery from 2 × 4S, and the Pixhawk 6C Mini. The sizing study
  now works out the remaining parts and performance from these, step by step,
  instead of comparing fan counts.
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
