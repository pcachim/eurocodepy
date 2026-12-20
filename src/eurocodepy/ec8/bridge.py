# Copyright (c) 2024 Paulo Cachim
# SPDX-License-Identifier: MIT
"""The behaviour factor of a bridge for linear analysis: EN 1998-2:2005+A2:2011 4.1.6, Table 4.1 and expressions (4.2) and the reductions of its clauses.

The factor is global (the type of the ductile members with the major share of the seismic resistance), one for each horizontal direction; the vertical
direction has q = 1.0 (4.1.6(12)). The National Annex may restrict the values.
"""
from __future__ import annotations

from math import sqrt

#: Table 4.1: ``member: (limited ductile, ductile)``; None where the table has no value; ``rc`` members take lambda(alpha_s) in the ductile column
MEMBERS = {
    "rc_pier": ("Reinforced concrete pier, vertical, in bending", 1.5, 3.5, True),
    "rc_strut": ("Reinforced concrete inclined strut in bending", 1.2, 2.1, True),
    "steel_pier": ("Steel pier, vertical, in bending", 1.5, 3.5, False),
    "steel_strut": ("Steel inclined strut in bending", 1.2, 2.0, False),
    "steel_braced": ("Steel pier with normal bracing", 1.5, 2.5, False),
    "steel_eccentric": ("Steel pier with eccentric bracing", None, 3.5, False),
    "abutment": ("Abutment rigidly connected to the deck", 1.5, 1.5, False),
    "locked_in": ("Locked-in structure (abutments)", 1.0, 1.0, False),
    "arch": ("Arch", 1.2, 2.0, False),
}
BEHAVIOUR = ("limited", "ductile")


def shear_span_factor(alpha_s: float) -> float:
    """lambda(alpha_s) of Table 4.1: 1 for a shear span ratio ``alpha_s = Ls / h`` of 3 or more, sqrt(alpha_s / 3) from 1 to 3."""
    if alpha_s < 1.0:
        raise ValueError("the shear span ratio alpha_s = Ls / h of a ductile pier is 1.0 or more (Table 4.1)")
    return 1.0 if alpha_s >= 3.0 else sqrt(alpha_s / 3.0)


def behaviour_factor(member: str, behaviour: str = "ductile", alpha_s: float | None = None, eta_k: float = 0.0, accessible: bool = True) -> dict:
    """``{"q", "steps"}``: the behaviour factor of ``member`` (one of ``MEMBERS``) with ``behaviour`` ``"limited"`` or ``"ductile"``, and what was done to it, in words.
    ``alpha_s``: the shear span ratio (reinforced concrete members, ductile behaviour). ``eta_k``: the normalised axial force of a reinforced concrete ductile member
    (5.3(4)): over 0.3 the factor is reduced by (4.2), and at 0.6 or more it is 1.0 (4.1.6(5)). ``accessible``: the plastic hinges can be inspected and repaired
    (4.1.6(6)): if not, the ductile values are multiplied by 0.6, not under 1.0."""
    if member not in MEMBERS:
        raise ValueError(f"the member is one of {', '.join(MEMBERS)}, not {member!r}")
    if behaviour not in BEHAVIOUR:
        raise ValueError("the behaviour is limited or ductile")
    label, limited, ductile, rc = MEMBERS[member]
    q = limited if behaviour == "limited" else ductile
    if q is None:
        raise ValueError(f"{label}: Table 4.1 has no limited ductile value")
    steps = [f"Table 4.1, {label}, {behaviour}: {q:g}"]
    if rc and behaviour == "ductile":
        if alpha_s is None:
            raise ValueError("a ductile reinforced concrete pier needs its shear span ratio alpha_s = Ls / h")
        lam = shear_span_factor(alpha_s)
        q *= lam
        steps = [f"Table 4.1, {label}, ductile: {MEMBERS[member][2]:g} lambda(alpha_s), alpha_s = {alpha_s:g}: lambda = {lam:.3f}, q = {q:.3f}"]
    if rc:
        if not 0.0 <= eta_k <= 1.0:
            raise ValueError("the normalised axial force is between 0 and 1")
        if eta_k >= 0.6:
            q, steps = 1.0, steps + [f"eta_k = {eta_k:g} is 0.6 or more: elastic behaviour, q = 1.0 (4.1.6(5))"]
        elif eta_k > 0.3:
            q = max(1.0, q - (eta_k - 0.3) / 0.3 * (q - 1.0))
            steps.append(f"eta_k = {eta_k:g} over 0.3: q = {q:.3f} by (4.2)")
    if behaviour == "ductile" and not accessible:
        q = max(1.0, 0.6 * q)
        steps.append(f"hinges not accessible: multiplied by 0.6, not under 1.0: q = {q:.3f} (4.1.6(6))")
    return {"q": float(q), "steps": steps}


def vertical_behaviour_factor() -> float:
    """The behaviour factor of the vertical direction: 1.0 always (4.1.6(12))."""
    return 1.0
