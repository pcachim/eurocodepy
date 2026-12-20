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
                        gam = bc.gamma(a.kind, opt, alt.tag)[0] if state == "ULS" else 1.0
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


def footbridge_actions():
    return [
        Action("G", "permanent", [Alternative("g", {"SW": 1.0})]),
        Action("TR", "traffic", [Alternative("gr1", {"QFK": 1.0, "QFL": 1.0}, "gr1"), Alternative("qfwk", {"QW": 1.0}, "qfwk"), Alternative("gr2", {"QS": 1.0}, "gr2")]),
        Action("W", "wind", [Alternative("w+", {"WP": 1.0}, "wind"), Alternative("w-", {"WN": 1.0}, "wind")]),
        Action("T", "temperature", [Alternative("exp", {"TE": 1.0}), Alternative("con", {"TC": 1.0})]),
    ]


@pytest.mark.parametrize("state", ["ULS", "SLS-K", "SLS-FR", "SLS-QP"])
@pytest.mark.parametrize("seed", range(4))
def test_a_footbridge_gives_the_written_out_combinations(state, seed):
    rnd = random.Random(seed)
    acts, opt = footbridge_actions(), Options(profile="footbridge")
    cases = {k: rnd.uniform(-10, 10) for k in ("SW", "WP", "WN", "TE", "TC", "QFL", "QW", "QS")}
    cases["QFK"] = tuple(sorted((rnd.uniform(-8, 1), rnd.uniform(0, 12))))
    nodes = generate(acts, (state,), opt)
    value = evaluate(nodes, cases)
    finals = [n.name for n in nodes if n.final]
    want_lo, want_hi = brute(acts, state, opt, cases)
    assert min(value[n][0] for n in finals) == pytest.approx(want_lo) and max(value[n][1] for n in finals) == pytest.approx(want_hi)


def test_the_values_and_rules_of_a_footbridge():
    """Table A2.2: gr1 0.4/0.4/0, Qfwk 0, gr2 0, wind 0.3/0.2/0, temperature 0.6/0.6/0.5; A2.2.3(1): Qfwk only with traffic."""
    opt = Options(profile="footbridge")
    acts = footbridge_actions()
    tr, w, t = acts[1], acts[2], acts[3]
    assert alternative_psi(tr, tr.alternatives[0], opt) == (0.4, 0.4, 0.0) and alternative_psi(tr, tr.alternatives[1], opt) == (0.0, 0.0, 0.0)
    assert alternative_psi(w, w.alternatives[0], opt) == (0.3, 0.2, 0.0) and alternative_psi(t, t.alternatives[0], opt) == (0.6, 0.6, 0.5)
    nodes = {n.name: n for n in generate(acts, ("ULS",), opt)}
    both = nodes["ULS:W+TR"]                                     # the wind leads at 1.5, gr1 accompanies at 1.35 x 0.4
    factors = sorted(round(f, 9) for f in both.terms.values())
    assert 1.5 in factors and round(1.35 * 0.4, 9) in factors
    with pytest.raises(ValueError):
        alternative_psi(tr, Alternative("x", {"A": 1.0}, "gr1a"), opt)
    for n in (n for n in nodes.values() if n.final):
        assert not (any("QW" in k for k in n.terms) and any(k.startswith("ENV:W") for k in n.terms))      # Qfwk and the wind


def rail_actions():
    return [
        Action("G", "permanent", [Alternative("g", {"SW": 1.0})]),
        Action("TR", "traffic", [Alternative("gr11", {"V": 1.0, "L": 1.0}, "gr11"), Alternative("gr13", {"V": 1.0, "L": 1.0}, "gr13"),
                                 Alternative("gr16", {"S": 1.0, "L": 1.0}, "gr16"), Alternative("gr21", {"V2": 1.0, "L2": 1.0}, "gr21")]),
        Action("W", "wind", [Alternative("w+", {"WP": 1.0}, "wind"), Alternative("w-", {"WN": 1.0}, "wind")]),
        Action("T", "temperature", [Alternative("exp", {"TE": 1.0}), Alternative("con", {"TC": 1.0})]),
    ]


