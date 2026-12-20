"""Combinations of the actions of a road bridge: the generated envelopes and sums give what the written-out combinations of EN 1990 A2 give."""
import itertools
import random

import pytest

from eurocodepy.ec1.bridge_combos import Action, Alternative, Options, alternative_psi, generate, rules


def evaluate(nodes, cases):
    """(min, max) of every node and of the cases, one scalar effect per case (moving cases: an interval)."""
    value = {k: (v, v) if not isinstance(v, tuple) else v for k, v in cases.items()}
    for n in nodes:
        terms = [(f * value[k][0], f * value[k][1]) for k, f in n.terms.items()]
        terms = [(min(a, b), max(a, b)) for a, b in terms]
        value[n.name] = (min(a for a, _ in terms), max(b for _, b in terms)) if n.type == "Envelope" else (sum(a for a, _ in terms), sum(b for _, b in terms))
    return value


def actions():
    return [
        Action("G", "permanent", [Alternative("g", {"SW": 1.0, "ADL": 1.0})]),
        Action("PAV", "permanent", [Alternative("max", {"PAVMAX": 1.0}), Alternative("min", {"PAVMIN": 1.0})]),
        Action("TR", "traffic", [Alternative("gr1a", {"LM1": 1.0, "BRK": 0.0}, "gr1a"), Alternative("gr1b", {"LM2": 1.0}, "gr1b"), Alternative("gr2", {"FH": 1.0}, "gr2")]),
        Action("W", "wind", [Alternative("w+", {"WP": 1.0}, "wind"), Alternative("w-", {"WN": 1.0}, "wind")]),
        Action("T", "temperature", [Alternative("exp", {"TE": 1.0}), Alternative("con", {"TC": 1.0})]),
    ]


def brute(acts, state, opt, cases):
    """The written-out combinations: every choice of leading action, of the actions present and of an alternative of each, with the permanent actions
    at their factors sup or inf: ``(min, max)`` over all of them."""
    from eurocodepy.ec1 import bridge_combos as bc
    g = bc._data()["gamma"][opt.set]
    perm = [a for a in acts if a.kind == "permanent"]
    var = [a for a in acts if a.kind != "permanent"]
    kinds = lambda sel: {a.kind for a, _ in sel}
    lo, hi = float("inf"), float("-inf")
    wind_reduced = any(alt.tag == "wind_traffic" for a in var if a.kind == "wind" for alt in a.alternatives)

    def val(alt, f):
        return [f * sum(c * (cases[k][i] if isinstance(cases[k], tuple) else cases[k]) for k, c in alt.terms.items()) for i in (0, 1)]

    perm_choices = []
    for a in perm:
        ch = []
        for alt in a.alternatives:
            for f in ((g["permanent_sup"], g["permanent_inf"]) if state == "ULS" else (1.0,)):
                ch.append(val(alt, f))
        perm_choices.append(ch)
    for n in range(len(var) + 1):
        for present in itertools.combinations(var, n):
            for pick in itertools.product(*[a.alternatives for a in present]):
                sel = list(zip(present, pick))
                present_kinds = kinds(sel)
                ok = True
                for a, alt in sel:
                    req, exc = rules(a, alt, wind_reduced, opt)
                    others = present_kinds - {a.kind}
                    ok &= req <= others and not (exc & others)
                if not ok:
                    continue
                for lead in (list(range(n)) if n and state != "SLS-QP" else [None]):
                    parts = []
                    for i, (a, alt) in enumerate(sel):
                        psi = alternative_psi(a, alt, opt)
                        gam = bc.gamma(a.kind, opt)[0] if state == "ULS" else 1.0
                        if i == lead:
                            f = gam * (1.0 if state in ("ULS", "SLS-K") else psi[1])
                        else:
                            f = gam * psi[0 if state in ("ULS", "SLS-K") else 2]
                        parts.append(val(alt, f))
                    for pc in itertools.product(*perm_choices):
                        tot = [0.0, 0.0]
                        for v in [*pc, *parts]:
                            a, b = sorted(v)
                            tot[0] += a
                            tot[1] += b
                        lo, hi = min(lo, tot[0]), max(hi, tot[1])
    return lo, hi


@pytest.mark.parametrize("state", ["ULS", "SLS-K", "SLS-FR", "SLS-QP"])
@pytest.mark.parametrize("seed", range(6))
def test_the_envelopes_give_the_written_out_combinations(state, seed):
    rnd = random.Random(seed)
    acts, opt = actions(), Options()
    cases = {k: rnd.uniform(-10, 10) for k in ("SW", "ADL", "PAVMAX", "PAVMIN", "WP", "WN", "TE", "TC", "FH", "LM2", "BRK")}
    lm1 = sorted((rnd.uniform(-8, 1), rnd.uniform(0, 12)))
    cases["LM1"] = tuple(lm1)
    nodes = generate(acts, (state,), opt)
    value = evaluate(nodes, cases)
    finals = [n.name for n in nodes if n.final]
    lo, hi = min(value[n][0] for n in finals), max(value[n][1] for n in finals)
    want_lo, want_hi = brute(acts, state, opt, cases)
    assert lo == pytest.approx(want_lo) and hi == pytest.approx(want_hi)


