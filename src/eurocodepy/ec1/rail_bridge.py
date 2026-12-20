# Copyright (c) 2024 Paulo Cachim
# SPDX-License-Identifier: MIT
"""Railway bridges, EN 1991-2 section 6: the dynamic factor, the factor of the track irregularities (annex C) and the classification factor alpha.
Lengths in m."""
from __future__ import annotations

import json
from importlib import resources
from math import exp, sqrt


def _rail() -> dict:
    return json.loads(resources.files("eurocodepy").joinpath("data/bridge_factors.json").read_text(encoding="utf-8"))["rail"]


def dynamic_factor(length: float, maintenance: str = "standard", cover: float = 0.0) -> float:
    """``Phi`` of LM71, SW/0 and SW/2 for the determinant length ``length`` (6.4.5.2, eqs. 6.4 and 6.5): ``careful`` maintenance Phi2 = 1.44 / (sqrt(L) - 0.2) + 0.82
    between 1.00 and 1.67; ``standard`` Phi3 = 2.16 / (sqrt(L) - 0.2) + 0.73 between 1.00 and 2.00 (the one to use if none is specified, and in Portugal NA-6.4.5.2(3)P).
    ``cover``: the height h of fill over the deck of an arch or concrete bridge, which reduces it where it is over 1 m (6.4.5.4, eq. 6.8): Phi - (h - 1) / 10, not below 1."""
    data = _rail()["dynamic"]
    if maintenance not in data:
        raise ValueError(f"the maintenance is one of {', '.join(data)}, not {maintenance!r}")
    if not length > 0.04:
        raise ValueError("the determinant length is positive (over 0.04 m)")
    d = data[maintenance]
    phi = min(max(d["a"] / (sqrt(length) - 0.2) + d["b"], 1.0), d["max"])
    if cover > 1.0:
        phi = max(phi - (cover - 1.0) / 10.0, 1.0)
    return phi


def alpha_values() -> list[float]:
    """The values of the classification factor alpha (6.3.2(3))."""
    return list(_rail()["alpha"])


def phi_irregularities(length: float, frequency: float, speed: float | None = None) -> float:
    """``phi''``, the part of the dynamic factor from the irregularities of the track and the imperfections of the vehicles (annex C, eq. C.4), for
    the determinant length ``length`` (m) and the first natural frequency of bending ``frequency`` n0 (Hz) at the ``speed`` (m/s; None: over 22 m/s):
    alpha / 100 [56 exp(-(L/10)^2) + 50 (L n0 / 80 - 1) exp(-(L/20)^2)], not negative, with alpha = v / 22 up to 22 m/s and 1 above.
    A dynamic analysis adds phi''/2 of the static effects (6.4.6.5(3), eq. 6.17); a real train in annex C, phi'' (standard maintenance) or phi''/2."""
    if not length > 0:
        raise ValueError("the determinant length is positive")
    if not frequency > 0:
        raise ValueError("the first natural frequency is positive")
    if speed is not None and speed < 0:
        raise ValueError("the speed is not negative")
    alpha = 1.0 if speed is None or speed > 22.0 else speed / 22.0
    value = alpha / 100.0 * (56.0 * exp(-(length / 10.0) ** 2) + 50.0 * (length * frequency / 80.0 - 1.0) * exp(-(length / 20.0) ** 2))
    return max(value, 0.0)
