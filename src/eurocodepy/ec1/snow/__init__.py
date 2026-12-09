# Copyright (c) 2024 Paulo Cachim
# SPDX-License-Identifier: MIT

"""Eurocode 1 - Snow loads (EN 1991-1-3).

Shape coefficients of single slope, pitched and cylindrical roofs and of a roof
abutting a taller construction, and the persistent and exceptional loads. Not
implemented: multi-span roofs, the exceptional drifts of Annex B, and local
effects (projections, overhanging snow, snow guards). Lengths in m, loads in
kN/m², angles in degrees.
"""
from typing import NamedTuple

from numpy import interp

from eurocodepy import dbase


def snow_parameters(locale: str = "EU") -> dict:
    """The values of an annex; the recommended ones where it has none."""
    table = dbase.Loads["Snow"]["locale"]
    return {**table["EU"], **table.get(locale.strip().upper(), {})}


def mu1(alpha: float, locale: str = "EU") -> float:
    """Shape coefficient of a roof sloping ``alpha`` degrees, snow free to slide off (EN 1991-1-3 Table 5.2).

    It is the one load arrangement of a monopitch roof (§5.3.2).
    """
    table = snow_parameters(locale)["mu1"]
    return float(interp(alpha, table["angle"], table["value"]))


def pitched_roof(alpha1: float, alpha2: float, locale: str = "EU") -> dict:
    """Shape coefficients of the two sides of a pitched roof (§5.3.3, Fig. 5.3).

    Returns:
        ``{"undrifted", "drifted_side_1", "drifted_side_2"}``, each ``(side 1, side 2)``;
        ``drifted_side_1`` is the arrangement with side 1 reduced.

    """
    a, b = mu1(alpha1, locale), mu1(alpha2, locale)
    k = snow_parameters(locale)["drift_factor"]
    return {"undrifted": (a, b), "drifted_side_1": (k * a, b), "drifted_side_2": (a, k * b)}


def cylindrical_roof(rise: float, width: float, locale: str = "EU") -> dict:
    """Shape coefficients of a cylindrical roof (§5.3.5, Fig. 5.6), for the part sloping 60° or less.

    Returns:
        ``{"undrifted": mu, "drifted": (one side, other side)}``, the drifted
        values being the peaks of the arrangement of Fig. 5.6.

    """
    if rise < 0 or width <= 0:
        msg = "the rise cannot be negative and the width must be positive"
        raise ValueError(msg)
    p = snow_parameters(locale)
    c = p["cylindrical"]
    mu3 = min(c["base"] + c["slope"] * rise / width, c["max"])
    return {"undrifted": c["undrifted"], "drifted": (p["drift_factor"] * mu3, mu3)}


class AbuttingDrift(NamedTuple):
    """Drift on a roof below a taller construction (§5.3.6, Fig. 5.7)."""

    mu1: float
    mu_s: float
    mu_w: float
    mu2: float   # at the wall
    ls: float    # length of the drift
    mu_end: float  # at the end of the lower roof, or mu1 where the drift ends before it


def abutting_roof(h: float, b1: float, b2: float, sk: float, mu_s: float = 0.0,
                  locale: str = "EU") -> AbuttingDrift:
    """Shape coefficients of a roof abutting a taller construction (§5.3.6).

    Args:
        h: height of the step.
        b1: width of the upper roof.
        b2: width of the lower roof.
        sk: snow load on the ground.
        mu_s: snow sliding from an upper roof steeper than 15° (half the total
            maximum load of that slope, spread on the drift); 0 otherwise.
        locale: annex.

    """
    if min(h, sk) <= 0 or min(b1, b2) <= 0 or mu_s < 0:
        msg = "h, b1, b2 and sk must be positive and mu_s not negative"
        raise ValueError(msg)
    p = snow_parameters(locale)["abutting"]
    low, high = p["mu_w"]
    mu_w = max(low, min((b1 + b2) / (2 * h), p["gamma"] * h / sk, high))
    base, mu2 = p["mu1"], mu_s + mu_w
    ls = max(p["ls"][0], min(2 * h, p["ls"][1]))
    end = base if b2 >= ls else mu2 - (mu2 - base) * b2 / ls
    return AbuttingDrift(base, mu_s, mu_w, mu2, ls, end)


def roof_snow_load(sk: float, mu: float, ce: float = 1.0, ct: float = 1.0) -> float:
    """Persistent snow on a roof, per area in plan: ``s = mu Ce Ct sk`` (EN 1991-1-3 Eq. 5.1).

    With ``sk`` the exceptional ground snow it is the exceptional fall (Eq. 5.2).
    """
    return mu * ce * ct * sk


def exceptional_ground_snow(sk: float, locale: str = "EU") -> float:
    """``sAd = Cesl sk`` (§4.3)."""
    return snow_parameters(locale)["Cesl"] * sk


def ground_snow_load(zone: str, altitude: float, locale: str = "PT") -> float:
    """``sk`` (kN/m²) at the ground of a snow ``zone`` at ``altitude`` (m), as the annex gives it.

    The form of the annex (its ``ground`` entry) is one of:

    * ``zone_altitude``: ``sk = Cz [1 + (A / A0)²]``, ``Cz`` of the zone (the Portuguese annex: Z1, Z2, Z3 and A0 = 500 m);
    * ``zone_additive``: ``sk = s_ref + (A - A_ref) / D``, ``s_ref`` of the zone at the altitude ``A_ref`` (the UK annex, NA.2.8:
      six zones, ``A_ref`` = 100 m, ``D`` = 525 m).

    Raises:
        KeyError: the annex gives no ground snow, or has no such zone.
        ValueError: a form of the annex that is not known here.
    """
    ground = snow_parameters(locale).get("ground")
    if not ground:
        msg = f"The annex {locale!r} gives no ground snow load"
        raise KeyError(msg)
    form = ground.get("form")
    if form not in ("zone_altitude", "zone_additive"):
        msg = f"Unknown form of the ground snow load of {locale!r}: {form!r}"
        raise ValueError(msg)
    table = ground["Cz"] if form == "zone_altitude" else ground["s_ref"]
    key = str(zone).strip().upper()
    if key not in table:
        msg = f"No snow zone {zone!r} in the annex {locale!r}: {', '.join(table)}"
        raise KeyError(msg)
    if form == "zone_altitude":
        return table[key] * (1.0 + (float(altitude) / ground["A0"]) ** 2)
    return table[key] + (float(altitude) - ground["A_ref"]) / ground["D"]