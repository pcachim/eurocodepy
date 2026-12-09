# Copyright (c) 2026 Paulo Cachim
# SPDX-License-Identifier: MIT

"""EN 1991-1-4 §7.2.4 and §7.2.5 - pressure coefficients of monopitch and duopitch roofs.

The zones (Figs. 7.7 and 7.8) and the coefficients (Tables 7.3a, 7.3b, 7.4a and 7.4b) of a roof of a rectangular building. ``kind`` is the table:
``"mono_0"`` and ``"mono_180"`` (monopitch, wind towards the high eave or the low one), ``"mono_90"`` (across the slope), ``"duo_0"`` (duopitch, wind across the
ridge) and ``"duo_90"`` (along the ridge). Angles in degrees, lengths in m. Between ``-5`` and ``5`` degrees the roof is a flat one (§7.2.3): not here.

Where the table gives both signs (the pressure changes quickly between positive and negative values) there are several arrangements: ``variants`` lists them, one
sign for each group of zones (Table 7.3a: ``F G H``; Table 7.4a: ``F G H`` and ``I J``), none of which may be mixed in the same face (note 1 of both tables).
Between angles the values of the same sign are interpolated (note 2).
"""
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

from .coefficients import edge_distance

_DATA = Path(__file__).resolve().parents[2] / "data" / "wind_pitched_roofs.json"
KINDS = ("mono_0", "mono_180", "mono_90", "duo_0", "duo_90")
#: the groups of zones that take one sign together
_GROUPS = {"mono_0": [("F", "G", "H")], "mono_180": [("F", "G", "H")], "mono_90": [("Fup", "Flow", "G", "H", "I")],
           "duo_0": [("F", "G", "H"), ("I", "J")], "duo_90": [("F", "G", "H", "I")]}
GROUPS = _GROUPS
MINIMUM_ANGLE = 5.0
MAXIMUM_ANGLE = 75.0


@lru_cache(maxsize=1)
def _table() -> dict:
    with _DATA.open(encoding="utf-8") as fh:
        return json.load(fh)


def _check(kind: str, alpha: float) -> None:
    if kind not in KINDS:
        msg = f"kind must be one of {', '.join(KINDS)}"
        raise ValueError(msg)
    low = -45.0 if kind.startswith("duo") else MINIMUM_ANGLE
    if kind.startswith("mono") and alpha < MINIMUM_ANGLE or kind.startswith("duo") and abs(alpha) < MINIMUM_ANGLE or alpha < low or alpha > MAXIMUM_ANGLE:
        msg = (f"the pitch {alpha:g}° is outside the table: "
               + ("5° to 75°" if kind.startswith("mono") else "-45° to -5° and 5° to 75°") + " (below 5° the roof is a flat one, §7.2.3)")
        raise ValueError(msg)


def _value(rows: list, angles: list, alpha: float, sign: int):
    """The ``[cpe10, cpe1]`` of one sign at ``alpha`` (interpolated between rows of the same side of zero that have it), or None."""
    index = 0 if sign < 0 else 1
    side = [(a, row[index]) for a, row in zip(angles, rows) if (a > 0) == (alpha > 0)]
    for k, (a, v) in enumerate(side):
        if abs(a - alpha) < 1e-9:
            return v
        if a < alpha and k + 1 < len(side) and side[k + 1][0] > alpha and (side[k + 1][0] - alpha) > 0:
            b, w = side[k + 1]
            if v is None or w is None:
                return None
            t = (alpha - a) / (b - a)
            return [round(v[i] + t * (w[i] - v[i]), 4) for i in (0, 1)]
    return None


def variants(kind: str, alpha: float) -> list[tuple[int, ...]]:
    """The arrangements of signs: a tuple with a sign (``-1`` or ``+1``) for each group of zones, those that give different coefficients."""
    _check(kind, alpha)
    t = _table()[kind]
    groups, seen, out = _GROUPS[kind], set(), []
    options = []
    for group in groups:
        options.append([s for s in (-1, 1) if all(_value(t[z], t["alpha"], alpha, s) is not None for z in group)])
    combos = [()]
    for opts in options:
        combos = [c + (s,) for c in combos for s in opts]
    for combo in combos:
        key = tuple(tuple(_zone(kind, alpha, combo).items()))
        if key not in seen:
            seen.add(key)
            out.append(combo)
    return out


