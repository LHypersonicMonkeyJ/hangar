# Sizing study, step 2b–2d: detailed plan

**Status: waiting for approval** (written 2026-12-10). Nothing in this plan
has been built yet. Once it is approved and lands, tick 2b–2d in
[`docs/plans/plan.md`](plan.md) and mark this page as done.

Step 2 builds the sizing tool and its inputs, and sizes nothing yet. The tool
only reproduces the Step 1 worked numbers for the fan (power, speed, exit
area, exhaust speed, efficiency). That gives later steps (mass, battery,
vanes, ...) tested functions and a report to build on.

Rule 4 (safety): this changes nothing about arming, failsafe, the kill switch
or motor output limits. It is calculation only.

## 2b. `vehicles/edf_lander/sizing.toml`: the inputs

Same style as `vehicle.toml`:
- SI units unless the key name says otherwise;
- every value has a comment giving its source, marked *estimate* where it is
  one.

| Section | What it holds |
|---|---|
| `[vehicle]` | `name = "edf_lander"` |
| `[environment]` | `g = 9.81` m/s², air density `rho = 1.225` kg/m³ (sea level) |
| `[fan]` | Part name; mass 0.552 kg; KV 1350; `full_current = [110, 119]` A; `full_thrust_grams = [5600, 5900]`; duct inside diameter 0.090 m; tail cone diameter 0.040 m (*estimate*, bench 9b) |
| `[esc]` | 120 A continuous, 140 A peak; BEC 8 A continuous, 20 A peak; mass not set (TBD, bench 9a) |
| `[battery]` | 8 cells; 3.7 V nominal and 4.2 V full per cell; usable fraction 0.8 |
| `[[part]]` | Masses known today, as in `properties.md`: Pixhawk 6C Mini 39.2 g, EDF 552 g. Step 3 adds the rest. |
| `[requirements]` | Thrust-to-weight ≥ 2.0; CG offset 0.01 m; torque margin 1.5; servo torque margin 3.0 |

**Maker's numbers stay as the maker gives them.**
- Thrust stays in grams, with a key ending in `_grams` so the unit is clear.
- Ranges stay as `[low, high]` pairs.
- The code does each conversion, and takes each midpoint, in one tested
  function, so every number can be traced back to its source.

**Overlap with `controllability.toml`** (full thrust, exit area) is left alone
for now. Step 8d already plans for both studies to read `vehicle.toml` once
it is filled in.

## 2c. `tools/analysis/edf_sizing/`: the tool

One folder per study, as in `tools/analysis/README.md`:

- `edf_sizing.py`: reads the TOML and prints a Markdown report.
- `edf_sizing.md`: the method page, which defines every symbol and works the
  numbers.
- `tests/`, and `results/` (left empty until step 8).

One pure function per equation:

| Function | Equation | Symbols |
|---|---|---|
| `grams_to_newtons(grams, g)` | T = grams / 1000 × g | T thrust (N), g gravity (m/s²) |
| `midpoint(pair)` | (low + high) / 2 | |
| `pack_voltage(cells, v_cell)` | V = cells × v_cell | V pack voltage (V), v_cell voltage per cell (V) |
| `electrical_power(V, I)` | P = V·I | P power (W), I current (A) |
| `no_load_speed_rpm(kv, V)` | n = KV·V | n speed (rpm), KV rpm per volt |
| `annulus_area(D_o, D_i)` | A_e = π/4·(D_o² − D_i²) | A_e exit area (m²), D_o duct inside diameter, D_i tail cone diameter (m) |
| `exhaust_speed(T, rho, A_e)` | v_e = √(T / (ρ·A_e)) | v_e exhaust speed (m/s), ρ air density (kg/m³) |
| `ideal_power(T, rho, A_e)` | P_ideal = T^1.5 / √(4·ρ·A_e) | least power any ducted fan needs for thrust T (W) |
| `implied_efficiency(P_ideal, P)` | η = P_ideal / P | η overall efficiency the maker's numbers imply |

The report has:
- an inputs table;
- a "Fan at full throttle" section, giving each number at the midpoint and
  at both ends of the range;
- a list of what later steps will add (mass in step 3, battery in step 4,
  and so on).

## 2d. `tools/analysis/edf_sizing/tests/test_edf_sizing.py`: the tests

There are two kinds, as in the controllability tests:

1. **Unit tests with round, made-up numbers,** one per function. The method
   page works the same numbers. Example: a ring with D_o = 0.1 m and
   D_i = 0 has A_e = π/4 × 0.01 = 7.854×10⁻³ m².
2. **Lander tests that load `sizing.toml`** and check the worked numbers in
   [`hardware/propulsion/freewing_90mm_8s.md`](../../hardware/propulsion/freewing_90mm_8s.md).
   If the TOML and the note ever disagree, these tests fail.

   | Number | Expected | How |
   |---|---|---|
   | Thrust at full, midpoint | 56.4 N (range 54.9–57.9 N) | 5.75 kg × 9.81 |
   | Electrical power at full | 3,404 W (range 3,256–3,522 W) | 29.6 V × 115 A |
   | No-load speed | 39,960 rpm at 29.6 V; 45,360 rpm at 33.6 V | 1350 × V |
   | Exit area A_e | 5.105×10⁻³ m² | π/4 × (0.090² − 0.040²) |
   | Exhaust speed v_e | 95.0 m/s | √(56.4 / (1.225 × 5.105×10⁻³)) |
   | Ideal power | 2,679 W | 56.4^1.5 / √(4 × 1.225 × 5.105×10⁻³) |
   | Implied efficiency | 0.787 | 2,679 / 3,404 |

## Other files touched

- **`tools/analysis/README.md`:** add the study to the table and add its
  run command.
- **`docs/plans/plan.md`:** tick 2a–2d when they land, and fix the wording
  of 2c and 2d to the folder layout.

## Decision to make before starting

**Where step 8c's write-up goes.** `docs/plans/plan.md` step 8c says to write
`vehicles/edf_lander/sizing.md`. The suggestion is to use the same pattern as
controllability instead:
- the method in `tools/analysis/edf_sizing/edf_sizing.md`;
- the lander's results in `tools/analysis/edf_sizing/results/edf_lander.md`.

If agreed, change 8c in `docs/plans/plan.md` when this lands.

## How it will be checked

Claude runs all of these in the session:
- `python3 -m pytest tools/analysis` from the repo root: the 19 existing
  tests plus the new ones all pass.
- `python3 tools/analysis/edf_sizing/edf_sizing.py vehicles/edf_lander/sizing.toml`
  prints the report.
- The report's numbers match the fan note.
- Every link in the new Markdown files resolves.

Nothing needs a hardware run.
