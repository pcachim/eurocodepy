# Copyright (c) 2026 Paulo Cachim
# SPDX-License-Identifier: MIT

"""Resistance of welds -- EN 1993-1-8, editions 2005 (§4) and 2024 (§6).

Plain functions on one section of a weld: no group of welds (see
:class:`eurocodepy.ec3.materials.WeldConnection` for its geometry). Units: mm and
N/mm² (MPa); forces per length in N/mm (= kN/m). ``edition`` is ``"2005"``
(default) or ``"2024"``.
"""
from __future__ import annotations

import math

EDITIONS = ("2005", "2024")
GAMMA_M2 = 1.25
MIN_THROAT = 3.0

#: β_w by steel grade: 2005 Table 4.1, 2024 Table 6.1 (EN 10025 steels)
BETA_W = {
    "2005": {"S235": 0.80, "S275": 0.85, "S355": 0.90, "S420": 1.00, "S450": 1.00, "S460": 1.00},
    "2024": {"S235": 0.80, "S275": 0.85, "S355": 0.90, "S420": 0.88, "S450": 1.05, "S460": 0.85,
             "S500": 0.90, "S550": 0.95, "S620": 1.05, "S690": 1.10},
}
#: filler metal of the 2024 edition (Table 6.2): class -> (f_u,FM, β_w,mod)
FILLER_METALS = {"42": (500.0, 0.89), "46": (530.0, 0.85), "69": (770.0, 1.09), "89": (940.0, 1.19)}


def correlation_factor(grade: str, edition: str = "2005") -> float:
    """``β_w`` of the steel ``grade`` ("S355", "S355N"...)."""
    if edition not in EDITIONS:
        msg = f"EN 1993-1-8 edition is one of {EDITIONS}, not {edition!r}"
        raise ValueError(msg)
    name = grade.upper()[:4]
    try:
        return BETA_W[edition][name]
    except KeyError:
        msg = f"no β_w for the steel {grade!r} in the {edition} edition"
        raise ValueError(msg) from None


def directional_stresses(sigma_perp: float, tau_perp: float, tau_par: float, f_u: float,
                         beta_w: float, gamma_m2: float = GAMMA_M2) -> dict:
    """Directional method on the throat section:
    ``√(σ⊥² + 3(τ⊥² + τ∥²)) ≤ f_u/(β_w·γ_M2)`` and ``σ⊥ ≤ 0.9·f_u/γ_M2``.

    Returns the two stresses, their limits and ``util``, the greater ratio.
    """
    sigma = math.sqrt(sigma_perp ** 2 + 3.0 * (tau_perp ** 2 + tau_par ** 2))
    sigma_rd, perp_rd = f_u / (beta_w * gamma_m2), 0.9 * f_u / gamma_m2
    return {"sigma": sigma, "sigma_rd": sigma_rd, "sigma_perp": abs(sigma_perp), "sigma_perp_rd": perp_rd,
            "util": max(sigma / sigma_rd, abs(sigma_perp) / perp_rd)}


def throat_stresses(a: float, n: float = 0.0, v_t: float = 0.0, v_l: float = 0.0,
                    angle: float = 45.0) -> tuple[float, float, float]:
    """``(σ⊥, τ⊥, τ∥)`` of a fillet weld from the forces per length it transmits:
    ``n`` normal to the face it is welded to, ``v_t`` in that face across the
    weld and ``v_l`` along it. ``angle``: of the throat to that face."""
    c, s = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    return (n * c - v_t * s) / a, (n * s + v_t * c) / a, v_l / a


def design_shear_strength(f_u: float, beta_w: float, gamma_m2: float = GAMMA_M2) -> float:
    """``f_vw,d = f_u/(√3·β_w·γ_M2)`` of the simplified method."""
    return f_u / (math.sqrt(3.0) * beta_w * gamma_m2)


def simplified_resistance(a: float, f_u: float, beta_w: float, gamma_m2: float = GAMMA_M2) -> float:
    """``F_w,Rd = f_vw,d·a`` per length, whatever the direction of the force."""
    return design_shear_strength(f_u, beta_w, gamma_m2) * a


def filler_strength(f_u: float, filler: str) -> tuple[float, float]:
    """``(0.25·f_u + 0.75·f_u,FM, β_w,mod)`` for a filler metal of another
    strength than the parent one, steels of S460 and above (2024 Eqs. 6.2 and
    6.6): use them as ``f_u`` and ``β_w``."""
    f_u_fm, beta = FILLER_METALS[filler]
    return 0.25 * f_u + 0.75 * f_u_fm, beta


def effective_length(length: float, a: float, full_size: bool = True) -> float:
    """The length of a fillet weld that carries force: the overall length, less
    ``2a`` where it is not full size to its ends, and nothing below
    ``max(30 mm, 6a)``."""
    out = length if full_size else length - 2.0 * a
    return out if out >= max(30.0, 6.0 * a) else 0.0


def long_lap_factor(l_j: float, a: float) -> float:
    """``β_Lw,1 = 1.2 − 0.2·L_j/(150a) ≤ 1`` of a lap joint longer than
    ``150a`` (2005 Eq. 4.9, 2024 Eq. 6.15)."""
    return min(1.2 - 0.2 * l_j / (150.0 * a), 1.0)


def long_stiffener_factor(l_w: float) -> float:
    """``β_Lw,2 = 1.1 − L_w/17`` (``l_w`` in mm), between 0.6 and 1, for welds
    over 1.7 m on transverse stiffeners of plated members."""
    return min(max(1.1 - l_w / 17000.0, 0.6), 1.0)
