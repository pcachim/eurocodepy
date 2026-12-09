"""The factors phi of EN 1998-1 Table 4.2."""
from eurocodepy import dbase
from eurocodepy.ec8 import phi_factors


def test_recommended_values():
    assert phi_factors() == {"roof": 1.0, "correlated": 0.8, "independent": 0.5, "storage": 1.0}
    assert phi_factors("pt") == phi_factors("EU") == phi_factors("unknown")


def test_an_annex_gives_its_own(monkeypatch):
    monkeypatch.setitem(dbase.SeismicLoads["Locale"], "XX", {"phi": {"correlated": 1.0, "independent": 1.0}})
    assert phi_factors("xx") == {"roof": 1.0, "correlated": 1.0, "independent": 1.0, "storage": 1.0}
    assert phi_factors("EU")["correlated"] == 0.8
