"""The spectra and the ground snow are read from the data of the annexes: a new annex brings its own codes."""
import pytest

import eurocodepy as ec
from eurocodepy.ec1.snow import ground_snow_load
from eurocodepy.ec8 import (
    get_spectrum_parameters,
    get_vertical_spectrum_parameters,
    reference_acceleration,
    seismic_codes,
    soil_parameters,
)

YY = {
    "country": "yy",
    "name": "Testland",
    "loads": {
        "seismic": {
            "Types": ["YY1"],
            "ImportanceClass": {"i": {}, "ii": {}, "iii": {}, "iv": {}},
            "SoilType": {"A": {}, "B": {}},
            "ImportanceCoef": {"YY1": {"i": 0.8, "ii": 1.0, "iii": 1.2, "iv": 1.4}},
            "a_gR": {"YY1": {"Z1": 1.5, "Z2": 3.0}},
            "Spectrum": {"YY1": {
                "A": {"S_max": 1.0, "S_min": 1.0, "a_g1": 1.0, "a_g2": 4.0, "T_B": 0.15, "T_C": 0.4, "T_D": 2.0},
                "B": {"S_max": 1.4, "S_min": 1.2, "a_g1": 1.0, "a_g2": 4.0, "T_B": 0.15, "T_C": 0.5, "T_D": 2.0}}},
            "avg_ahg": {"YY1": 0.9},
            "VerticalSpectrum": {"YY1": {"T_B": 0.05, "T_C": 0.15, "T_D": 1.0}},
            "Codes": {"YY-1": {"type": "YY1", "name": "Testland NA", "vertical": "Table NA.4"}},
        },
        "snow": {"ground": {"form": "zone_altitude", "Cz": {"Z1": 0.4}, "A0": 400.0}},
    },
}


@pytest.fixture
def yy():
    code = ec.register_annex(YY)
    yield code
    ec.unregister_annex(code)


def test_the_codes_are_those_of_the_annexes_the_recommended_first():
    codes = seismic_codes()
    assert list(codes)[:2] == ["CEN-1", "CEN-2"]
    assert {"PT-1", "PT-2", "PT-A"} <= set(codes)
    assert codes["PT-1"]["locale"] == "PT" and codes["PT-1"]["type"] == "PT1"
    assert codes["PT-1"]["zones"] == ("1_1", "1_2", "1_3", "1_4", "1_5", "1_6")
    assert codes["PT-2"]["zones"] == ("2.1", "2.2", "2.3", "2.4", "2.5")
    assert codes["CEN-1"]["zones"][0] == ".1g" and "NA-3.4" in codes["PT-A"]["vertical"]


def test_the_portuguese_values_and_the_rule_of_s():
    s, ag, tb, tc, td = get_spectrum_parameters("PT-1", "iii", "B", "1.3")
    assert ag == pytest.approx(1.5 * 1.45) and (tb, tc, td) == (0.1, 0.6, 2.0)
    assert s == pytest.approx(1.35 - 0.35 * (ag - 1.0) / 3.0)
    assert reference_acceleration("PT-2", "2.3") == 1.7 == reference_acceleration("PT-2", "2_3")
    assert soil_parameters("PT-1", "d")["S_max"] == 2.0


def test_type_2_ground_d_is_1_8_as_table_3_3():
    assert soil_parameters("CEN-2", "D")["S_max"] == 1.8
    assert get_spectrum_parameters("CEN-2", "ii", "D", ".5g")[0] == pytest.approx(1.8)


def test_a_new_annex_brings_its_spectra(yy):
    assert seismic_codes()["YY-1"]["zones"] == ("Z1", "Z2")
    s, ag, *_ = get_spectrum_parameters("YY-1", "iii", "B", "Z1")
    assert ag == pytest.approx(1.8) and s == pytest.approx(1.4 - 0.2 * 0.8 / 3.0)
    avg, tb, tc, td = get_vertical_spectrum_parameters("YY-1", "ii", "Z2")
    assert avg == pytest.approx(2.7) and (tb, tc, td) == (0.05, 0.15, 1.0)
    assert ground_snow_load("z1", 400.0, "YY") == pytest.approx(0.8)


def test_unknown_codes_and_zones_are_refused():
    with pytest.raises(ValueError, match="Unknown spectrum code"):
        get_spectrum_parameters("XX-9", "ii", "A", "1")
    with pytest.raises(ValueError, match="Zone"):
        reference_acceleration("PT-1", "9_9")


def test_the_ground_snow_of_the_portuguese_annex():
    assert ground_snow_load("Z1", 0.0) == pytest.approx(0.3)
    assert ground_snow_load("Z2", 1000.0) == pytest.approx(0.2 * 5.0)
    with pytest.raises(KeyError):
        ground_snow_load("Z9", 0.0)
    with pytest.raises(KeyError, match="no ground snow"):
        ground_snow_load("Z1", 0.0, "EU")


def test_beta_and_the_wind_factors_of_an_annex(yy):
    from eurocodepy.ec1.wind import c_r, k_r, wind_parameters
    from eurocodepy.ec8 import lower_bound_factor
    assert lower_bound_factor("PT-1") == 0.2 == lower_bound_factor("CEN-2")
    assert lower_bound_factor("YY-1") == 0.2                    # an annex that gives none: the recommended one
    pt = wind_parameters("PT")
    assert (pt["c_dir"], pt["c_season"]) == (1.0, 1.0) and set(pt["base_velocity"]) == {"ZonaA", "ZonaB"}
    assert wind_parameters("YY")["base_velocity"] == wind_parameters("EU")["base_velocity"]
    assert k_r(0.05) == pytest.approx(0.19) and c_r(10.0, 2.0, 0.3, 0.05) == pytest.approx(k_r(0.3) * __import__("math").log(10 / 0.3))


