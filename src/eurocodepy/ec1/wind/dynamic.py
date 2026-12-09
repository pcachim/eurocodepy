# Copyright (c) 2026 Paulo Cachim
# SPDX-License-Identifier: MIT

"""Eurocode 1 - the structural factor ``cs cd`` of the wind (EN 1991-1-4 §6 and Annexes B and F).

``cscd_is_one`` applies the criteria of §6.2(1) (note 1) under which the factor may be taken as 1; ``cscd_annex_b`` is the detailed procedure of Annex B for a
building or a structure of that kind vibrating in its fundamental mode along the wind; ``fundamental_frequency`` and ``STRUCTURAL_DAMPING`` are those of Annex F.
Lengths in m, frequencies in Hz, velocities in m/s. Not done: the aerodynamic damping ``delta_a`` (F.5), which is left out, on the safe side (less damping, more
resonance), the structures of Annex C, and the vortex shedding and the other aeroelastic effects of Annex E.
"""
from __future__ import annotations

import math

#: Annex F, table F.2: the logarithmic decrement of structural damping ``delta_s`` of buildings
STRUCTURAL_DAMPING = {"reinforced concrete": 0.10, "steel": 0.05, "composite": 0.08}

#: §6.2(1), note 1: below this height a building needs no dynamic response factor; a framed building with structural walls below 100 m and 4 times its depth
HEIGHT_LIMIT = 15.0
WALLS_HEIGHT_LIMIT = 100.0
WALLS_DEPTH_RATIO = 4.0
AVERAGING_TIME = 600.0                                   # s (B.4)
MINIMUM_UPCROSSING = 0.08                                # Hz (B.5)


def cscd_is_one(h: float, depth: float, framed_with_walls: bool = False) -> tuple[bool, str]:
    """Whether ``cs cd`` may be taken as 1 (§6.2(1), note 1: a building under 15 m; a framed building with structural walls under 100 m and under 4 times its depth
    in the wind direction), and why, or what is missing."""
    if h < HEIGHT_LIMIT:
        return True, f"a building under {HEIGHT_LIMIT:g} m high (§6.2(1), note 1)"
    if framed_with_walls and h < WALLS_HEIGHT_LIMIT and h < WALLS_DEPTH_RATIO * depth:
        return True, f"a framed building with structural walls under {WALLS_HEIGHT_LIMIT:g} m and under {WALLS_DEPTH_RATIO:g} times its depth (§6.2(1), note 1)"
    return False, "the criteria of §6.2(1), note 1 are not met: the detailed procedure of Annex B is needed"


def fundamental_frequency(h: float) -> float:
    """``n1`` of a multi-storey building taller than 50 m, from its height (F.2: 46 / h)."""
    if h <= 0:
        msg = "the height must be positive"
        raise ValueError(msg)
    return 46.0 / h


def turbulence_length(z: float, z0: float, z_min: float) -> float:
    """The turbulent length scale ``L(z)`` (B.1): ``300 (z / 200)^alpha`` with ``alpha = 0.67 + 0.05 ln z0``; that at ``z_min`` below it."""
    alpha = 0.67 + 0.05 * math.log(z0)
    return 300.0 * (max(z, z_min) / 200.0) ** alpha


def _reduction(eta: float) -> float:
    """``Rh`` and ``Rb`` (B.7 and B.8): ``1 / eta - (1 - exp(-2 eta)) / (2 eta^2)``; 1 for ``eta`` = 0."""
    if eta <= 1e-12:
        return 1.0
    return 1.0 / eta - (1.0 - math.exp(-2.0 * eta)) / (2.0 * eta * eta)


def cscd_annex_b(h: float, b: float, n1: float, delta: float, z0: float, z_min: float, vm: float, iv: float) -> dict:
    """The structural factor by the procedure of Annex B, for a structure of height ``h`` and width ``b`` (across the wind) with a fundamental frequency ``n1``
    and a logarithmic decrement ``delta`` (the sum of structural, aerodynamic and of devices). ``z0`` and ``z_min`` are those of the terrain category, and ``vm`` and
    ``iv`` the mean velocity and the turbulence intensity at the reference height ``zs = 0.6 h`` (``zs`` not under ``z_min``).

    Returns ``{"zs", "L", "B2", "R2", "nu", "kp", "cscd"}``: the height, the length scale, the background and resonant parts (B.3, B.6), the up-crossing frequency (B.5),
    the peak factor (B.4) and ``cs cd`` (6.1).
    """
    if min(h, b, n1, delta, vm, iv) <= 0:
        msg = "h, b, n1, delta, vm and iv must be positive"
        raise ValueError(msg)
    zs = max(0.6 * h, z_min)
    length = turbulence_length(zs, z0, z_min)
    b2 = 1.0 / (1.0 + 0.9 * ((b + h) / length) ** 0.63)
    f_l = n1 * length / vm
    s_l = 6.8 * f_l / (1.0 + 10.2 * f_l) ** (5.0 / 3.0)
    r2 = math.pi ** 2 / (2.0 * delta) * s_l * _reduction(4.6 * h / length * f_l) * _reduction(4.6 * b / length * f_l)
    nu = max(n1 * math.sqrt(r2 / (b2 + r2)), MINIMUM_UPCROSSING)
    root = math.sqrt(2.0 * math.log(nu * AVERAGING_TIME))
    kp = max(root + 0.6 / root, 3.0)
    cscd = (1.0 + 2.0 * kp * iv * math.sqrt(b2 + r2)) / (1.0 + 7.0 * iv)
    return {"zs": zs, "L": length, "B2": b2, "R2": r2, "nu": nu, "kp": kp, "cscd": cscd}
