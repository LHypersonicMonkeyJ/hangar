"""Tests for tools/analysis/vane_model.py and controllability/controllability.py.

Hand-worked cases with made-up round numbers (not the lander's), so each
expected value can be checked on paper. Worked in
tools/analysis/controllability/controllability.md.
"""

import math
import sys
from pathlib import Path

import numpy as np
import pytest

STUDY = Path(__file__).resolve().parents[1]  # tools/analysis/controllability
ANALYSIS = STUDY.parent  # tools/analysis, for vane_model
REPO = ANALYSIS.parents[1]
# STUDY goes first: with ANALYSIS first, `import controllability` would load
# the controllability/ folder instead of the script.
sys.path.insert(0, str(ANALYSIS))
sys.path.insert(0, str(STUDY))

import controllability as c  # noqa: E402
from vane_model import (  # noqa: E402
    Fan,
    Vane,
    effectiveness_matrix,
    jet_dynamic_pressure,
    vane_force_direction,
    vane_force_per_rad,
)

# Made-up round numbers used throughout.
T = 40.0  # N
A_E = 5e-3  # m²
S = 2e-3  # m²
LIFT = 3.0  # 1/rad
H = 0.15  # m, vanes below the CG
R0 = 0.03  # m, vanes from the fan axis
DMAX = math.radians(15.0)
MASS = 2.14  # kg
G = 9.81


def make_fan():
    return Fan(
        name="fan",
        position=np.zeros(3),
        thrust_axis=np.array([0.0, 0.0, -1.0]),
        max_thrust=60.0,
        exit_area=A_E,
        rotor_inertia=1e-4,
        rotor_speed_max=3000.0,
        spin_axis=np.array([0.0, 0.0, 1.0]),
    )


def vane(name, pos, hinge):
    return Vane(name, np.array(pos, float), np.array(hinge, float), S, LIFT, DMAX)


def cross_vanes():
    return (
        vane("px", [R0, 0, H], [1, 0, 0]),
        vane("nx", [-R0, 0, H], [1, 0, 0]),
        vane("py", [0, R0, H], [0, 1, 0]),
        vane("ny", [0, -R0, H], [0, 1, 0]),
    )


def on_axis_vanes():
    """Vanes on the fan axis: roll and pitch, but no lever arm for yaw."""
    return (
        vane("a", [0, 0, H], [1, 0, 0]),
        vane("b", [0, 0, H], [0, 1, 0]),
    )


def make_inputs(vanes):
    return c.Inputs(
        name="test",
        mass=MASS,
        cg=np.zeros(3),
        inertia=np.diag([0.02, 0.02, 0.01]),
        g=G,
        fan=make_fan(),
        vanes=vanes,
        req=c.Requirements(
            cg_offset=0.01,
            torque_margin=1.5,
            spool_time=0.2,
            swirl_torque_full=0.0,
            thrust_fractions=(0.5, 1.0),
        ),
    )


# ------------------------------------------------------------ vane model


def test_dynamic_pressure():
    # q = 40 / (2 × 0.005) = 4000 Pa
    assert jet_dynamic_pressure(T, A_E) == pytest.approx(4000.0)


def test_force_direction_positive_deflection():
    # Jet down (+z), hinge forward (+x): force to the right (+y).
    np.testing.assert_allclose(vane_force_direction([0, 0, 1], [1, 0, 0]), [0, 1, 0])


def test_single_vane_force_and_torque():
    # F = q·S·a·δ = 4000 × 0.002 × 3 × 0.1 = 2.4 N, torque at 0.15 m = 0.36 N·m
    assert vane_force_per_rad(4000.0, S, LIFT) * 0.1 == pytest.approx(2.4)
    B = effectiveness_matrix(T, make_fan(), (vane("v", [0, 0, H], [1, 0, 0]),), np.zeros(3))
    np.testing.assert_allclose(B[:, 1] * 0.1, [0, 2.4, 0, -0.36, 0, 0], atol=1e-12)


def test_thrust_column():
    B = effectiveness_matrix(T, make_fan(), cross_vanes(), np.zeros(3))
    np.testing.assert_allclose(B[:, 0], [0, 0, -1, 0, 0, 0], atol=1e-12)


# ------------------------------------------------------------ check 1


def test_cross_reaches_all_four_axes():
    B = effectiveness_matrix(T, make_fan(), cross_vanes(), np.zeros(3))
    assert c.axis_rank(B) == 4


def test_on_axis_vanes_have_no_yaw():
    B = effectiveness_matrix(T, make_fan(), on_axis_vanes(), np.zeros(3))
    assert c.axis_rank(B) == 3
    assert c.side_force_per_torque(B)["yaw"] is None


