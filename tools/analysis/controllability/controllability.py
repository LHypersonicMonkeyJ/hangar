"""Controllability of a fan-and-jet-vane vehicle around hover.

Three checks, each a set of pure functions, then a Markdown report:

1. Effectiveness: which force and torque axes the inputs reach, and how much
   side force comes with each torque.
2. Kalman rank test on the linearised 12-state hover model.
3. Authority: the largest torque per axis within the vane limits, against
   the torque needed, across throttle.

Usage:
    python3 tools/analysis/controllability/controllability.py vehicles/edf_lander/controllability.toml

Method, symbols and worked numbers: tools/analysis/controllability/controllability.md.
"""

from __future__ import annotations

import math
import sys
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from scipy.optimize import linprog

try:
    import tomllib  # Python 3.11+
except ModuleNotFoundError:  # Python 3.10
    import tomli as tomllib

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # tools/analysis, for vane_model
from vane_model import WRENCH_ROWS, Fan, Vane, effectiveness_matrix, unit  # noqa: E402

STATE_NAMES = (
    "x_ned", "y_ned", "z_ned",
    "vx_ned", "vy_ned", "vz_ned",
    "roll", "pitch", "yaw",
    "p (roll rate)", "q (pitch rate)", "r (yaw rate)",
)
TORQUE_AXES = ("roll", "pitch", "yaw")
RANK_RTOL = 1e-9  # singular values below this × the largest count as zero


# ---------------------------------------------------------------- inputs


@dataclass(frozen=True)
class Requirements:
    cg_offset: float  # m, CG distance from the thrust line to tolerate
    torque_margin: float  # authority must be this many times the need
    spool_time: float  # s, hover to full throttle
    swirl_torque_full: float  # N·m, leftover swirl torque at full thrust
    thrust_fractions: tuple  # thrust / max thrust values for the sweep


@dataclass(frozen=True)
class Inputs:
    name: str
    mass: float  # kg
    cg: np.ndarray  # m, body FRD
    inertia: np.ndarray  # kg·m², 3 × 3 about the CG
    g: float  # m/s²
    fan: Fan
    vanes: tuple
    req: Requirements


def load_inputs(path) -> Inputs:
    """Read a vehicle-style TOML file (see vehicles/edf_lander/controllability.toml)."""
    with open(path, "rb") as fh:
        d = tomllib.load(fh)

    fans = [a for a in d["actuator"] if a["kind"] == "edf"]
    if len(fans) != 1:
        raise ValueError(f"expected exactly one fan, found {len(fans)}")
    a = fans[0]
    fan = Fan(
        name=a["name"],
        position=np.array(a["position_frd"], dtype=float),
        thrust_axis=unit(a["thrust_axis_frd"]),
        max_thrust=float(a["max_thrust"]),
        exit_area=float(a["exit_area"]),
        rotor_inertia=float(a["rotor_inertia"]),
        rotor_speed_max=float(a["rotor_speed_max_rpm"]) * 2.0 * math.pi / 60.0,
        spin_axis=unit(a["spin_axis_frd"]),
    )
    vanes = tuple(
        Vane(
            name=v["name"],
            position=np.array(v["position_frd"], dtype=float),
            hinge_axis=unit(v["hinge_axis_frd"]),
            area=float(v["area"]),
            lift_slope=float(v["lift_slope"]),
            max_deflection=math.radians(float(v["max_deflection_deg"])),
        )
        for v in d["actuator"]
        if v["kind"] == "vane"
    )
    r = d["requirements"]
    req = Requirements(
        cg_offset=float(r["cg_offset"]),
        torque_margin=float(r["torque_margin"]),
        spool_time=float(r["spool_time"]),
        swirl_torque_full=float(r["swirl_torque_full"]),
        thrust_fractions=tuple(float(f) for f in r["thrust_fractions"]),
    )
    return Inputs(
        name=d["vehicle"]["name"],
        mass=float(d["mass"]["mass"]),
        cg=np.array(d["mass"]["cg_frd"], dtype=float),
        inertia=np.array(d["mass"]["inertia_frd"], dtype=float),
        g=float(d["environment"]["g"]),
        fan=fan,
        vanes=vanes,
        req=req,
    )


def hover_thrust(inp: Inputs) -> float:
    """T_h = m·g, in N."""
    return inp.mass * inp.g


def rotor_speed(fan: Fan, thrust: float) -> float:
    """Ω = Ω_max·√(T / T_max), in rad/s (thrust grows with speed squared)."""
    return fan.rotor_speed_max * math.sqrt(thrust / fan.max_thrust)


