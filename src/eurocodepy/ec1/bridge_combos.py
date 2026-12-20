# Copyright (c) 2024 Paulo Cachim
# SPDX-License-Identifier: MIT
"""Combinations of the actions of a road bridge, EN 1990 annex A2 (persistent and transient situations).

An *action* is a set of exclusive *alternatives*: a traffic action is gr1a, gr1b, gr2... (one at a time), a permanent action may have a maximum and a
minimum, a thermal action its expansion, contraction and gradients. An alternative is a sum of cases, ``{case: factor}``. Alternatives of one action are
never added; different actions are, except where the rules of A2.2.2 forbid it.

The result does not expand the product of the alternatives. Each action with several alternatives becomes one **envelope** (``Node`` of type
``"Envelope"``), and each combination is a sum of permanent envelopes, the leading action and the others at their psi: the envelope in a sum of the engine
(the minimum of the sum is the sum of the minima, and so for the maximum). The terms are the ids of the cases given, or those of earlier nodes.

Values: ``data/bridge_factors.json`` (Tables A2.1 and A2.4 and the Portuguese National Annex). Not made: rail bridges and footbridges, accidental,
seismic and execution situations, and the infrequent combination (not allowed in Portugal).
"""
from __future__ import annotations

import itertools
import json
from dataclasses import dataclass
from importlib import resources

VARIABLE = ("traffic", "wind", "temperature")        # the variable actions of the road profile
PERMANENT = ("permanent", "settlement")              # settlement: permanent, but with no favourable value (absent where it helps)
SETS = ("STR", "EQU", "GEO")
LIMIT_STATES = ("ULS", "SLS-K", "SLS-FR", "SLS-QP")


@dataclass(eq=False)
class Alternative:
    """One way an action may act: a sum of cases. ``tag``: for traffic gr1a, gr1b, gr2, gr3, gr4 or gr5; for wind ``"wind"`` or ``"wind_traffic"`` (the
    reduced F*W that goes with traffic). ``psi``: (psi0, psi1, psi2) in place of those of the annex."""

    name: str
    terms: dict
    tag: str = ""
    psi: tuple | None = None


@dataclass(eq=False)
class Action:
    """``kind``: ``permanent``, ``settlement``, ``traffic``, ``wind`` or ``temperature``."""

    name: str
    kind: str
    alternatives: list


@dataclass
class Node:
    """A combination to make: ``type`` ``LinearSum`` or ``Envelope``; ``terms`` ``{case or earlier node: factor}``; ``final`` the combinations to design."""

    name: str
    type: str
    terms: dict
    final: bool = False
    state: str = ""


@dataclass
class Options:
    set: str = "STR"                      # EQU (A), STR (B), GEO (C) of Tables A2.4
    wind_with_temperature: bool = False   # A2.2.2(6): not needed together
    snow_with_traffic: bool = False
    thermal_psi0: float | None = None     # None: 0.6 (it may be 0 for EQU, STR and GEO, A2.1 note 4)
    nonlinear: bool = False               # settlements: 1.35 in place of 1.20


def _data() -> dict:
    return json.loads(resources.files("eurocodepy").joinpath("data/bridge_factors.json").read_text(encoding="utf-8"))["road"]


def alternative_psi(action: Action, alt: Alternative, options: Options | None = None) -> tuple:
    """(psi0, psi1, psi2) of an alternative: its own, or the annex's."""
    if alt.psi is not None:
        return tuple(float(p) for p in alt.psi)
    table = _data()["psi"]
    if action.kind == "traffic":
        row = table["traffic"].get(alt.tag)
        if row is None:
            raise ValueError(f"traffic action '{action.name}', alternative '{alt.name}': the group '{alt.tag}' is not gr1a, gr1b, gr2, gr3, gr4 or gr5")
    elif action.kind == "wind":
        row = table["wind_traffic" if alt.tag == "wind_traffic" else "wind"]
    elif action.kind == "temperature":
        row = table["temperature"]
        if options is not None and options.thermal_psi0 is not None:
            return (float(options.thermal_psi0), row["psi1"], row["psi2"])
    else:
        raise ValueError(f"action '{action.name}' ({action.kind}) has no psi: give it in its alternatives")
    return (row["psi0"], row["psi1"], row["psi2"])


def gamma(kind: str, options: Options) -> tuple:
    """(unfavourable, favourable) of a variable action or a settlement; a variable action has 0 where favourable."""
    g = _data()["gamma"][options.set]
    if kind == "traffic":
        return g["traffic"], 0.0
    if kind == "settlement":
        return (g["settlement_nonlinear"] if options.nonlinear and "settlement_nonlinear" in g else g["settlement"]), 0.0
    return g["other"], 0.0


