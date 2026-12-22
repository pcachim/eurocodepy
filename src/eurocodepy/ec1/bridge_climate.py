# Copyright (c) 2024 Paulo Cachim
# SPDX-License-Identifier: MIT
"""Wind and temperature on the deck of a road bridge: EN 1991-1-4 section 8 and EN 1991-1-5 section 6 (approach 1), with the Portuguese National Annex
(``annex="PT"``, the default) or the recommended values (``"EU"``). An annex with no values of its own for the decks takes those of the annex it is a patch of (``base``), else the
recommended ones (``climate_annex`` says which). The coefficients of the wind are the same in both.

Forces in kN per metre of deck, temperatures in °C, lengths in m. The wind force on the deck is the simplified one of 8.3.2 with C = ce cf,x, that is
``qp(ze) cf,x dtot`` in x (across the deck), ``qp(ze) cf,z b`` in z and a share of that in x along it (y). Values in ``data/bridge_factors.json``.
"""
from __future__ import annotations

import json
from importlib import resources

BARRIERS = ("none", "open", "solid", "open_both")        # none; open parapet or safety barrier; solid; open parapet and open safety barrier
SURFACING = ("none", "waterproof", "50", "100", "150", "ballast")


def _data() -> dict:
    return json.loads(resources.files("eurocodepy").joinpath("data/bridge_factors.json").read_text(encoding="utf-8"))


def climate_annex(annex: str = "PT") -> str:
    """The annex whose temperatures of the decks are used for ``annex``: itself if it has them, else its base's, else ``"EU"``, the recommended values. An annex that is not
    registered is a ``ValueError``."""
    from eurocodepy import annex as annexes
    known, code = _data()["thermal"], str(annex).strip().upper()
    while code not in known:
        code = str(annexes.get_annex(code).get("base") or "EU").strip().upper()
    return code


def _thermal(annex: str) -> dict:
    return _data()["thermal"][climate_annex(annex)]


def _of_type(table: dict, deck_type: int):
    """The entry of a type of deck: 1 steel, 2 composite, 3 concrete (beam or slab), 4 concrete box girder, which is that of 3 where it has none."""
    key = str(deck_type)
    return table[key] if key in table or key != "4" else table["3"]


def dtot(d: float, barriers: str = "none", sides: int = 2, d1: float = 0.0, traffic: bool = False, road: bool = True) -> float:
    """The height of the reference area of the wind in x (8.3.1(4) and (5), Table 8.1): ``d`` the depth of the deck (to the level of the carriageway),
    ``barriers`` as in ``BARRIERS`` on ``sides`` (1 or 2) sides, ``d1`` the height of a solid barrier. With ``traffic`` the area is that of 2 m above the
    carriageway (4 m above the rails) where that is the larger."""
    if barriers not in BARRIERS:
        raise ValueError(f"the barriers are one of {', '.join(BARRIERS)}, not {barriers!r}")
    if sides not in (1, 2):
        raise ValueError("the barriers are on one side or on two")
    extra = {"none": 0.0, "open": 0.3 * sides, "solid": d1 * sides, "open_both": 0.6 * sides}[barriers]
    without = d + extra
    if not traffic:
        return without
    return max(without, d + _data()["wind"]["traffic_height"]["road" if road else "rail"])


def wind_per_metre(qp: float, d_tot: float, b: float, girders: str = "plate", cfx0: float | None = None, cfz: float | None = None) -> dict:
    """The wind on the deck per metre of its length, ``qp`` the peak pressure at ze (kN/m2): ``x`` across it (``qp cf,x0 dtot``), ``z`` vertical, up or down
    (``qp cf,z b``, ``b`` the width of the deck; its eccentricity is b / 4) and ``y`` along it (a share of ``x``: 25 % plate girders, 50 % trusses)."""
    w = _data()["wind"]
    cfx0 = w["cfx0"] if cfx0 is None else cfx0
    cfz = w["cfz"] if cfz is None else cfz
    if girders not in w["y_share"]:
        raise ValueError(f"the girders are one of {', '.join(w['y_share'])}, not {girders!r}")
    x = qp * cfx0 * d_tot
    return {"x": x, "z": qp * cfz * b, "y": w["y_share"][girders] * x, "e": b / 4}


def uniform_range(deck_type: int, tmax: float, tmin: float, t0: float | None = None, annex: str = "PT") -> dict:
    """The uniform component of the temperature of the deck (EN 1991-1-5 6.1.3): ``Te_max``, ``Te_min`` from the shade air temperatures of the site,
    ``dTN_exp = Te_max - T0`` and ``dTN_con = T0 - Te_min``."""
    t = _thermal(annex)
    shift = _of_type(t["uniform_shift"], deck_type)
    t0 = t["T0"] if t0 is None else t0
    te_max, te_min = tmax + shift["max"], tmin + shift["min"]
    return {"Te_max": te_max, "Te_min": te_min, "T0": t0, "dTN_exp": te_max - t0, "dTN_con": t0 - te_min}


def gradient(deck_type: int, surfacing: str = "50", annex: str = "PT") -> dict:
    """The linear difference of temperature between the top and the bottom of the deck (approach 1): ``heat`` the top warmer, ``cool`` the bottom warmer
    (positive numbers), with ksur of the surfacing (Table 6.2)."""
    t = _thermal(annex)
    if surfacing not in SURFACING:
        raise ValueError(f"the surfacing is one of {', '.join(SURFACING)}, not {surfacing!r}")
    heat, cool = _of_type(t["dTM"], deck_type)
    k_heat, k_cool = _of_type(t.get("ksur") or _data()["thermal"]["PT"]["ksur"], deck_type)[surfacing]
    return {"heat": heat * k_heat, "cool": cool * k_cool, "k_heat": k_heat, "k_cool": k_cool}


def omegas(annex: str = "PT") -> tuple:
    """``(omega_N, omega_M)`` of 6.1.5: 0.8 and 0.8 in Portugal, 0.35 and 0.75 recommended."""
    t = _thermal(annex)
    return t["omega_N"], t["omega_M"]