def test_the_french_values_of_the_arrete_of_22_october_2010():
    codes = seismic_codes()
    assert codes["FR-1-4"]["zones"] == ("1", "2", "3", "4") and codes["FR-5"]["zones"] == ("5",)
    assert [reference_acceleration("FR-1-4", z) for z in "1234"] == [0.4, 0.7, 1.1, 1.6]
    assert reference_acceleration("FR-5", "5") == 3.0
    s, ag, tb, tc, td = get_spectrum_parameters("FR-1-4", "iii", "D", "4")   # S does not depend on ag
    assert (s, tb, tc, td) == (1.6, 0.1, 0.6, 1.5) and ag == pytest.approx(1.2 * 1.6)
    s, ag, tb, tc, td = get_spectrum_parameters("FR-5", "iv", "E", "5")
    assert (s, tb, tc, td) == (1.4, 0.15, 0.5, 2.0) and ag == pytest.approx(1.4 * 3.0)
    avg, tb, tc, td = get_vertical_spectrum_parameters("FR-1-4", "ii", "3")  # as amended on 19 July 2011
    assert avg == pytest.approx(0.9 * 1.1) and (tb, tc, td) == (0.03, 0.2, 2.5)
    avg, *shape = get_vertical_spectrum_parameters("FR-5", "ii", "5")
    assert avg == pytest.approx(0.8 * 3.0) and shape == [0.15, 0.4, 2.0]
    with pytest.raises(ValueError, match="Zone 5"):
        reference_acceleration("FR-1-4", "5")


def test_an_annex_with_no_live_loads_has_the_recommended_categories():
    from eurocodepy.ec1 import action_factors, live_categories_table
    assert live_categories_table("FR") == live_categories_table("EU")
    assert action_factors("live", "C", "FR") == action_factors("live", "C", "EU")
    with pytest.raises(KeyError, match="Unknown locale"):
        live_categories_table("XX")


def test_an_annex_over_a_base_has_what_it_changes_and_the_rest_of_its_base():
    from eurocodepy.ec1.wind import wind_parameters
    code = ec.register_annex({"country": "X-1", "name": "PT with a factor", "base": "pt",
                              "loads": {"wind": {"c_season": 0.9, "base_velocity": {"ZonaA": {"vb0": 28.0}}}}})
    try:
        w, pt = wind_parameters("X-1"), wind_parameters("PT")
        assert code == "X-1" and w["c_season"] == 0.9 and pt["c_season"] == 1.0              # the base is not touched
        assert w["base_velocity"]["ZonaA"]["vb0"] == 28.0 and w["base_velocity"]["ZonaA"]["desc"] == pt["base_velocity"]["ZonaA"]["desc"]
        assert w["base_velocity"]["ZonaB"] == pt["base_velocity"]["ZonaB"] and w["terrain"] == pt["terrain"]
        assert ec.get_annex("X-1")["loads"]["seismic"]["Codes"].keys() == ec.get_annex("PT")["loads"]["seismic"]["Codes"].keys()
        assert "X-1" in ec.available_annexes()
    finally:
        ec.unregister_annex("X-1")


def test_an_annex_over_an_annex_over_another_and_over_the_recommended_values():
    ec.register_annex({"country": "X-1", "base": "PT", "loads": {"snow": {"Cesl": 3.0}}})
    ec.register_annex({"country": "X-2", "base": "X-1", "loads": {"thermal": {"T0": 12.0}}})
    ec.register_annex({"country": "X-3", "base": "EU", "loads": {"thermal": {"T0": 10.0}}})
    try:
        two = ec.get_annex("X-2")["loads"]
        assert two["snow"]["Cesl"] == 3.0 and two["thermal"]["T0"] == 12.0 and "seismic" in two
        assert "seismic" not in ec.get_annex("X-3")["loads"]                                # the recommended values: nothing to take
    finally:
        for c in ("X-3", "X-2", "X-1"):
            ec.unregister_annex(c)


def test_a_base_must_exist_and_cannot_be_the_annex_itself():
    for base, text in (("ZZ", "not a registered annex"), ("X-9", "its own base"), ("", "code of an annex"), (3, "code of an annex")):
        with pytest.raises(ValueError, match=text):
            ec.register_annex({"country": "X-9", "base": base})
    assert "X-9" not in ec.available_annexes()


def test_uk_ground_snow_is_the_map_zone_plus_the_altitude_term():
    from eurocodepy.ec1.snow import exceptional_ground_snow, ground_snow_load, snow_parameters
    s100 = {"1": 0.30, "2": 0.40, "3": 0.50, "4": 0.60, "5": 0.70, "6.5": 0.85}
    for zone, value in s100.items():
        assert ground_snow_load(zone, 100, "UK") == pytest.approx(value) == pytest.approx(0.15 + 0.1 * float(zone) + 0.05)      # NA.1 at 100 m
    assert ground_snow_load("3", 625, "UK") == pytest.approx(1.5)                                                           # + (A - 100) / 525
    assert snow_parameters("UK")["Ce_topography"] == {"windswept": 1.0, "normal": 1.0, "sheltered": 1.0}
    assert exceptional_ground_snow(0.5, "UK") == 1.0
    with pytest.raises(KeyError, match="No snow zone"):
        ground_snow_load("7", 0, "UK")
