"""EN 1991-1-7 and EN 1991-1-6: the values of the standards for the accidental actions and the actions during execution of a bridge."""
import pytest

from eurocodepy.ec1 import bridge_accident as A
from eurocodepy.ec1.bridge_combos import Action, Alternative, Options, generate


def test_the_impact_of_a_vehicle_on_a_pier_and_on_the_deck():
    assert A.pier_impact("motorway") == (1000, 500) and A.pier_impact("urban") == (500, 250) and A.pier_impact("car_park_lorries") == (150, 75)
    assert A.deck_impact("motorway") == (500, 1.0)
    assert A.deck_impact("rural", 5.0) == (375, 1.0) and A.deck_impact("rural", 6.0) == (375, 0.0) and A.deck_impact("rural", 7.0)[1] == 0.0
    assert A.deck_impact("urban", 5.4)[1] == pytest.approx(0.6) and A.deck_impact("urban", 4.0)[1] == 1.0
    with pytest.raises(ValueError):
        A.pier_impact("sidewalk")


def test_the_ship_impact():
    s = A.ship_impact("inland", "III", dynamic=False)
    assert (s["fdx"], s["fdy"], s["fr"]) == (4000, 2000, pytest.approx(0.4 * 2000))
    d = A.ship_impact("inland", "IV")
    assert d["fdx"] == pytest.approx(5000 * 1.3) and d["fdy"] == pytest.approx(2500 * 1.7) and d["fr"] == pytest.approx(0.4 * 2500 * 1.7)
    assert A.ship_impact("sea", "medium", harbour=True, dynamic=False)["fdx"] == 40000
    with pytest.raises(ValueError):
        A.ship_impact("sea", "VII")


def test_the_construction_values():
    assert A.execution_loads() == {"qca": 1.0, "qcb": 0.2, "fcb": 100.0, "qcc": 0.5}
    assert [A.return_period(d) for d in (2, 3, 30, 200, 400)] == [2, 2, 5, 10, 50]
    assert A.snow_during_execution(2.0, daily_removal=True) == pytest.approx(0.6) and A.snow_during_execution(2.0, equ=True) == pytest.approx(1.5)
    f = A.launching_friction(1000.0)
    assert f == {"min": 0.0, "max": pytest.approx(40.0), "least": pytest.approx(100.0)}


def test_the_construction_loads_in_the_combinations():
    """Qc: gamma 1.5 (other variable action), psi0 = psi2 = 1.0, no psi1: not in a frequent combination."""
    acts = [Action("G", "permanent", [Alternative("g", {"G": 1.0})]), Action("QC", "construction", [Alternative("qc", {"QC": 1.0})]),
            Action("TR", "traffic", [Alternative("lm", {"LM": 1.0}, "gr1a")])]
    nodes = {n.name: n for n in generate(acts, ("ULS", "SLS-K", "SLS-FR", "SLS-QP", "ULS-A"), Options())}
    assert nodes["ULS:QC"].terms["QC"] == pytest.approx(1.5) and nodes["ULS:QC+TR"].terms["LM"] == pytest.approx(1.35 * 0.75)   # lead Qc 1.5, traffic at psi0 0.75
    assert nodes["ULS:TR+QC"].terms["QC"] == pytest.approx(1.5) and nodes["ULS:TR+QC"].terms["LM"] == pytest.approx(1.35)          # (Qc at gamma 1.5: psi0 = 1.0)
    assert "SLS-FR:QC" not in nodes                                                  # no psi1: not the leading action of a frequent combination
    assert nodes["SLS-FR:TR+QC"].terms["QC"] == pytest.approx(1.0) and nodes["SLS-QP:QC"].terms["QC"] == pytest.approx(1.0)       # psi2 = 1.0
