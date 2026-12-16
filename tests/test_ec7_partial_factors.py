"""Partial factors of EN 1997-1 and of the Portuguese annex."""
import pytest

from eurocodepy.ec7 import design_factors, partial_factors


def test_recommended_persistent_combinations():
    one, two = design_factors()
    assert (one["name"], one["actions"]["g_unf"], one["actions"]["q_unf"], one["materials"]["phi"]) == ("DA1-1", 1.35, 1.5, 1.0)
    assert (two["actions"]["q_unf"], two["materials"]["phi"], two["materials"]["cu"]) == (1.3, 1.25, 1.4)
    assert two["resistances"]["pile_bored"]["total"] == 1.5 and two["resistances"]["spread"]["bearing"] == 1.0
    assert design_factors(approach="DA2")[0]["resistances"]["retaining"]["earth"] == 1.4
    assert design_factors("EQU")[0]["actions"] == {"g_unf": 1.1, "g_fav": 0.9, "q_unf": 1.5, "q_fav": 0.0}


def test_portugal_allows_only_approach_1():
    assert [c["name"] for c in design_factors(annex="PT")] == ["DA1-1", "DA1-2"]
    assert design_factors(annex="PT") == design_factors(annex="EU")          # persistent values are those recommended
    with pytest.raises(ValueError, match="DA1"):
        design_factors(annex="PT", approach="DA2")


@pytest.mark.parametrize("situation", ["accidental", "seismic"])
def test_portuguese_accidental_values_serve_the_earthquake(situation):
    str_, equ = (design_factors(limit, situation, annex="PT")[0] for limit in ("STR/GEO", "EQU"))
    assert set(str_["actions"].values()) == {0.0, 1.0}
    assert (str_["materials"]["phi"], str_["materials"]["c"], str_["materials"]["cu"]) == (1.1, 1.1, 1.15)
    assert (equ["materials"]["phi"], equ["materials"]["cu"]) == (1.25, 1.4)
    assert str_["resistances"]["pile_driven"]["base"] == 1.15 and str_["resistances"]["spread"]["sliding"] == 1.0
    assert design_factors("UPL", situation, annex="PT")[0]["resistances"]["upl"]["anchor"] == 1.2
    assert str_["materials"].get("tau_cy") == (1.1 if situation == "seismic" else None)


def test_recommended_earthquake_and_accident():
    assert design_factors(situation="seismic")[0]["materials"]["phi"] == 1.25
    assert design_factors(situation="accidental")[0]["materials"]["phi"] == 1.0


def test_correlation_and_model_factors():
    eu, pt = partial_factors(), partial_factors("PT")
    assert eu["correlation"]["static_tests"]["xi1"] == [1.4, 1.3, 1.2, 1.1, 1.0]
    assert pt["correlation"]["static_tests"]["xi1"] == [1.4, 1.35, 1.33, 1.31, 1.3]
    assert pt["correlation"]["static_tests"]["xi2"] == eu["correlation"]["static_tests"]["xi2"]
    assert pt["model_factors"] == {"pile_ground_parameters": 1.5, "uplift_seepage": 1.1}
    assert eu["slope_serviceability"] is None and pt["slope_serviceability"]["phi"] == 1.5


def test_the_database_is_not_changed_by_the_caller():
    partial_factors("PT")["materials"]["ACC_STR"]["phi"] = 9.0
    assert partial_factors("PT")["materials"]["ACC_STR"]["phi"] == 1.1