def _zone(kind: str, alpha: float, signs: tuple[int, ...]) -> dict:
    t = _table()[kind]
    out = {}
    for group, sign in zip(_GROUPS[kind], signs):
        for z in group:
            v = _value(t[z], t["alpha"], alpha, sign)
            if v is None:
                msg = f"the table has no {'positive' if sign > 0 else 'negative'} value of zone {z} at {alpha:g}°"
                raise ValueError(msg)
            out[z] = (v[0], v[1])
    return out


def roof_cpe(kind: str, alpha: float, signs: tuple[int, ...] | None = None) -> dict:
    """``{zone: (cpe10, cpe1)}`` of the roof; ``signs``: one of ``variants`` (the first where not given)."""
    _check(kind, alpha)
    chosen = variants(kind, alpha)[0] if signs is None else tuple(signs)
    if len(chosen) != len(_GROUPS[kind]):
        msg = f"{len(_GROUPS[kind])} sign(s) are needed for {kind}"
        raise ValueError(msg)
    return _zone(kind, alpha, chosen)


def mono_roof_zones(kind: str, b: float, d: float, h: float) -> list[tuple[str, float, float, float, float]]:
    """``(zone, s0, s1, t0, t1)`` of a monopitch roof (Fig. 7.7), ``b`` across the wind and ``d`` along it, ``h`` the height of the high eave.

    ``s`` is the distance from the windward edge. For ``"mono_90"`` ``t`` is measured from the low eave (``Flow`` at its end, ``Fup`` at the high one);
    otherwise from either side."""
    e = edge_distance(b, h)
    first = min(e / 10, d)
    if kind == "mono_90":
        mid = min(e / 2, d)
        out = [("Flow", 0.0, first, 0.0, e / 4), ("G", 0.0, first, e / 4, b - e / 4), ("Fup", 0.0, first, b - e / 4, b),
               ("H", first, mid, 0.0, b), ("I", mid, d, 0.0, b)]
    elif kind in ("mono_0", "mono_180"):
        out = [("F", 0.0, first, 0.0, e / 4), ("G", 0.0, first, e / 4, b - e / 4), ("F", 0.0, first, b - e / 4, b), ("H", first, d, 0.0, b)]
    else:
        msg = "kind must be mono_0, mono_180 or mono_90"
        raise ValueError(msg)
    return [z for z in out if z[2] - z[1] > 1e-9 and z[4] - z[3] > 1e-9]


def duo_roof_zones(kind: str, b: float, d: float, h: float, ridge: float | None = None) -> list[tuple[str, float, float, float, float]]:
    """``(zone, s0, s1, t0, t1)`` of a duopitch roof (Fig. 7.8), ``h`` the height of the eaves. For ``"duo_0"`` ``ridge`` is the distance of the ridge (or trough)
    from the windward edge; ``J`` is the strip of ``e/10`` after it."""
    e = edge_distance(b, h)
    first = min(e / 10, d)
    if kind == "duo_90":
        mid = min(e / 2, d)
        out = [("F", 0.0, first, 0.0, e / 4), ("G", 0.0, first, e / 4, b - e / 4), ("F", 0.0, first, b - e / 4, b), ("H", first, mid, 0.0, b), ("I", mid, d, 0.0, b)]
    elif kind == "duo_0":
        r = d / 2 if ridge is None else min(max(ridge, first), d)
        j = min(r + e / 10, d)
        out = [("F", 0.0, first, 0.0, e / 4), ("G", 0.0, first, e / 4, b - e / 4), ("F", 0.0, first, b - e / 4, b),
               ("H", first, r, 0.0, b), ("J", r, j, 0.0, b), ("I", j, d, 0.0, b)]
    else:
        msg = "kind must be duo_0 or duo_90"
        raise ValueError(msg)
    return [z for z in out if z[2] - z[1] > 1e-9 and z[4] - z[3] > 1e-9]
