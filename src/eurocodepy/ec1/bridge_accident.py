# Copyright (c) 2024 Paulo Cachim
# SPDX-License-Identifier: MIT
"""Accidental actions of a bridge (EN 1991-1-7) and actions during execution (EN 1991-1-6), with the recommended and indicative values of the standards.

Forces in kN, loads per area in kN/m2, heights and distances in m. The National Annex may give other values: they are in ``data/bridge_factors.json``
(``accident``, ``construction``) and the functions take them as arguments where the standards leave them open.
"""
from __future__ import annotations

import json
from importlib import resources


def _data() -> dict:
    return json.loads(resources.files("eurocodepy").joinpath("data/bridge_factors.json").read_text(encoding="utf-8"))


ROADS = ("motorway", "rural", "urban", "car_park_cars", "car_park_lorries")


def pier_impact(category: str) -> tuple[float, float]:
    """``(Fdx, Fdy)`` of a vehicle against a pier or a column near the road (Table 4.1), x along the travel: they do not act together (4.3.1(2))."""
    table = _data()["accident"]["road_pier"]
    if category not in table:
        raise ValueError(f"the road is one of {', '.join(table)}, not {category!r}")
    return tuple(table[category])


def deck_impact(category: str, clearance: float | None = None, h0: float | None = None, h1: float | None = None) -> tuple[float, float]:
    """``(Fdx, rF)``: the force of a lorry against the superstructure (Table 4.2) and its reduction by the clearance ``h`` under it (Figure 4.2: 1 at ``h0``,
    0 at ``h1``, in a straight line); without ``clearance`` rF is 1. 0 when ``h`` is ``h1`` or more: no impact need be considered (4.3.2(1) NOTE 3)."""
    data = _data()["accident"]
    table = data["road_deck"]
    if category not in table:
        raise ValueError(f"the road is one of {', '.join(table)}, not {category!r}")
    h0 = data["clearance"]["h0"] if h0 is None else h0
    h1 = data["clearance"]["h1"] if h1 is None else h1
    if h1 <= h0:
        raise ValueError("h1 is greater than h0")
    r = 1.0 if clearance is None else min(1.0, max(0.0, (h1 - clearance) / (h1 - h0)))
    return float(table[category]), r


def ship_impact(kind: str, ship: str, harbour: bool = False, dynamic: bool = True) -> dict:
    """``{"fdx", "fdy", "fr"}`` of a ship against a pier (Tables C.3 and C.4, 4.6): ``kind`` ``"inland"`` (CEMT class) or ``"sea"`` (small, medium, large, very_large);
    in a harbour the forces go by 0.5; ``dynamic`` multiplies by the amplification of C.4.1(4) (1.3 frontal, 1.7 lateral) where the structure is not analysed
    dynamically. ``fr = mu Fdy`` acts with the lateral force (4.1)."""
    s = _data()["accident"]["ship"]
    if kind not in ("inland", "sea") or ship not in s[kind]:
        raise ValueError(f"the ship is one of {', '.join(s['inland'])} (inland) or {', '.join(s['sea'])} (sea), not {ship!r}")
    fx, fy = s[kind][ship]
    if harbour:
        fx, fy = fx * s["harbour"], fy * s["harbour"]
    if dynamic:
        fx, fy = fx * s["amplification"]["frontal"], fy * s["amplification"]["lateral"]
    return {"fdx": float(fx), "fdy": float(fy), "fr": float(s["mu"] * fy)}


def execution_loads() -> dict:
    """The construction loads of Table 4.1 with the recommended values: ``qca`` personnel, ``qcb`` and ``fcb`` storage on a bridge, ``qcc`` equipment (kN/m2, kN)."""
    c = _data()["construction"]
    return {k: float(c[k]) for k in ("qca", "qcb", "fcb", "qcc")}


def return_period(days: float) -> int:
    """The return period of the climatic actions of an execution phase of ``days`` days (Table 3.1: 2, 5, 10 or 50 years)."""
    for limit, years in _data()["construction"]["return_period"]:
        if days <= limit:
            return int(years)
    return 50


def snow_during_execution(characteristic: float, daily_removal: bool = False, equ: bool = False) -> float:
    """The snow load on a bridge during execution (A2.4): reduced to 30 % where it is removed daily, 75 % for the static equilibrium (EQU)."""
    c = _data()["construction"]
    return characteristic * (c["snow_reduction"] if daily_removal else c["snow_equ"] if equ else 1.0)


def launching_friction(vertical: float, mu: float | None = None) -> dict:
    """The horizontal friction forces of an incremental launching (A2.5): ``{"min", "max"}`` with mu min and max, the total not less than 10 % of the vertical
    load (``vertical`` kN) and set to give the least favourable effect: ``{"min": mu_min V, "max": mu_max V, "least": 0.10 V}``."""
    c = _data()["construction"]["launching"]
    lo, hi = (c["mu_min"], c["mu_max"]) if mu is None else (mu, mu)
    return {"min": lo * vertical, "max": hi * vertical, "least": c["friction_share"] * vertical}


def deck_upward() -> float:
    """The upward inclination, in degrees, of the impact on the underside of a deck (4.3.2(1) NOTE 4): 10."""
    return float(_data()["accident"]["deck_upward_deg"])
