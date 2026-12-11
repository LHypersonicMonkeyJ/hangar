# Freewing 120 A ESC, 8S

The electronic speed controller (ESC) sold to drive the
[Freewing 90 mm 8S EDF](freewing_90mm_8s.md). It turns a throttle command
from the flight controller into three-phase power for the fan's brushless
motor. It also has a built-in BEC (battery eliminator circuit: a regulator
that gives a low voltage for servos and receivers).

Source: the maker's user manual for the 120 A ESC, document code
HW-SM100DUL-20161226. It comes with the ESC and from the seller. The manual is
the maker's copyright, so it is not in this repo: keep your own copy as
`hardware/propulsion/Freewing_120A_ESC_Manual.pdf`, which git ignores. The
manual is printed in English and Chinese; the content is the same. Everything below
is our own summary. Nothing has been measured yet.

## Ratings

| Item | Value |
|---|---|
| Continuous current | 120 A |
| Peak current | 140 A (the manual gives no time limit) |
| Battery | 3–8S LiPo (up to 33.6 V on a full 8S pack) |
| Throttle input | **PWM** (the standard servo pulse). No DShot, no telemetry. |
| BEC output | 5.2, 6.0 or 7.4 V (selectable); 8 A continuous, 20 A peak; switching type |
| Mass | Not given. **Weigh it** (sizing step 9a). |
| Highest PWM rate | Not given. Test on the bench before raising it above 50 Hz. |

Worked numbers: at full throttle the fan draws 110–119 A, which is 92–99% of
the 120 A continuous rating. The 140 A peak leaves 21–30 A above full-throttle
current for short surges.

## Wires

- **Throttle cable** (long, white/red/black): white is the throttle signal
  from the flight controller; red and black are the BEC output. Plugging it
  into a Pixhawk output puts the BEC voltage onto that board's servo rail.
- **Reverse-brake wire** (yellow): only used in the "reverse" brake mode.
  Leave it unplugged.
- **Programming cable** (short, white/red/black): for the optional LED program
  box.
- Battery leads and three motor leads.

## Throttle calibration

Before first use, the ESC learns the PWM range: power it with the throttle at
maximum, wait for the beeps, then move to minimum. With PX4 this means
sending the top and bottom PWM values from the flight controller. **The fan
is live during this:** restrain the vehicle and keep clear of the inlet. A
safer way is to do the calibration with the motor's three leads unplugged,
if the ESC accepts it (it beeps through the motor, so you may get no beeps;
check on the bench).

## Settings

Set with the LED program box or with throttle-stick beeps (see the manual).
The defaults are marked; the "for the lander" column is a starting point to
review in sizing step 8b, not a setting we have changed.

| Setting | Options | Default | For the lander |
|---|---|---|---|
| Brake type | off, normal, proportional, reverse | normal | **off**: braking the rotor makes a sharp yaw kick |
| Brake force | levels 1–7 | — | — |
| Low-voltage cutoff type | soft (drop to 50% in 3 s), hard (stop) | soft | review in 8b (see "Protections") |
| Cell count | auto, 3S, 4S, 5S, 6S, 8S | auto | **8S, set by hand** (see "Gotchas") |
| Cutoff voltage per cell | off, 2.8–3.8 V | 3.0 V | review in 8b |
| BEC voltage | 5.2, 6.0, 7.4 V | 5.2 V | choose with the servos (step 6) |
| Start-up mode | normal, soft, very soft | normal | soft or very soft: the manual advises it for large fans; it slows start-up only |
| Timing | 0–30° | 15° | leave at default |
| Motor direction | CW, CCW | CW | to match the fan |
| Freewheeling | on, off | on | on (the manual says it gives more linear throttle) |

## Protections

These change motor output on their own, so they matter for safety (rule 4).

| Protection | What triggers it | What the ESC does |
|---|---|---|
| Low voltage | Battery below the cutoff voltage | Soft: drops to 50% power over 3 s. Hard: stops the motor. |
| Over-temperature | ESC above 110 °C | Lowers output, down to 50% at most, and recovers as it cools. Will not start if it is above 70 °C at power-on. |
| Throttle signal lost | No signal for 0.25 s | Stops the motor; resumes when the signal returns. |
| Start-up failure | Motor speed not rising smoothly | Retries if throttle is below 15%; above 20% you must return throttle to zero first. |
| Overload | Load suddenly very high (e.g. fan jammed) | Stops the motor or restarts it. |
| Over-current | Current near a short circuit | Stops the motor. |

Worked numbers for the 50% power cut: thrust grows roughly as power^(2/3)
(momentum theory), so at half power thrust is about
0.5^(2/3) ≈ 0.63 of full: 0.63 × 56.4 N ≈ 35 N, against a lander weight of
about 21 N (2.14 kg estimate). Whether that is enough to land safely is
checked in sizing step 8b.

## Gotchas

- **PWM, not DShot.** No digital throttle and no RPM feedback. The repo's
  output plan assumed DShot (`docs/px4_notes.md`); this ESC works on any
  PWM output instead. Whether to keep it is an open question in `docs/plans/plan.md`.
- **Automatic cell count can be wrong.** In "auto" the ESC counts cells as
  pack voltage ÷ 3.7 V. A part-used 8S pack at 3.5 V per cell reads
  28.0 / 3.7 ≈ 7.6, so the count, and with it the low-voltage cutoff, can
  come out wrong. Set 8S by hand.
- **Signal loss stops the motor after 0.25 s.** That is the safe choice on
  the ground, but the lander falls if the flight controller's output stops
  in the air.
- **Only one supply on the servo rail.** The throttle cable's red wire carries
  the BEC output. If a separate BEC also feeds the servo rail, remove the red
  wire from one of them.
