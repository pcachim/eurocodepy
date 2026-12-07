# Copyright (c) 2024 Paulo Cachim
# SPDX-License-Identifier: MIT

"""EN 1991-1-4 §7.2 - pressure coefficients of rectangular buildings.

Vertical walls, flat roofs (sharp eaves or parapets) and the default internal
pressure. Coefficients are positive towards the surface. Zones are given in the
axes of the wind: ``s`` the distance from the windward edge, ``t`` across the
wind (``0..b``), ``z`` the height above the ground.
"""
import json
from functools import lru_cache
from math import ceil, log10
from pathlib import Path

from numpy import interp

_DATA = Path(__file__).resolve().parents[2] / "data" / "wind_pressure_coefficients.json"


@lru_cache(maxsize=1)
def _table() -> dict:
    with _DATA.open(encoding="utf-8") as fh:
        return json.load(fh)


def cpe_area(cpe1: float, cpe10: float, area: float) -> float:
    """``cpe`` of a loaded area in m² (Fig. 7.2)."""
    if area <= 1.0:
        return cpe1
    if area >= 10.0:
        return cpe10
    return cpe1 - (cpe1 - cpe10) * log10(area)


def _at(x: float, xs: list, rows: list) -> tuple[float, float]:
    return tuple(round(float(interp(x, xs, [r[k] for r in rows])), 4) for k in (0, 1))


def wall_cpe(h_d: float) -> dict:
    """``{zone: (cpe10, cpe1)}`` of the walls A to E (Table 7.1); beyond ``h/d = 5`` those of 5."""
    t = _table()["walls"]
    return {zone: _at(h_d, t["h_d"], t[zone]) for zone in "ABCDE"}


def flat_roof_cpe(parapet_ratio: float = 0.0, i_sign: int = 1) -> dict:
    """``{zone: (cpe10, cpe1)}`` of the zones F to I of a flat roof (Table 7.2).

    ``parapet_ratio`` is ``hp/h`` (0: sharp eaves); zone I is ±0.2, both to be
    considered: ``i_sign`` chooses one.
    """
    t = _table()["flat_roof"]
    out = {zone: _at(parapet_ratio, t["hp_h"], t[zone]) for zone in "FGH"}
    i = t["I"] if i_sign >= 0 else -t["I"]
    out["I"] = (i, i)
    return out


def default_cpi() -> tuple[float, float]:
    """The values to take where ``mu`` is not computed (§7.2.9(6), note 2)."""
    return tuple(_table()["cpi_default"])


def correlation_factor(h_d: float) -> float:
    """Lack of correlation between the windward and leeward faces (§7.2.2(3))."""
    c = _table()["correlation"]
    return float(interp(h_d, c["h_d"], c["factor"]))


def edge_distance(b: float, h: float) -> float:
    """``e = min(b, 2h)``."""
    return min(b, 2.0 * h)


def windward_strips(h: float, b: float) -> list[tuple[float, float, float]]:
    """``(z0, z1, ze)`` of the windward wall (Fig. 7.4); the middle part in strips of at most ``b``."""
    if h <= b:
        return [(0.0, h, h)]
    if h <= 2 * b:
        return [(0.0, b, b), (b, h, h)]
    n = ceil((h - 2 * b) / b - 1e-9)
    step = (h - 2 * b) / n if n else 0.0
    middle = [(b + k * step, b + (k + 1) * step, b + (k + 1) * step) for k in range(n)]
    return [(0.0, b, b), *middle, (h - b, h, h)]


def side_wall_zones(b: float, d: float, h: float) -> list[tuple[str, float, float]]:
    """``(zone, s0, s1)`` of a wall parallel to the wind (Fig. 7.5)."""
    e = edge_distance(b, h)
    if e >= 5 * d:
        return [("A", 0.0, d)]
    limits = [("A", 0.0, e / 5), ("B", e / 5, e), ("C", e, d)]
    return [(z, s0, min(s1, d)) for z, s0, s1 in limits if s0 < d - 1e-9]


def flat_roof_zones(b: float, d: float, h: float) -> list[tuple[str, float, float, float, float]]:
    """``(zone, s0, s1, t0, t1)`` of a flat roof (Fig. 7.6)."""
    e = edge_distance(b, h)
    first = min(e / 10, d)
    out = [("F", 0.0, first, 0.0, e / 4), ("G", 0.0, first, e / 4, b - e / 4), ("F", 0.0, first, b - e / 4, b)]
    out += [("H", first, min(e / 2, d), 0.0, b), ("I", min(e / 2, d), d, 0.0, b)]
    return [z for z in out if z[2] - z[1] > 1e-9 and z[4] - z[3] > 1e-9]