def test_a_few_combinations_not_the_product():
    nodes = generate(actions(), ("ULS",))
    finals = [n for n in nodes if n.final]
    assert len(finals) < 20 and all(n.name.startswith("ULS:") for n in finals)
    assert "ULS:G" in {n.name for n in finals}


def test_the_values_of_the_annex_and_the_national_annex():
    traffic = Action("TR", "traffic", [Alternative("a", {"LM1": 1.0}, "gr1a")])
    assert alternative_psi(traffic, traffic.alternatives[0]) == (0.75, 0.75, 0.0)
    g = {"G": Action("G", "permanent", [Alternative("g", {"G": 1.0})])}
    nodes = {n.name: n for n in generate([g["G"], traffic, Action("T", "temperature", [Alternative("t", {"T": 1.0})])], ("ULS",))}
    lead = nodes["ULS:TR"]
    assert lead.terms["LM1"] == pytest.approx(1.35) and lead.terms["ENV:G:d"] == 1.0
    assert nodes["ENV:G:sup:d"].terms == {"G": 1.35} and nodes["ENV:G:inf:d"].terms == {"G": 1.0}
    both = nodes["ULS:T+TR"]                                     # temperature leads: 1.5 T and the traffic at 1.35 x 0.75
    assert both.terms["T"] == pytest.approx(1.5) and both.terms["LM1"] == pytest.approx(1.35 * 0.75)
    equ = {n.name: n for n in generate([g["G"]], ("ULS",), Options(set="EQU"))}
    assert equ["ENV:G:sup:d"].terms == {"G": 1.05} and equ["ENV:G:inf:d"].terms == {"G": 0.95}


def test_what_is_not_combined():
    final = [n for n in generate(actions(), ("ULS",)) if n.final]
    for n in final:
        reach = set(n.terms)
        has = lambda name: any(name in k or k == name for k in reach)
        assert not (has("FH") and (has("WP") or has("ENV:W:w+:psi0") or has("ENV:W:w+:lead")))     # gr2 and the wind
        assert not (has("LM2") and (has("TE") or has("WP")))                                       # gr1b with anything but traffic
        assert not ((has("WP") or has("WN")) and (has("TE") or has("TC")))                         # wind and temperature


def test_the_wind_that_goes_with_the_traffic():
    acts = [Action("G", "permanent", [Alternative("g", {"G": 1.0})]),
            Action("TR", "traffic", [Alternative("a", {"LM1": 1.0}, "gr1a")]),
            Action("W", "wind", [Alternative("full", {"WF": 1.0}, "wind"), Alternative("reduced", {"WR": 1.0}, "wind_traffic")])]
    final = {n.name: n for n in generate(acts, ("ULS",)) if n.final}
    with_traffic = [n for n in final.values() if "LM1" in n.terms and any(k in n.terms for k in ("WF", "WR"))]
    assert with_traffic and all("WR" in n.terms and "WF" not in n.terms for n in with_traffic)
    assert any("WF" in n.terms and "LM1" not in n.terms for n in final.values())
    traffic_lead = final["ULS:TR+W"]
    assert traffic_lead.terms["WR"] == pytest.approx(1.5 * 0.6)         # Portugal: psi0 FWk of the area with traffic (NA-8.1(4))


def test_one_case_in_two_alternatives_is_not_added_to_itself():
    """A maximum and a minimum of one load: the same case at two factors."""
    acts = [Action("PAV", "permanent", [Alternative("max", {"P": 1.0}), Alternative("min", {"P": 0.6})]),
            Action("TR", "traffic", [Alternative("a", {"X": 1.0}, "gr1a"), Alternative("b", {"X": 0.5}, "gr1b")])]
    cases = {"P": 10.0, "X": (-4.0, 6.0)}
    for state in ("ULS", "SLS-K"):
        value = evaluate(generate(acts, (state,)), cases)
        nodes = generate(acts, (state,))
        finals = [n.name for n in nodes if n.final]
        lo, hi = min(value[n][0] for n in finals), max(value[n][1] for n in finals)
        want_lo, want_hi = brute(acts, state, Options(), cases)
        assert lo == pytest.approx(want_lo) and hi == pytest.approx(want_hi)
