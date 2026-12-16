# Copyright (c) 2026 Paulo Cachim
# SPDX-License-Identifier: MIT

"""Eurocode 7 - partial factors of EN 1997-1 Annex A and of the national annexes.

The recommended values are in the database (``Editions.ec7``); a national annex
(``annex="PT"``) changes what it determines. ``None`` or ``"EU"`` are the
recommended values.

Seismic design situations: the factors on the soil parameters are those of
EN 1998-5 3.1(3); the Portuguese annex sends them, and those on the resistances,
to the accidental values of NP EN 1997-1. The Eurocode leaves the resistances of
accidental and seismic situations open: the recommended sets here are 1.0.
"""

from eurocodepy import dbase

SITUATIONS = ("persistent", "accidental", "seismic")
LIMIT_STATES = ("STR/GEO", "EQU", "UPL", "HYD")
# The sets of the persistent and transient STR/GEO combinations: (name, actions, materials, resistances)
_APPROACHES = {
    "DA1": (("DA1-1", "A1", "M1", "R1"), ("DA1-2", "A2", "M2", "R1")),
    "DA2": (("DA2", "A1", "M1", "R2"),),
    "DA3": (("DA3", "A2", "M2", "R3"),),
}
_STRUCTURES = ("spread", "retaining", "slope", "pile_driven", "pile_bored", "pile_cfa", "anchor")


def partial_factors(annex: str | None = None) -> dict:
    """All the partial, correlation and model factors of EN 1997-1 for an annex.

    Returns a copy with ``design_approaches``, ``actions``, ``materials``,
    ``resistances``, ``correlation``, ``model_factors`` and
    ``slope_serviceability``.
    """
    if annex is not None and str(annex).strip().upper() == "EU":
        annex = None
    return dbase.get_edition_params("ec7", "partial_factors", annex=annex)


def design_factors(limit_state: str = "STR/GEO", situation: str = "persistent",
                   annex: str | None = None, approach: str | None = None) -> list[dict]:
    """The combinations of factors for a limit state and a design situation.

    Args:
        limit_state: "STR/GEO", "EQU", "UPL" or "HYD".
        situation: "persistent" (and transient), "accidental" or "seismic".
        annex: "PT", another registered annex, or None for the recommended values.
        approach: "DA1", "DA2" or "DA3", for persistent STR/GEO only; None is the
            first the annex allows. One the annex does not allow is refused.

    Returns:
        A list of combinations (two for DA1): ``name``, ``actions`` (``g_unf``,
        ``g_fav``, ``q_unf``, ``q_fav``), ``materials`` (``phi`` on tan phi',
        ``c``, ``cu``, ``qu``, ``gamma``; None for HYD) and ``resistances``
        (by type of structure: ``spread``, ``retaining``, ``slope``,
        ``pile_driven``, ``pile_bored``, ``pile_cfa``, ``anchor``; ``upl`` for
        UPL; None where no resistance factor applies). In DA1-2 the resistances
        of piles and anchors are those of set R4, and their resistance is computed
        with the soil parameters of M1, not the ``materials`` returned (M2, which
        then applies to the unfavourable actions of the ground, such as negative
        skin friction; EN 1997-1 2.4.7.3.4.2(2)).

    Raises:
        ValueError: unknown limit state, situation, approach or annex.

    """
    if limit_state not in LIMIT_STATES:
        raise ValueError(f"the limit state is one of {LIMIT_STATES}, not {limit_state!r}")
    if situation not in SITUATIONS:
        raise ValueError(f"the design situation is one of {SITUATIONS}, not {situation!r}")
    data = partial_factors(annex)
    actions, materials, resistances = data["actions"], data["materials"], data["resistances"]
    short = "STR" if limit_state == "STR/GEO" else limit_state

    def one(name: str, a: str, m: str | None, r: dict | None) -> dict:
        return {"name": name, "actions": actions[a], "materials": materials[m] if m else None, "resistances": r}

    if situation != "persistent":
        table = resistances[situation]
        r = None
        if limit_state == "STR/GEO":
            r = {k: table[k] for k in _STRUCTURES}
        elif limit_state == "UPL":
            r = {"upl": table["upl"]}
        m = None if limit_state == "HYD" else f"{'ACC' if situation == 'accidental' else 'SEISMIC'}_{short}"
        return [one(f"{limit_state} {situation}", f"ACC_{short}", m, r)]
    if limit_state == "EQU":
        return [one("EQU", "EQU", "EQU", None)]
    if limit_state == "UPL":
        return [one("UPL", "UPL", "UPL", {"upl": resistances["upl"]})]
    if limit_state == "HYD":
        return [one("HYD", "HYD", None, None)]
    approach = approach or data["design_approaches"][0]
    if approach not in data["design_approaches"]:
        raise ValueError(f"the design approaches of this annex are {data['design_approaches']}, not {approach!r}")
    out = []
    for name, a, m, r in _APPROACHES[approach]:
        # anchors and piles have a fourth set, R4, that DA1-2 uses (EN 1997-1 2.4.7.3.4.2)
        sets = {k: resistances[k]["R4" if name == "DA1-2" and k.startswith(("pile", "anchor")) else r] for k in _STRUCTURES}
        out.append(one(name, a, m, sets))
    return out
