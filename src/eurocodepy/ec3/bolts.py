# Copyright (c) 2026 Paulo Cachim
# SPDX-License-Identifier: MIT

"""Resistance of one bolt -- EN 1993-1-8, editions 2005 and 2024.

Plain functions, one per expression of the standard: no state and no layout of a
joint. Units: mm, mm², N/mm² (MPa); forces in kN. ``edition`` is ``"2005"``
(default) or ``"2024"``. The partial factors are arguments, with the
recommended values as defaults.

The clauses of the 2005 edition are Tables 3.3 to 3.6 and §3.8-3.9; of the 2024
edition, Tables 5.8, 5.9, 5.12, 5.13 and §5.10-5.11.
"""
from __future__ import annotations

import math

EDITIONS = ("2005", "2024")
GAMMA_M2 = 1.25
GAMMA_M3 = 1.25
GAMMA_M3_SER = 1.1

#: property class -> (f_yb, f_ub) in N/mm² (2005 Table 3.1, 2024 Table 5.1)
BOLT_CLASSES = {"4.6": (240, 400), "4.8": (320, 400), "5.6": (300, 500), "5.8": (400, 500),
                "6.8": (480, 600), "8.8": (640, 800), "10.9": (900, 1000)}

#: slip factor of the class of friction surfaces (2005 Table 3.7, 2024 Table 5.13,
#: where class C is 0.35 for galvanised and sweep-blasted surfaces and 0.30 for
#: wire-brushed or flame-cleaned ones)
SLIP_FACTORS = {"A": 0.5, "B": 0.4, "C": 0.3, "D": 0.2}

#: k_s (2005 Table 3.6, 2024 Table 5.12)
HOLE_FACTORS = {"normal": 1.0, "oversized": 0.85, "short_slot_perpendicular": 0.85,
                "long_slot_perpendicular": 0.7, "short_slot_parallel": 0.76,
                "long_slot_parallel": 0.63}


def _check(edition: str) -> None:
    if edition not in EDITIONS:
        msg = f"EN 1993-1-8 edition is one of {EDITIONS}, not {edition!r}"
        raise ValueError(msg)


def shear_resistance(f_ub: float, area: float, grade: str, threaded: bool = True,
                     gamma_m2: float = GAMMA_M2) -> float:
    """``F_v,Rd`` per shear plane (the same in both editions).

    ``area`` is the tensile stress area ``A_s`` when the plane passes through the
    thread (``threaded``), and the gross area ``A`` otherwise. ``grade`` gives
    ``α_v`` in the thread: 0.6 for 4.6, 5.6 and 8.8, else 0.5.
    """
    alpha_v = 0.6 if not threaded or grade in ("4.6", "5.6", "8.8") else 0.5
    return alpha_v * f_ub * area / gamma_m2 / 1e3


def bearing_resistance(d: float, t: float, d0: float, f_u: float, f_ub: float,
                       e1: float | None = None, p1: float | None = None,
                       e2: float | None = None, p2: float | None = None,
                       edition: str = "2005", steel_fy: float = 355.0,
                       gamma_m2: float = GAMMA_M2) -> float:
    """``F_b,Rd`` of one bolt on a plate of thickness ``t`` and strength ``f_u``.

    In the direction of the force: ``e1`` for an end bolt, ``p1`` for an inner
    one (give the one that applies; with both, the smaller ``α`` is taken).
    Across it, the 2005 edition also needs ``e2`` for an edge bolt and ``p2``
    where there are several lines; the 2024 edition does not use them.

    * 2005: ``k1·α_b·f_u·d·t/γ_M2``;
    * 2024: ``k_m·α_b·f_u·d·t/γ_M2``, ``k_m`` 0.9 for ``f_y ≥ 460``.
    """
    _check(edition)
    if e1 is None and p1 is None:
        msg = "give e1 (end bolt) or p1 (inner bolt)"
        raise ValueError(msg)
    if edition == "2024":
        terms = []
        if e1 is not None:
            terms.append(e1 / d0)
        if p1 is not None:
            terms.append(p1 / d0 - 0.5)
        alpha_b = min(*terms, 3.0 * f_ub / f_u, 3.0)
        k = 0.9 if steel_fy >= 460.0 else 1.0
    else:
        terms = []
        if e1 is not None:
            terms.append(e1 / (3.0 * d0))
        if p1 is not None:
            terms.append(p1 / (3.0 * d0) - 0.25)
        alpha_b = min(*terms, f_ub / f_u, 1.0)
        across = [2.5]
        if e2 is not None:
            across.append(2.8 * e2 / d0 - 1.7)
        if p2 is not None:
            across.append(1.4 * p2 / d0 - 1.7)
        k = min(across)
    return max(k * alpha_b, 0.0) * f_u * d * t / gamma_m2 / 1e3