# ---------------------------------------------------------------- check 1


def axis_rank(B: np.ndarray) -> int:
    """Rank of the rows [F_z, M_x, M_y, M_z]: 4 means altitude and all three
    attitude axes each have their own authority."""
    return _rank(B[2:6, :])


def side_force_per_torque(B: np.ndarray) -> dict:
    """For a pure torque on each axis (smallest-input allocation), the side
    force that comes with it, in N per N·m. Returns {axis: (F_x, F_y)}."""
    B4 = B[2:6, :]
    P = np.linalg.pinv(B4)
    out = {}
    for k, axis in enumerate(TORQUE_AXES):
        want = np.zeros(4)
        want[1 + k] = 1.0
        u = P @ want
        if not np.allclose(B4 @ u, want, atol=1e-9):
            out[axis] = None  # this torque cannot be made on its own
        else:
            out[axis] = tuple(B[0:2, :] @ u)
    return out


# ---------------------------------------------------------------- check 2


def skew(v) -> np.ndarray:
    """Matrix S with S @ w = v × w."""
    x, y, z = v
    return np.array([[0.0, -z, y], [z, 0.0, -x], [-y, x, 0.0]])


def hover_model(inp: Inputs):
    """Linearised hover model ẋ = A·x + B·u.

    State x (12): position NED, velocity NED, small attitude angles
    (roll, pitch, yaw), body rates. Input u: [T, δ_1 … δ_n].
    Linearised level, yaw 0 (body axes = NED axes), every vane centred.
    """
    m = inp.mass
    T_h = hover_thrust(inp)
    Bw = effectiveness_matrix(T_h, inp.fan, inp.vanes, inp.cg)
    I_inv = np.linalg.inv(inp.inertia)
    F0 = T_h * unit(inp.fan.thrust_axis)  # trim force, body = NED
    H = inp.fan.rotor_inertia * rotor_speed(inp.fan, T_h) * unit(inp.fan.spin_axis)

    A = np.zeros((12, 12))
    A[0:3, 3:6] = np.eye(3)  # ṗ = v
    A[3:6, 6:9] = -skew(F0) / m  # tilting the thrust: v̇ = (att × F0)/m; trim thrust cancels gravity
    A[6:9, 9:12] = np.eye(3)  # small angles: d(att)/dt = ω
    A[9:12, 9:12] = I_inv @ skew(H)  # rotor gyroscopic torque H × ω

    B = np.zeros((12, Bw.shape[1]))
    B[3:6, :] = Bw[0:3, :] / m
    B[9:12, :] = I_inv @ Bw[3:6, :]
    return A, B


def controllability_matrix(A: np.ndarray, B: np.ndarray) -> np.ndarray:
    """[B, AB, A²B, …, Aⁿ⁻¹B], each block scaled to unit norm.

    Scaling a column does not change the rank, and it keeps the high powers
    of A from swamping the SVD.
    """
    n = A.shape[0]
    blocks, AkB = [], B.copy()
    for _ in range(n):
        s = np.linalg.norm(AkB)
        blocks.append(AkB / s if s > 0 else AkB)
        AkB = A @ AkB
    return np.hstack(blocks)


def kalman_test(A: np.ndarray, B: np.ndarray, names=STATE_NAMES):
    """Return (rank, uncontrollable state names).

    Controllable when the rank equals the number of states. The names list
    the states that make up each direction the inputs cannot reach.
    """
    C = controllability_matrix(A, B)
    U, s, _ = np.linalg.svd(C)
    tol = RANK_RTOL * s[0] if s.size and s[0] > 0 else RANK_RTOL
    rank = int(np.sum(s > tol))
    stuck = []
    for i in range(rank, A.shape[0]):
        for j in np.flatnonzero(np.abs(U[:, i]) > 0.1):
            if names[j] not in stuck:
                stuck.append(names[j])
    return rank, stuck


# ---------------------------------------------------------------- check 3


def max_torque(B: np.ndarray, vanes, axis: int) -> float:
    """Largest torque on one axis (0 roll, 1 pitch, 2 yaw) the vanes can make
    with the other two torques held at zero, in N·m. Taken as the smaller of
    the positive and negative directions. Thrust is held for altitude, so it
    is not used here."""
    Bm = B[3:6, 1:]
    others = [k for k in range(3) if k != axis]
    bounds = [(-v.max_deflection, v.max_deflection) for v in vanes]
    best = []
    for sign in (1.0, -1.0):
        res = linprog(
            c=-sign * Bm[axis],
            A_eq=Bm[others],
            b_eq=np.zeros(len(others)),
            bounds=bounds,
            method="highs",
        )
        best.append(max(0.0, -res.fun) if res.status == 0 else 0.0)
    return min(best)