def rules(action: Action, alt: Alternative, wind_reduced: bool, options: Options) -> tuple[set, set]:
    """(requires, excludes): the kinds of action that must, or must not, act with this alternative (A2.2.2(2) to (6))."""
    requires, excludes = set(), set()
    if action.kind == "traffic":
        if alt.tag == "gr1b":
            excludes |= {"wind", "temperature"}
        if alt.tag in ("gr2", "gr3", "gr4"):
            excludes |= {"wind"}
    elif action.kind == "wind":
        if alt.tag == "wind_traffic":
            requires.add("traffic")
        elif wind_reduced:
            excludes.add("traffic")
        if not options.wind_with_temperature:
            excludes.add("temperature")
    elif action.kind == "temperature":
        if not options.wind_with_temperature:
            excludes.add("wind")
    return requires, excludes


class _Builder:
    def __init__(self, actions: list, options: Options):
        self.options = options
        self.permanent = [a for a in actions if a.kind in PERMANENT]
        self.variable = [a for a in actions if a.kind not in PERMANENT]
        for a in actions:
            if a.kind not in PERMANENT + VARIABLE:
                raise ValueError(f"action '{a.name}': the kind '{a.kind}' is not permanent, settlement, traffic, wind or temperature")
            if not a.alternatives:
                raise ValueError(f"action '{a.name}' has no alternative")
            for alt in a.alternatives:
                if not alt.terms:
                    raise ValueError(f"action '{a.name}', alternative '{alt.name}' has no case")
        self.wind_reduced = any(alt.tag == "wind_traffic" for a in self.variable if a.kind == "wind" for alt in a.alternatives)
        self.nodes: dict = {}
        self.finals: list = []
        self.seen_terms: list = []
        self.notes: list = []

    def node(self, name: str, type_: str, terms: dict, final: bool = False, state: str = "") -> str:
        if name not in self.nodes:
            self.nodes[name] = Node(name, type_, {k: round(v, 9) for k, v in terms.items()}, final, state)
        return name

    # ---- alternatives -------------------------------------------------------------------------------------------------------------------

    def alt_member(self, action: Action, alt: Alternative, scale: float) -> tuple[str, float]:
        """(the term, its factor) that stands for the alternative times ``scale``: the case itself, or a sum of its cases."""
        if len(alt.terms) == 1:
            (case, f), = alt.terms.items()
            return case, scale * f
        name = self.node(f"ENV:{action.name}:{alt.name}", "LinearSum", dict(alt.terms))
        return name, scale

    def envelope(self, action: Action, alts: list, scales: list, tag: str) -> tuple[str, float]:
        """The envelope of the alternatives, each at its scale: ``(term, 1)``; one alternative alone is its own term."""
        members = {}
        for alt, s in zip(alts, scales):
            term, f = self.alt_member(action, alt, s)
            if term in members:                      # another alternative has the same case (a maximum and a minimum of one load): a sum of its own
                term, f = self.node(f"ENV:{action.name}:{alt.name}", "LinearSum", dict(alt.terms)), s
            if abs(f) > 1e-9:
                members[term] = f
        if not members:
            return "", 0.0
        if len(members) == 1:
            (term, f), = members.items()
            return term, f
        return self.node(f"ENV:{action.name}:{'+'.join(a.name for a in alts)}:{tag}", "Envelope", members), 1.0

    # ---- the permanent actions ------------------------------------------------------------------------------------------------------------

    def permanent_terms(self, uls: bool) -> dict:
        """The terms of the permanent actions (the others of an optional one apart): each the envelope of its factors, sup and inf, in the ULS."""
        g = _data()["gamma"][self.options.set]
        out = {}
        for action in self.permanent:
            if action.kind != "permanent":
                continue
            term, f = self._permanent_envelope(action, g["permanent_sup"], g["permanent_inf"], "d") if uls else self._permanent_envelope(action, 1.0, 1.0, "k")
            if term:
                out[term] = out.get(term, 0.0) + f
        return out

    def _permanent_envelope(self, action: Action, sup: float, inf: float, tag: str) -> tuple[str, float]:
        parts = []
        for alt in action.alternatives:
            for label, factor in (("sup", sup), ("inf", inf)):
                if tag == "k" and label == "inf":
                    continue
                parts.append((alt, label, factor))
        if len(parts) == 1 or (len(parts) == 2 and sup == inf and len(action.alternatives) == 1):
            alt = action.alternatives[0]
            return self.alt_member(action, alt, parts[0][2])
        members = {}
        for alt, label, factor in parts:
            if tag == "d" and label == "inf" and sup == inf:
                continue
            name = f"ENV:{action.name}:{alt.name}:{label}:{tag}" if len(action.alternatives) > 1 else f"ENV:{action.name}:{label}:{tag}"
            node = self.node(name, "LinearSum", {k: factor * v for k, v in alt.terms.items()})
            members[node] = 1.0
        if len(members) == 1:
            return next(iter(members)), 1.0
        return self.node(f"ENV:{action.name}:{tag}", "Envelope", members), 1.0

    # ---- the variable actions ----------------------------------------------------------------------------------------------------------------

    def allowed(self, present: list) -> dict | None:
        """``{action: [alternatives]}`` that may act together, or None if one of ``present`` has none left."""
        left = {a.name: list(a.alternatives) for a in present}
        by_name = {a.name: a for a in present}
        changed = True
        while changed:
            changed = False
            kinds = {by_name[n].kind for n, alts in left.items() if alts}
            for n, alts in left.items():
                keep = []
                for alt in alts:
                    requires, excludes = rules(by_name[n], alt, self.wind_reduced, self.options)
                    others = {by_name[m].kind for m, other in left.items() if m != n and other}
                    if requires <= others and not (excludes & others):
                        keep.append(alt)
                if len(keep) != len(alts):
                    left[n], changed = keep, True
        return None if any(not alts for alts in left.values()) else {n: alts for n, alts in left.items()}

    def combos(self, state: str) -> None:
        uls = state == "ULS"
        optional = [a for a in self.permanent if a.kind == "settlement"]
        perm = self.permanent_terms(uls)
        for take in itertools.chain.from_iterable(itertools.combinations(optional, n) for n in range(len(optional) + 1)):
            base = dict(perm)
            for action in take:
                g = gamma("settlement", self.options)[0] if uls else 1.0
                term, f = self.envelope(action, action.alternatives, [g] * len(action.alternatives), "d" if uls else "k")
                base[term] = base.get(term, 0.0) + f
            names = [a.name for a in take]
            for n in range(len(self.variable) + 1):
                for present in itertools.combinations(self.variable, n):
                    ok = self.allowed(list(present))
                    if ok is None:
                        continue
                    leads = list(present) if (n and state != "SLS-QP") else [None]
                    for lead in leads:
                        self.finish(state, base, names, present, ok, lead)

    def finish(self, state: str, base: dict, optional: list, present, ok: dict, lead) -> None:
        terms = dict(base)
        used, lead_name = [], ""
        for action in present:
            alts = ok[action.name]
            psis = [alternative_psi(action, a, self.options) for a in alts]
            g = gamma(action.kind, self.options)[0] if state == "ULS" else 1.0
            if action is lead:
                col = None
            else:
                col = {"ULS": 0, "SLS-K": 0, "SLS-FR": 2, "SLS-QP": 2}[state]
            if action is lead:
                scales = [1.0 if state in ("ULS", "SLS-K") else psi[1] for psi in psis]
                tag = "lead" if state in ("ULS", "SLS-K") else "psi1"
            else:
                scales = [psi[col] for psi in psis]
                tag = f"psi{col}"
            term, f = self.envelope(action, alts, scales, tag)
            if not term:
                continue
            terms[term] = terms.get(term, 0.0) + g * f
            if action is lead:
                lead_name = action.name
            else:
                used.append(action.name)
        label = "+".join(optional + ([lead_name] if lead_name else []) + used) or "G"
        name = f"{state}:{label}"
        key = (state, *sorted((k, round(v, 6)) for k, v in terms.items()))
        if key in self.seen_terms:
            return
        self.seen_terms.append(key)
        self.finals.append(self.node(name, "LinearSum", terms, True, state))


def generate(actions: list, states=("ULS",), options: Options | None = None) -> list[Node]:
    """The nodes of the combinations of ``actions`` (a list of :class:`Action`) for ``states`` (``ULS``, ``SLS-K``, ``SLS-FR``, ``SLS-QP``), in the order
    they are to be made: the envelopes and sums a combination takes first, then the combinations (``final`` True). A traffic action leads or accompanies;
    a permanent action is the envelope of its unfavourable and favourable values; the rules of A2.2.2 (``rules``) decide what is not combined."""
    options = options or Options()
    if options.set not in SETS:
        raise ValueError(f"the set of partial factors is {', '.join(SETS)}, not {options.set!r}")
    for s in states:
        if s not in LIMIT_STATES:
            raise ValueError(f"unknown limit state {s!r}: {', '.join(LIMIT_STATES)}")
    b = _Builder(actions, options)
    for s in states:
        b.combos(s)
    order = [n for n in b.nodes.values() if not n.final] + [n for n in b.nodes.values() if n.final]
    return order