@pytest.mark.parametrize("state", ["ULS", "SLS-K", "SLS-FR", "SLS-QP"])
@pytest.mark.parametrize("seed", range(4))
def test_a_railway_bridge_gives_the_written_out_combinations(state, seed):
    rnd = random.Random(seed)
    acts, opt = rail_actions(), Options(profile="rail")
    cases = {k: rnd.uniform(-10, 10) for k in ("SW", "WP", "WN", "TE", "TC", "L", "S", "L2")}
    cases["V"] = tuple(sorted((rnd.uniform(-8, 1), rnd.uniform(0, 12))))
    cases["V2"] = tuple(sorted((rnd.uniform(-8, 1), rnd.uniform(0, 12))))
    nodes = generate(acts, (state,), opt)
    value = evaluate(nodes, cases)
    finals = [n.name for n in nodes if n.final]
    want_lo, want_hi = brute(acts, state, opt, cases)
    assert min(value[n][0] for n in finals) == pytest.approx(want_lo) and max(value[n][1] for n in finals) == pytest.approx(want_hi)


def test_the_values_and_rules_of_a_railway_bridge():
    """Table NA-A2.3: gr11 0.8/0.8/0, gr21 0.8/0.7/0, wind 0.75/0.5/0; Tables NA-A2.4: 1.45, and 1.20 for gr16 and gr17 in STR; A2.2.4(3): no wind with gr13, gr16, gr21..."""
    from eurocodepy.ec1.bridge_combos import gamma
    opt = Options(profile="rail")
    acts = rail_actions()
    tr, w = acts[1], acts[2]
    assert alternative_psi(tr, tr.alternatives[0], opt) == (0.8, 0.8, 0.0) and alternative_psi(tr, tr.alternatives[3], opt) == (0.8, 0.7, 0.0)
    assert alternative_psi(w, w.alternatives[0], opt) == (0.75, 0.5, 0.0)
    assert gamma("traffic", opt, "gr11") == (1.45, 0.0) and gamma("traffic", opt, "gr16") == (1.2, 0.0)
    assert gamma("traffic", Options(profile="rail", set="GEO"), "gr11")[0] == 1.25 and gamma("traffic", Options(profile="rail", set="EQU"), "gr16")[0] == 1.45
    assert gamma("temperature", opt) == (1.5, 0.0)
    nodes = {n.name: n for n in generate(acts, ("ULS",), opt)}
    lead = nodes["ULS:TR"]
    factors = sorted(round(v, 9) for k, v in lead.terms.items() if k != "ENV:G:d")
    assert factors == [round(1.45, 9)]                                              # the envelope of the groups at gamma 1.45 ...
    env = nodes[next(k for k in lead.terms if k.startswith("ENV:TR"))]
    assert env.terms["ENV:TR:gr16"] == pytest.approx(1.2 / 1.45) and env.terms["ENV:TR:gr11"] == 1.0                              # ... and gr16 at 1.20 / 1.45
    assert any("ENV:W" in "".join(n.terms) and "ENV:T" in "".join(n.terms) for n in nodes.values() if n.final)     # the wind and the temperature together


def accident_actions():
    return [
        Action("G", "permanent", [Alternative("g", {"SW": 1.0, "ADL": 1.0})]),
        Action("TR", "traffic", [Alternative("gr1a", {"LM1": 1.0}, "gr1a")]),
        Action("W", "wind", [Alternative("w+", {"WP": 1.0}, "wind")]),
        Action("T", "temperature", [Alternative("exp", {"TE": 1.0}), Alternative("con", {"TC": 1.0})]),
        Action("IMPACT", "accidental", [Alternative("x", {"AX": 1.0}), Alternative("y", {"AY": 1.0})]),
        Action("VEH", "accidental", [Alternative("veh", {"AV": 1.0}, "alone")]),
        Action("EQ", "seismic", [Alternative("ex", {"EX": 1.0}), Alternative("ey", {"EY": 1.0})]),
    ]


