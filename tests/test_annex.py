"""National annexes: registry, validation, patches on editions, loads, no mutation of the database."""
import copy
import json

import pytest

import eurocodepy as ec
from eurocodepy import annex as annex_mod
from eurocodepy import dbase
from eurocodepy.ec2 import Concrete, Prestress, Reinforcement, material_partial_factors
from eurocodepy.national_parameters import seismic_get_params, wind_get_params

XX = {
    "country": "xx",
    "name": "Testland",
    "source": "synthetic, for tests",
    "loads": {"wind": {
        "base_velocity": {"ZonaT": {"vb0": 31.0}},
        "terrain": {"II": {"z0": 0.05, "zmin": 2.0}},
        "cprob": 1.0, "k_I": 1.0}},
    "editions": {"ec2": {"2023": {
        "overrides": {
            "Concrete.Parameters": {"fck_ref": 50.0, "k_tc": {"late_loading": 0.9}},
        },
        "partial_factors": {
            "materials": {"persistent": {"gamma_c": 1.4, "gamma_s": 1.1, "gamma_v": 1.3}},
            "gamma_SH": 0.9,
        },
        "detailing": {"beams": {"s_l_max": 0.7}, "columns": {"k_confinement": 0.03}},
        "shear_interface": {"rough": {"c_v1": 0.2}},
        "punch_params": {"dmax": 16.0},
    }}},
}


@pytest.fixture
def xx():
    code = ec.register_annex(XX)
    yield code
    ec.unregister_annex(code)


def test_builtin_pt_and_unknown_annex():
    assert "PT" in ec.available_annexes()
    a = ec.get_annex("pt")
    assert a["country"] == "PT"
    assert set(a["loads"]) == {"wind", "seismic", "live", "snow", "thermal"}
    a["loads"]["wind"].clear()                                   # a copy
    assert ec.get_annex("PT")["loads"]["wind"]
    with pytest.raises(ValueError, match="Unknown national annex 'ZZ'.*PT"):
        ec.get_annex("ZZ")
    with pytest.raises(ValueError, match="Unknown national annex"):
        dbase.get_edition_data("ec2", "2023", annex="ZZ")
    with pytest.raises(ValueError, match="Unknown national annex"):
        Concrete("C30/37", edition="2023", annex="ZZ")


def test_pt_loads_are_in_the_annex_file_and_in_the_database():
    pt = ec.get_annex("PT")["loads"]
    assert dbase.WindLoads["locale"]["PT"] == pt["wind"]
    assert dbase.SeismicLoads["Locale"]["PT"] == pt["seismic"]
    assert dbase.Loads["Live"]["Locale"]["PT"] == pt["live"]
    raw = json.loads((annex_mod._DIR.parent / "eurocodes.json").read_text(encoding="utf-8"))
    loads = raw["Eurocodes"]["Loads"]
    assert "PT" not in loads["Wind"]["locale"]
    assert "PT" not in loads["Seismic"]["Locale"]
    assert "PT" not in loads["Live"]["Locale"]
    assert "EU" in loads["Wind"]["locale"]


def test_register_validates_and_refuses_duplicates():
    with pytest.raises(ValueError, match="'country'"):
        ec.register_annex({"name": "x"})
    with pytest.raises(ValueError, match="unknown keys"):
        ec.register_annex({"country": "YY", "values": {}})
    with pytest.raises(ValueError, match="loads"):
        ec.register_annex({"country": "YY", "loads": {"traffic": {}}})
    with pytest.raises(TypeError, match="overrides"):
        ec.register_annex({"country": "YY",
                           "editions": {"ec2": {"2023": {"overrides": []}}}})
    with pytest.raises(ValueError, match="already registered"):
        ec.register_annex({"country": "pt"})
    assert "YY" not in ec.available_annexes()


def test_register_from_a_file(tmp_path):
    f = tmp_path / "ZZ.json"
    f.write_text(json.dumps({"country": "ZZ", "editions": {}}), encoding="utf-8")
    assert ec.register_annex(f) == "ZZ"
    try:
        assert "ZZ" in ec.available_annexes()
        assert ec.register_annex(f, replace=True) == "ZZ"
    finally:
        ec.unregister_annex("ZZ")
    assert "ZZ" not in ec.available_annexes()


def test_edition_data_patch_and_database_untouched(xx):
    before = copy.deepcopy(dbase.db["Editions"])
    p = dbase.get_edition_data("ec2", "2023", annex=xx)["Concrete"]["Parameters"]
    assert p["fck_ref"] == 50.0
    assert p["k_tc"]["late_loading"] == 0.9                       # patched one key only
    assert p["k_tc"]["other"] == 0.85
    assert p["gamma_cc"] == 1.5                                  # the rest as recommended
    assert dbase.get_edition_data("ec2", "2023")["Concrete"]["Parameters"]["fck_ref"] == 40.0
    assert dbase.db["Editions"] == before
    assert ec.get_annex(xx)["editions"]["ec2"]["2023"]["overrides"]["Concrete.Parameters"][
        "fck_ref"] == 50.0                                       # the registry is not edited either


