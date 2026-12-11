# Freewing 90 mm 12-blade EDF, 8S

An electric ducted fan (EDF): a 12-blade fan inside a 90 mm duct, spun by an
inrunner brushless motor (the spinning part, the rotor, is inside a fixed
outer can). It is sold as a power system for 90 mm jet models on 8S LiPo
batteries. The EDF lander uses one, pointing down.

Sources:

- Maker's spec list (via Porcupine RC):
  <https://www.porcupinerc.com/Freewing-90MM-12-BLADE-8S-POWER-SYSTEM-WITH-4075-KV1350-Inner-Runner-MOTOR-_p_3857.html>
- The maker's outline drawing of the 90 mm 8S fan unit (dimensions and
  mounting holes). It is the maker's copyright, so it is not in this repo:
  keep your own copy as `hardware/propulsion/Freewing_90mm8S_outline.jpg`,
  which git ignores.
- Matching ESC: [`freewing_120a_esc.md`](freewing_120a_esc.md)

The tables below are our own summary. Nothing here has been measured yet.

## Maker's specs

| Item | Value | SI |
|---|---|---|
| Part number (SKU) | E72215 | |
| Fan | 90 mm, 12 blades, metal housing | |
| Motor | 4075 inrunner, 1350 KV | |
| Mass | 552 g (fan + motor) | 0.552 kg |
| Battery | 8S LiPo, 29.6 V nominal | |
| Current at full throttle | 110–119 A | |
| Thrust at full throttle | 5600–5900 g | 54.9–57.9 N |
| ESC needed | at least 120 A, 8S | |

What the terms mean:

- **4075**: the motor's size code. In this naming scheme it is usually the
  motor's diameter and length in mm (about 40 mm × 75 mm); check by measuring.
- **KV**: the motor's speed per volt with no load, in rpm per volt.
- **8S**: eight LiPo cells in series. Nominal 3.7 V per cell gives 29.6 V;
  a full charge (4.2 V per cell) gives 33.6 V.
- **Thrust in grams**: the force that would hold up that many grams in
  Earth's gravity. Thrust in newtons T = (grams / 1000) × g, with
  g = 9.81 m/s².

## Geometry (from the outline drawing)

| Item | Value | Notes |
|---|---|---|
| Overall length | 127 mm | Inlet lip to the end of the tail cone |
| Duct body length | 67 mm | Inlet end of the body to the mounting tabs at its back edge |
| Tail section length | 47 mm | Stator vanes and tail cone behind the body |
| Inlet lip outside diameter | 102 mm | |
| Duct body outside diameter | 93 mm | The inside is about 90 mm (the fan size) |
| Mounting tabs | 2 tabs, 3 holes each | Hole rows 105 mm apart; tabs span 118 mm overall; outer holes in a tab 23 mm apart, tab 35 mm wide |
| Tail cone diameter | about 40 mm | **Estimate** read off the drawing's proportions; measure it |

There is no exhaust tube: the air leaves through a ring (annulus) between the
duct wall and the tail cone.

## Worked numbers

These follow from the specs above. They are inputs to the sizing study
(`docs/plans/plan.md`, "EDF lander").

**Electrical power at full throttle.** P = V × I, where V is battery voltage
and I is current. At 29.6 V and the middle current 115 A:
P = 29.6 × 115 ≈ 3400 W (range 3260–3520 W).

**No-load speed.** n = KV × V. At 29.6 V: n = 1350 × 29.6 ≈ 40,000 rpm. On a
full pack (33.6 V) it is about 45,400 rpm. Under load the fan spins slower.

**Exit area.** The exhaust leaves through the ring between the duct's inside
diameter D_o ≈ 0.090 m and the tail cone diameter D_i ≈ 0.040 m:

    A_e = π/4 × (D_o² − D_i²)
        = π/4 × (0.090² − 0.040²)
        = π/4 × (0.00810 − 0.00160)
        ≈ 5.1 × 10⁻³ m²

**Exhaust speed.** All the thrust comes from pushing air out of the exit, so
T = ρ · A_e · v_e², where ρ = 1.225 kg/m³ is the air density at sea level and
v_e is the exhaust speed. Rearranged: v_e = √(T / (ρ · A_e)). At full thrust,
T = 5.75 kg × 9.81 = 56.4 N:

    v_e = √(56.4 / (1.225 × 5.1 × 10⁻³)) ≈ 95 m/s

The jet vanes sit in this flow, so the vane force grows with the square of
this speed, which means it grows in step with thrust.

**Is the thrust figure believable?** The least power any ducted fan can use to
make thrust T is the ideal (momentum-theory) power
P_ideal = T^1.5 / √(4 · ρ · A_e). At full thrust:

    P_ideal = 56.4^1.5 / √(4 × 1.225 × 5.1 × 10⁻³)
            = 424 / 0.158
            ≈ 2680 W

Dividing by the electrical power gives the overall efficiency the maker's
numbers imply: 2680 / 3400 ≈ 0.79. Typical hobby EDFs manage roughly
0.6–0.7 (motor and ESC about 0.9, fan about 0.7), so **the rated thrust is
probably optimistic**, perhaps by 10–20%. Measure it on a thrust stand before
relying on it (sizing step 9c).

## Not yet measured

- Mass with our wiring and connectors.
- Tail cone diameter (sets A_e, and with it the exhaust speed and vane force).
- Thrust and current at each throttle step.
- Spool time: how long thrust takes to follow a throttle step.
- Yaw torque on the housing in steady running and during throttle steps.

## Gotchas

- **Yaw torque.** The fan's stator vanes straighten most of the swirl, but
  not all of it. When the rotor speeds up or slows down, the housing is pushed
  the other way. With one fan nothing cancels this; the jet vanes have to.
- **Current is close to the ESC's limit.** 110–119 A at full throttle against
  the ESC's 120 A continuous rating. Full throttle should be short.
- **Inlet hazard.** At full throttle the inlet pulls hard enough to suck in
  loose objects, fingers and wires. Keep everything clear of the inlet and
  restrain the vehicle for every powered test.