def spinup_rate(inp: Inputs) -> float:
    """dΩ/dt = (Ω_max − Ω_h) / t_spool, in rad/s², for a hover-to-full step."""
    f = inp.fan
    return (f.rotor_speed_max - rotor_speed(f, hover_thrust(inp))) / inp.req.spool_time


def required_torques(inp: Inputs, thrust: float):
    """Torque each axis must cancel at this thrust, before the margin, N·m.

    Roll, pitch: thrust line offset from the CG, T·d.
    Yaw: rotor spin-up reaction I_r·dΩ/dt plus swirl, scaled with thrust.
    """
    tilt = thrust * inp.req.cg_offset
    yaw = (inp.fan.rotor_inertia * spinup_rate(inp)
           + inp.req.swirl_torque_full * thrust / inp.fan.max_thrust)
    return tilt, tilt, yaw


def authority_sweep(inp: Inputs):
    """One row per thrust fraction (hover included): thrust, authority and
    margin per axis. Margin = authority / need; it passes at ≥ torque_margin."""
    fracs = sorted(set(inp.req.thrust_fractions) | {hover_thrust(inp) / inp.fan.max_thrust})
    rows = []
    for f in fracs:
        T = f * inp.fan.max_thrust
        B = effectiveness_matrix(T, inp.fan, inp.vanes, inp.cg)
        auth = [max_torque(B, inp.vanes, k) for k in range(3)]
        need = required_torques(inp, T)
        margin = [a / n if n > 0 else math.inf for a, n in zip(auth, need)]
        rows.append({"fraction": f, "thrust": T, "authority": auth, "need": need, "margin": margin})
    return rows


def lowest_passing_fraction(rows, torque_margin: float):
    """Smallest thrust fraction from which every axis passes at every higher
    row, or None if the top row fails."""
    passing = None
    for row in reversed(rows):
        if all(mg >= torque_margin for mg in row["margin"]):
            passing = row["fraction"]
        else:
            break
    return passing


def max_spinup_rate_held(inp: Inputs) -> float:
    """Largest rotor acceleration the vanes can hold in yaw at hover thrust,
    with the margin, in rad/s²: (M_yaw / margin − swirl) / I_r."""
    T = hover_thrust(inp)
    B = effectiveness_matrix(T, inp.fan, inp.vanes, inp.cg)
    yaw = max_torque(B, inp.vanes, 2)
    swirl = inp.req.swirl_torque_full * T / inp.fan.max_thrust
    return max(0.0, (yaw / inp.req.torque_margin - swirl) / inp.fan.rotor_inertia)


# ---------------------------------------------------------------- report


def _rank(M: np.ndarray) -> int:
    s = np.linalg.svd(M, compute_uv=False)
    if s.size == 0 or s[0] == 0.0:
        return 0
    return int(np.sum(s > RANK_RTOL * s[0]))


def _fmt(x: float, nd: int = 3) -> str:
    """Three significant figures, no exponent for everyday sizes, no "-0"."""
    x = float(x) + 0.0
    if abs(x) < 1e-12:  # float noise such as 1e-17
        return "0"
    if 1e3 <= abs(x) < 1e7:
        return f"{x:,.0f}"
    return f"{x:.{nd}g}"