@pytest.mark.parametrize("seed", range(6))
def test_the_accidental_and_the_seismic_combinations(seed):
    """EN 1990 Table NA-A2.5: G + Ad + psi1 Q1 + psi2 Qi (no wind), and G + AEd + psi2 Qi, every gamma 1."""
    rnd = random.Random(seed)
    cases = {k: rnd.uniform(-10, 10) for k in ("SW", "ADL", "WP", "TE", "TC", "AX", "AY", "AV", "EX", "EY")}
    cases["LM1"] = tuple(sorted((rnd.uniform(-8, 1), rnd.uniform(0, 12))))
    nodes = generate(accident_actions(), ("ULS-A", "ULS-E"), Options())
    value = evaluate(nodes, cases)
    g = cases["SW"] + cases["ADL"]
    lm_lo, lm_hi = cases["LM1"]
    temps = [cases["TE"], cases["TC"]]

    def finals(state):
        return [n.name for n in nodes if n.final and n.name.startswith(state)]

    # accidental: Ad in {AX, AY}; variables: traffic (psi1 0.75 / psi2 0), temperature (0.6 / 0.5)
    lo, hi = float("inf"), float("-inf")
    for ad in (cases["AX"], cases["AY"]):
        for traffic in (None, "lead"):
            for temp in (None, "lead", "other"):
                if traffic is None and temp is None:
                    parts = [(0, 0)]
                elif traffic == "lead" and temp in (None, "other"):
                    parts = [(0.75 * lm_lo, 0.75 * lm_hi)] + ([(min(0.5 * t for t in temps), max(0.5 * t for t in temps))] if temp else [])
                elif traffic is None and temp == "lead":
                    parts = [(min(0.6 * t for t in temps), max(0.6 * t for t in temps))]
                else:
                    continue
                lo = min(lo, g + ad + sum(a for a, _ in parts))
                hi = max(hi, g + ad + sum(b for _, b in parts))
    normal = [n for n in finals("ULS-A:") if "VEH" not in n]
    assert min(value[n][0] for n in normal) == pytest.approx(lo) and max(value[n][1] for n in normal) == pytest.approx(hi)
    assert not any("W" == p for n in finals("ULS-A:") for p in n.split(":")[1].split("+"))                      # no wind (A2.2.5(1))
    alone = [n for n in finals("ULS-A:") if "VEH" in n]
    assert alone == ["ULS-A:VEH"] and value["ULS-A:VEH"] == (pytest.approx(g + cases["AV"]),) * 2
    # seismic: G + E + 0.5 T; traffic and wind have psi2 = 0
    seis = finals("ULS-E:")
    assert all("TR" not in n and "W" not in n.split(":")[1].split("+") for n in seis) and "ULS-E:EQ" in seis and "ULS-E:EQ+T" in seis
    want_lo = g + min(cases["EX"], cases["EY"]) + min(0, 0.5 * min(temps))
    want_hi = g + max(cases["EX"], cases["EY"]) + max(0, 0.5 * max(temps))
    assert min(value[n][0] for n in seis) == pytest.approx(want_lo) and max(value[n][1] for n in seis) == pytest.approx(want_hi)
    assert value["ULS-E:EQ"][0] == pytest.approx(g + min(cases["EX"], cases["EY"]))


def test_the_factors_of_the_accidental_and_seismic_combinations_are_unity():
    nodes = {n.name: n for n in generate(accident_actions(), ("ULS-A", "ULS-E"), Options())}
    a = nodes["ULS-A:IMPACT+TR"]
    assert a.terms["LM1"] == pytest.approx(0.75)                                        # the main variable action at psi1
    assert all(abs(f) <= 1.0 + 1e-9 for n in nodes.values() if n.final for f in n.terms.values())               # no gamma above 1 here
    env = nodes[next(k for k in nodes["ULS-E:EQ+T"].terms if k.startswith("ENV:T"))]
    assert env.terms == {"TE": 0.5, "TC": 0.5}                                                           # psi2 of the temperature