def single_lap_bearing_limit(d: float, t: float, f_u: float, gamma_m2: float = GAMMA_M2) -> float:
    """Greatest bearing resistance in a single lap joint with one row of bolts:
    ``1.5·f_u·d·t/γ_M2`` (2005 Eq. 3.2, 2024 Eq. 5.7)."""
    return 1.5 * f_u * d * t / gamma_m2 / 1e3


def tension_resistance(f_ub: float, a_s: float, countersunk: bool = False,
                       gamma_m2: float = GAMMA_M2) -> float:
    """``F_t,Rd = k2·f_ub·A_s/γ_M2``, ``k2`` 0.9, or 0.63 countersunk."""
    return (0.63 if countersunk else 0.9) * f_ub * a_s / gamma_m2 / 1e3


def punching_resistance(d_m: float, t_p: float, f_u: float, gamma_m2: float = GAMMA_M2,
                        countersunk_d0: float | None = None) -> float:
    """``B_p,Rd = 0.6·π·d_m·t_p·f_u/γ_M2``. For a countersunk bolt (2024 only)
    give ``countersunk_d0``: ``0.3·π·(d0 + t_p)·t_p·f_u/γ_M2``."""
    if countersunk_d0 is not None:
        return 0.3 * math.pi * (countersunk_d0 + t_p) * t_p * f_u / gamma_m2 / 1e3
    return 0.6 * math.pi * d_m * t_p * f_u / gamma_m2 / 1e3


def shear_tension_utilisation(f_v_ed: float, f_v_rd: float, f_t_ed: float, f_t_rd: float) -> float:
    """``F_v,Ed/F_v,Rd + F_t,Ed/(1.4·F_t,Rd)``, and not less than
    ``F_t,Ed/F_t,Rd`` (2005 Table 3.4, 2024 Table 5.9)."""
    return max(f_v_ed / f_v_rd + f_t_ed / (1.4 * f_t_rd), f_t_ed / f_t_rd)


def preload_force(f_ub: float, a_s: float) -> float:
    """``F_p,C = 0.7·f_ub·A_s`` (2005 Eq. 3.7, 2024 Eq. 5.15)."""
    return 0.7 * f_ub * a_s / 1e3


def slip_resistance(f_p_c: float, mu: float, n: int = 1, holes: str = "normal",
                    f_t_ed: float = 0.0, serviceability: bool = False,
                    gamma_m3: float | None = None) -> float:
    """``F_s,Rd = k_s·n·μ·(F_p,C − 0.8·F_t,Ed)/γ_M3`` of one preloaded bolt with
    ``n`` friction surfaces (2005 §3.9, 2024 Eqs. 5.14 and 5.16)."""
    if holes not in HOLE_FACTORS:
        msg = f"holes is one of {list(HOLE_FACTORS)}, not {holes!r}"
        raise ValueError(msg)
    gamma = gamma_m3 or (GAMMA_M3_SER if serviceability else GAMMA_M3)
    return HOLE_FACTORS[holes] * n * mu * max(f_p_c - 0.8 * f_t_ed, 0.0) / gamma


def long_joint_factor(l_j: float, d: float) -> float:
    """``β_Lf = 1 − (L_j − 15d)/(200d)``, between 0.75 and 1 (2005 §3.8,
    2024 Eq. 5.18)."""
    return min(max(1.0 - (l_j - 15.0 * d) / (200.0 * d), 0.75), 1.0)


def packing_factor(d: float, t_pp: float) -> float:
    """``β_p = 9d/(8d + 3t_pp) ≤ 1`` for a packing thicker than ``d/3``."""
    if t_pp <= d / 3.0:
        return 1.0
    return min(9.0 * d / (8.0 * d + 3.0 * t_pp), 1.0)


def spacing_limits(d0: float, t: float, exposed: bool = True) -> dict:
    """``{distance: (minimum, maximum or None)}`` in mm for steel to EN 10025
    (2005 Table 3.3, 2024 Table 5.8). ``t`` is the thinner outer part; with
    ``exposed`` False the end and edge distances have no maximum."""
    end = 4.0 * t + 40.0 if exposed else None
    return {"e1": (1.2 * d0, end), "e2": (1.2 * d0, end),
            "p1": (2.2 * d0, min(14.0 * t, 200.0)), "p2": (2.4 * d0, min(14.0 * t, 200.0))}