def report(inp: Inputs) -> str:
    T_h = hover_thrust(inp)
    f_h = T_h / inp.fan.max_thrust
    B = effectiveness_matrix(T_h, inp.fan, inp.vanes, inp.cg)
    L = []
    L.append(f"# Controllability: {inp.name}\n")
    L.append("Inputs are estimates unless the input file says otherwise. "
             "Method: `tools/analysis/controllability/controllability.md`.\n")
    L.append(f"- Mass {_fmt(inp.mass)} kg, hover thrust T_h = m·g = {_fmt(T_h)} N, "
             f"max thrust {_fmt(inp.fan.max_thrust)} N "
             f"(thrust-to-weight {_fmt(inp.fan.max_thrust / T_h)}, hover at "
             f"{_fmt(100 * f_h)} % of max thrust)")
    limits = sorted({_fmt(math.degrees(v.max_deflection)) for v in inp.vanes})
    L.append(f"- {len(inp.vanes)} vanes, deflection limit ±{' / '.join(limits)}°\n")

    # 1
    L.append("## 1. Effectiveness at hover\n")
    L.append("Force (N) and torque (N·m) per newton of thrust (T) or per radian "
             "of vane deflection, body FRD, about the CG.\n")
    names = ["T"] + [v.name for v in inp.vanes]
    L.append("| | " + " | ".join(names) + " |")
    L.append("|---" * (len(names) + 1) + "|")
    for i, row in enumerate(WRENCH_ROWS):
        L.append(f"| {row} | " + " | ".join(_fmt(x) for x in B[i]) + " |")
    r = axis_rank(B)
    L.append(f"\nRank of [F_z, M_x, M_y, M_z]: **{r} of 4**"
             + (" — altitude, roll, pitch and yaw each have authority.\n" if r == 4
                else " — at least one axis has no authority of its own.\n"))
    L.append("Side force that comes with a pure torque (smallest-deflection allocation):\n")
    L.append("| Torque axis | F_x per N·m | F_y per N·m |")
    L.append("|---|---|---|")
    for axis, fxy in side_force_per_torque(B).items():
        if fxy is None:
            L.append(f"| {axis} | cannot be made alone | |")
        else:
            L.append(f"| {axis} | {_fmt(fxy[0])} | {_fmt(fxy[1])} |")
    L.append("")

    # 2
    A, Bh = hover_model(inp)
    rank, stuck = kalman_test(A, Bh)
    H = inp.fan.rotor_inertia * rotor_speed(inp.fan, T_h)
    L.append("## 2. Kalman rank test, hover\n")
    L.append(f"Rank of [B, AB, …, A¹¹B]: **{rank} of 12** — "
             + ("**controllable**: the inputs can reach every state.\n" if rank == 12
                else f"**not controllable**. States the inputs cannot reach: {', '.join(stuck)}.\n"))
    w_gyro = H / min(inp.inertia[0, 0], inp.inertia[1, 1])
    L.append(f"Rotor angular momentum at hover H = I_r·Ω_h = {_fmt(H)} N·m·s. It couples "
             f"roll and pitch: H / I_xx ≈ {_fmt(w_gyro)} rad/s, so a roll rate makes a pitch "
             f"acceleration (and back). The attitude controller has to allow for it.\n")

    # 3
    rows = authority_sweep(inp)
    m = inp.req.torque_margin
    L.append("## 3. Torque authority across throttle\n")
    L.append(f"Authority = largest torque the vanes make on one axis with the other two at "
             f"zero. Need: roll/pitch T·d with d = {_fmt(100 * inp.req.cg_offset)} cm CG offset; "
             f"yaw I_r·dΩ/dt (hover to full in {_fmt(inp.req.spool_time)} s, "
             f"dΩ/dt = {_fmt(spinup_rate(inp))} rad/s²) plus swirl. "
             f"Pass when margin ≥ {_fmt(m)}.\n")
    L.append("| Thrust | T (N) | Roll auth / need (N·m) | margin | Pitch auth / need | margin "
             "| Yaw auth / need | margin |")
    L.append("|---|---|---|---|---|---|---|---|")
    for row in rows:
        cells = [f"{_fmt(100 * row['fraction'])} %" + (" (hover)" if abs(row["fraction"] - f_h) < 1e-12 else ""),
                 _fmt(row["thrust"])]
        for k in range(3):
            mg = row["margin"][k]
            cells.append(f"{_fmt(row['authority'][k])} / {_fmt(row['need'][k])}")
            cells.append(f"{_fmt(mg)} {'✓' if mg >= m else '✗'}")
        L.append("| " + " | ".join(cells) + " |")
    lo = lowest_passing_fraction(rows, m)
    L.append("")
    L.append("Every axis passes from "
             + (f"**{_fmt(100 * lo)} % of max thrust** upwards." if lo is not None
                else "**no thrust level** in the sweep.")
             )
    rate = max_spinup_rate_held(inp)
    span = inp.fan.rotor_speed_max - rotor_speed(inp.fan, T_h)
    L.append(f"At hover the vanes can hold a rotor acceleration of {_fmt(rate)} rad/s² in yaw "
             + (f"(hover to full in no less than {_fmt(span / rate)} s)." if rate > 0
                else "(none: swirl alone uses up the yaw authority)."))
    L.append("")
    return "\n".join(L)


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 1:
        print(__doc__.strip().split("\n\n")[2], file=sys.stderr)
        return 2
    print(report(load_inputs(argv[0])))
    return 0


if __name__ == "__main__":
    sys.exit(main())
