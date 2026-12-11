"""Jet-vane force model and the effectiveness matrix of a fan-and-vanes vehicle.

All inputs and outputs are SI and in the body FRD frame (docs/conventions.md).
Every function is pure: same inputs, same outputs, no file or global state.

Method and worked numbers: tools/analysis/controllability/controllability.md.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

# Rows of the effectiveness matrix: force then torque, body FRD.
WRENCH_ROWS = ("F_x", "F_y", "F_z", "M_x", "M_y", "M_z")


@dataclass(frozen=True)
class Fan:
    """One EDF. Positions are body FRD, metres."""

    name: str
    position: np.ndarray  # m, fan centre
    thrust_axis: np.ndarray  # unit vector the thrust pushes the vehicle along
    max_thrust: float  # N, at full throttle
    exit_area: float  # m², jet area at the duct exit (A_e)
    rotor_inertia: float  # kg·m², fan rotor plus motor rotor, about the spin axis
    rotor_speed_max: float  # rad/s, at full throttle under load
    spin_axis: np.ndarray  # unit vector of the rotor's angular velocity


@dataclass(frozen=True)
class Vane:
    """One jet vane. Positive deflection is a right-hand turn about hinge_axis."""

    name: str
    position: np.ndarray  # m, centre of pressure
    hinge_axis: np.ndarray  # unit vector
    area: float  # m², planform area S
    lift_slope: float  # 1/rad, a
    max_deflection: float  # rad, either side of centre


def unit(v) -> np.ndarray:
    """v scaled to length 1. Raises on a zero vector."""
    v = np.asarray(v, dtype=float)
    n = np.linalg.norm(v)
    if n == 0.0:
        raise ValueError("zero-length vector")
    return v / n


def jet_dynamic_pressure(thrust: float, exit_area: float) -> float:
    """q = T / (2·A_e), in Pa.

    Momentum: T = ρ·A_e·V², so q = ½·ρ·V² = T / (2·A_e).
    """
    return thrust / (2.0 * exit_area)


def vane_force_per_rad(q: float, area: float, lift_slope: float) -> float:
    """dF/dδ = q·S·a, in N/rad (small deflection, below stall)."""
    return q * area * lift_slope


def vane_force_direction(jet_dir, hinge_axis) -> np.ndarray:
    """Direction of the side force on a vane for positive deflection.

    A positive (right-hand) turn about the hinge tilts the vane's chord
    towards hinge × jet, so the air leaves along that way and pushes the
    vane the opposite way: along jet × hinge.
    """
    return unit(np.cross(unit(jet_dir), unit(hinge_axis)))


def effectiveness_matrix(thrust: float, fan: Fan, vanes, cg) -> np.ndarray:
    """B: 6 × (1 + n) matrix from inputs [T, δ_1 … δ_n] to [F; M] about the CG.

    Linearised at the given thrust with every vane at zero deflection.
    Column 0 is per newton of thrust, the others per radian of deflection.
    """
    cg = np.asarray(cg, dtype=float)
    axis = unit(fan.thrust_axis)
    jet_dir = -axis  # the exhaust leaves opposite to the thrust
    q = jet_dynamic_pressure(thrust, fan.exit_area)

    cols = []
    f = axis
    cols.append(np.concatenate([f, np.cross(np.asarray(fan.position) - cg, f)]))
    for v in vanes:
        f = vane_force_per_rad(q, v.area, v.lift_slope) * vane_force_direction(jet_dir, v.hinge_axis)
        cols.append(np.concatenate([f, np.cross(np.asarray(v.position) - cg, f)]))
    return np.column_stack(cols)