def test_side_force_per_roll_torque():
    # A pair at arm h makes F_y = -M_x / h: 1 / 0.15 = 6.67 N per N·m.
    B = effectiveness_matrix(T, make_fan(), cross_vanes(), np.zeros(3))
    fx, fy = c.side_force_per_torque(B)["roll"]
    assert fx == pytest.approx(0.0, abs=1e-9)
    assert fy == pytest.approx(-1.0 / H)


# ------------------------------------------------------------ check 2


def test_kalman_double_integrator():
    A = np.array([[0.0, 1.0], [0.0, 0.0]])
    assert c.kalman_test(A, np.array([[0.0], [1.0]]), names=("x", "v")) == (2, [])
    rank, stuck = c.kalman_test(A, np.array([[1.0], [0.0]]), names=("x", "v"))
    assert rank == 1
    assert stuck == ["v"]


def test_hover_tilt_terms():
    # Roll right accelerates right (+g), pitch up accelerates back (−g).
    A, _ = c.hover_model(make_inputs(cross_vanes()))
    assert A[4, 6] == pytest.approx(G)
    assert A[3, 7] == pytest.approx(-G)


def test_cross_is_controllable():
    A, B = c.hover_model(make_inputs(cross_vanes()))
    assert c.kalman_test(A, B) == (12, [])


def test_no_yaw_leaves_heading_uncontrollable():
    A, B = c.hover_model(make_inputs(on_axis_vanes()))
    rank, stuck = c.kalman_test(A, B)
    assert rank == 10
    assert set(stuck) == {"yaw", "r (yaw rate)"}


# ------------------------------------------------------------ check 3


def test_max_torque_cross():
    # dF/dδ = 4000 × 0.002 × 3 = 24 N/rad, δ_max = 0.2618 rad.
    # Roll: two vanes at 0.15 m → 2 × 24 × 0.15 × 0.2618 = 1.885 N·m.
    # Yaw: four vanes at 0.03 m → 4 × 24 × 0.03 × 0.2618 = 0.754 N·m.
    B = effectiveness_matrix(T, make_fan(), cross_vanes(), np.zeros(3))
    v = cross_vanes()
    assert c.max_torque(B, v, 0) == pytest.approx(2 * 24 * H * DMAX)
    assert c.max_torque(B, v, 1) == pytest.approx(2 * 24 * H * DMAX)
    assert c.max_torque(B, v, 2) == pytest.approx(4 * 24 * R0 * DMAX)


def test_max_torque_without_authority_is_zero():
    B = effectiveness_matrix(T, make_fan(), on_axis_vanes(), np.zeros(3))
    assert c.max_torque(B, on_axis_vanes(), 2) == 0.0


def test_cg_offset_need_at_hover():
    # T_h·d = 2.14 × 9.81 × 0.01 = 0.210 N·m
    inp = make_inputs(cross_vanes())
    roll, pitch, _ = c.required_torques(inp, c.hover_thrust(inp))
    assert roll == pytest.approx(0.2099, abs=1e-4)
    assert pitch == roll


def test_roll_margin_same_at_every_thrust():
    # Vane force and thrust-offset torque both grow with T, so the ratio holds.
    rows = c.authority_sweep(make_inputs(cross_vanes()))
    margins = [r["margin"][0] for r in rows]
    assert margins == pytest.approx([margins[0]] * len(margins))


def test_spinup_need():
    # Ω_h = 3000·√(20.99/60) = 1774 rad/s; dΩ/dt = (3000 − 1774)/0.2 = 6128 rad/s²;
    # yaw need = 1e-4 × 6128 = 0.613 N·m (no swirl here).
    inp = make_inputs(cross_vanes())
    omega_h = 3000.0 * math.sqrt(MASS * G / 60.0)
    assert c.spinup_rate(inp) == pytest.approx((3000.0 - omega_h) / 0.2)
    assert c.required_torques(inp, 30.0)[2] == pytest.approx(1e-4 * (3000.0 - omega_h) / 0.2)


def test_lowest_passing_fraction():
    rows = [
        {"fraction": 0.3, "margin": [2.0, 2.0, 1.0]},
        {"fraction": 0.6, "margin": [2.0, 2.0, 1.6]},
        {"fraction": 1.0, "margin": [2.0, 2.0, 2.0]},
    ]
    assert c.lowest_passing_fraction(rows, 1.5) == 0.6
    assert c.lowest_passing_fraction(rows[:1], 1.5) is None


# ------------------------------------------------------------ file and report


def test_load_candidate_file():
    inp = c.load_inputs(REPO / "vehicles/edf_lander/controllability.toml")
    assert len(inp.vanes) == 4
    assert inp.vanes[0].max_deflection == pytest.approx(math.radians(15.0))
    assert inp.fan.rotor_speed_max == pytest.approx(35000 * 2 * math.pi / 60)


def test_report_runs():
    text = c.report(make_inputs(cross_vanes()))
    assert "**4 of 4**" in text
    assert "**12 of 12**" in text