def test_edition_params_deep_merge(xx):
    d = dbase.get_edition_params("ec2", "detailing", "2023", annex=xx)
    assert d["beams"]["s_l_max"] == 0.7
    assert d["beams"]["s_bu_max"] == 0.6                          # untouched sibling
    assert d["columns"]["k_confinement"] == 0.03
    assert dbase.get_edition_params("ec2", "detailing", "2023")["beams"]["s_l_max"] == 0.75
    assert dbase.get_edition_params("ec2", "partial_factors", "2023", xx)["gamma_SH"] == 0.9
    # other editions / sections are not affected by a patch for 2023
    assert dbase.get_edition_params("ec2", "detailing", "2004", annex=xx) == {}
    em = dbase.EurocodeMaterials("ec2", "2023", annex=xx)
    assert em.Concrete["Parameters"]["fck_ref"] == 50.0
    assert "annex='XX'" in repr(em)


def test_partial_factors_and_concrete_with_annex(xx):
    f = material_partial_factors("2023", "persistent", xx)
    assert (f["gamma_c"], f["gamma_s"], f["gamma_v"]) == (1.4, 1.1, 1.3)
    assert f["gamma_ce"] == 1.5                                  # merged, not replaced
    assert material_partial_factors("2023", "persistent")["gamma_c"] == 1.5
    assert material_partial_factors("2023", "accidental", xx)["gamma_c"] == 1.15

    c = Concrete("C50/60", edition="2023", annex=xx)
    assert (c.gamma_c, c.k_tc, c.eta_cc) == (1.4, 0.9, 1.0)      # fck_ref = 50
    assert c.fcd == pytest.approx(0.9 * 50.0 / 1.4)
    ref = Concrete("C50/60", edition="2023")
    assert ref.eta_cc == pytest.approx((40 / 50) ** (1 / 3)) and ref.gamma_c == 1.5
    assert Concrete.from_fck(30, edition="2023", annex=xx).gamma_c == 1.4
    assert Reinforcement("B500B", edition="2023", annex=xx).gamma_s == 1.1
    assert Prestress("Y1860S7 12.5", edition="2023", annex=xx).gamma_P == 1.1


def test_registered_loads_reach_wind_and_the_database(xx):
    vb0, zmin, z0, _ = wind_get_params("xx", "ZonaT", "II")
    assert (vb0, zmin, z0) == (31.0, 2.0, 0.05)
    assert dbase.WindLoads["locale"]["XX"]["base_velocity"]["ZonaT"]["vb0"] == 31.0
    ec.unregister_annex("XX")
    assert "XX" not in dbase.WindLoads["locale"]
    with pytest.raises(ValueError, match="Invalid code"):
        wind_get_params("XX", "ZonaT", "II")
    ec.register_annex(XX)                                        # the fixture unregisters it


def test_pt_wind_and_seismic_still_work_through_the_annex():
    assert wind_get_params("PT", "ZonaA", "II")[0] == ec.get_annex("PT")["loads"]["wind"][
        "base_velocity"]["ZonaA"]["vb0"]
    assert seismic_get_params("PT", "PT1", "A", "ii")["ImportanceCoef"] == 1.0


def test_the_portuguese_annex_of_ec2_changes_the_detailing_only():
    """NP EN 1992-1-1:2010 NA.2.3 h), i), k); the recommended values are not data of the 2004 edition."""
    d = dbase.get_edition_params("ec2", "detailing", "2004", "PT")
    assert d["columns"] == {"phi_min": 10.0, "s_phi": 15.0, "s_limit": 0.3} and d["foundations"] == {"phi_min": 10.0}
    assert set(ec.get_annex("PT")["editions"]["ec2"]["2004"]) == {"source", "detailing"}
    assert dbase.get_edition_params("ec2", "detailing", "2004", "UK") == {}


def test_the_portuguese_annex_of_ec3_changes_the_lateral_torsional_buckling():
    """NP EN 1993-1-1:2010, NA-6.3.2.3(1) and Table NA-6.5."""
    ltb = ec.annex.get_edition_patch("PT", "ec3", "2005")["ltb"]
    assert (ltb["lambda_lt0"], ltb["beta"], ltb["rolled"], ltb["welded"]) == (0.2, 1.0, ["a", "b"], ["c", "d"])


def test_the_portuguese_annex_of_ec5_changes_the_roofs_and_the_vibration():
    """NP EN 1995-1-1:2022, Table NA-2.2 and NA-7.3.3(2)."""
    ec5 = ec.annex.get_edition_patch("PT", "ec5", "2004")
    assert ec5["load_duration"]["H"] == "ShortDuration" and ec5["vibration"]["a"] == 1.3


def test_the_portuguese_annex_says_where_it_keeps_the_recommended_values():
    """NP EN 1994-1-1:2011, NP EN 1993-1-2:2010 and NP EN 1995-1-2:2022, NA.2.2."""
    for eurocode, edition in (("ec4", "2004"), ("ec3", "fire"), ("ec5", "fire")):
        patch = ec.annex.get_edition_patch("PT", eurocode, edition)
        assert patch["recommended"] is True and patch["source"].startswith("NP EN ")
