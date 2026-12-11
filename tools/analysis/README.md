# tools/analysis

Engineering studies: scripts that take a vehicle's numbers, work through the
equations, and print a report. Each one helps answer a design question before
any parts are cut or flown.

## Studies

Each study has its own folder: the script, its method page, its tests, and
saved reports in `results/`.

| Study | Question | Method |
|---|---|---|
| [`controllability/`](controllability/) | Can the fan and vanes control every axis at hover, with margin, across throttle? | [`controllability.md`](controllability/controllability.md) |

Shared models: [`vane_model.py`](vane_model.py) (jet-vane force and the
effectiveness matrix). The EDF sizing study (`docs/plans/plan.md`, step 2) will also
reuse it.

## Rules for a study

- **Inputs come from a TOML file** under `vehicles/<name>/`, passed on the
  command line. The code holds no vehicle numbers (rule 5 in `CLAUDE.md`).
  Estimates are marked *estimate* in the file.
- **One pure function per equation**, so each one can be tested on its own.
- **Output is a Markdown report** on standard output.
- **One folder per study**, `tools/analysis/<study>/`, holding `<study>.py`,
  the method page, `tests/` and `results/`. Models that more than one study
  uses (such as `vane_model.py`) stay in `tools/analysis/`.
- **Tests live in the study's `tests/`** and use hand-worked, made-up numbers
  that also appear in the method page.
- **A method page** (`<study>.md`) defines every symbol and works through the
  numbers.
- **Saved reports** go in the study's `results/`, named
  `<vehicle>_<case>.md`, so later runs (for example with bench numbers) can
  be compared with earlier ones.

## Running

From the repo root:

    pip install -r tools/requirements.txt         # once
    python3 -m pytest tools/analysis              # all tests pass
    python3 tools/analysis/controllability/controllability.py vehicles/edf_lander/controllability.toml
