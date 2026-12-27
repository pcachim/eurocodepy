"""The resistances of every steel section against its own W, Av and A, and the material grades against their names and
the relations of their standards (issue #6: values ten times or √3 off, and grades with the values of others)."""
import math
import re

import pytest

from eurocodepy import dbase
from eurocodepy.ec3.materials import ProfileI

FY = 235.0
SQ3 = math.sqrt(3.0)


def _sections():
    for name, table in dbase.db["SteelProfiles"].items():
        families = table["families"] if isinstance(table, dict) else {"": table}
        for family, rows in families.items():
            yield f"{name} {family}".strip(), rows


@pytest.mark.parametrize(("label", "rows"), list(_sections()), ids=[s[0] for s in _sections()])
def test_resistances_follow_the_section(label, rows):
    pairs = [("Npl_Rd", "A", FY / 10), ("Vpl_Rd_z", "Av_z", FY / SQ3 / 10), ("Vpl_Rd_y", "Av_y", FY / SQ3 / 10),
             ("Mel_Rd_y", "Wel_y", FY / 1000), ("Mpl_Rd_y", "Wpl_y", FY / 1000),
             ("Mel_Rd_z", "Wel_z", FY / 1000), ("Mpl_Rd_z", "Wpl_z", FY / 1000)]
    for r in rows:
        for res, prop, k in pairs:
            if res in r:
                assert r[res] == pytest.approx(r[prop] * k, rel=5e-3, abs=6e-3), (label, r["Section"], res)


def test_reinforcement_ftk_follows_the_ductility_class():
    k = {"A": 1.05, "B": 1.08, "C": 1.15}
    for name, g in dbase.ReinforcementGrades.items():
        assert g["ftk"] == pytest.approx(k[g["T"]] * g["fyk"]), name


def test_prestressing_steels_agree_with_their_names():
    part = {"wire": "EN10138-2", "strand": "EN10138-3", "bar": "EN10138-4"}
    for name, g in dbase.PrestressGrades.items():
        fpk, d = re.fullmatch(r"Y(\d{4})(?:C|S\d+G?_|H)(\d+(?:_\d+)?)[A-Za-z]*", name).groups()
        assert g["fpk"] == float(fpk), name
        assert g["d"] == float(d.replace("_", ".")), name
        assert g["zone"] == part[g["T"]] or g["zone"].startswith("LNEC"), name


def test_timber_grades_follow_the_relations_of_the_standards():
    for name, g in dbase.TimberGrades.items():
        if g["standard"] == "EN 338":
            soft = name.startswith("C")
            assert g["E0k"] == pytest.approx((0.67 if soft else 0.84) * g["E0mean"], rel=0.015), name
            assert g["E90mean"] == pytest.approx(g["E0mean"] / (30 if soft else 15), rel=0.015), name
            assert g["Gmean"] == pytest.approx(g["E0mean"] / 16, rel=0.015), name
        elif g["standard"] == "EN 14080":
            assert g["E0k"] == pytest.approx(g["E0mean"] / 1.2, rel=0.015), name
            assert g["rhom"] == pytest.approx(1.1 * g["rhok"], rel=0.025), name
            assert g["ft0k"] <= 0.81 * g["fmk"], name


def test_bars_and_meshes():
    for key, bar in dbase.ReinforcementBars.items():
        if bar["group"] == "EU" and "name" in bar:
            assert bar["name"] == f"d{bar['d']}" == key.lower()
        assert bar["A"] == pytest.approx(math.pi * bar["d"] ** 2 / 400, rel=0.02), key
    for name, mesh in dbase.ReinforcementMaterial["Meshes"].items():
        assert mesh["A"] == pytest.approx(math.pi * mesh["d"] ** 2 / 400, rel=0.01), name
        assert mesh["AT"] == pytest.approx(math.pi * mesh["dT"] ** 2 / 400, rel=0.01), name


def test_kdef_of_plywood_2004():
    assert dbase.TimberParams["kdef"]["plywood_3"] == {"SC1": 0.8, "SC2": 1.0, "SC3": 2.5}


def test_user_defined_i_section_is_close_to_the_rolled_one():
    row = next(r for r in dbase.SteelIProfiles if r["Section"] == "IPE300")
    p = ProfileI(type="I", Section="user", h=row["h"], b=row["b"], tw=row["tw"], tf=row["tf"], UserDefined=True)
    for key in ("A", "Iy", "Wel_y", "Wpl_y", "Iz", "Wel_z", "Wpl_z", "Iw"):      # no fillets: a little less
        assert 0.94 * row[key] < getattr(p, key) < 1.02 * row[key], key
    assert p.Vpl_Rd_z == pytest.approx(p.Av_z * FY / SQ3 / 10)
    assert p.Mpl_Rd_y == pytest.approx(p.Wpl_y * FY / 1000)


def test_update_strength_twice_is_the_same_as_once():
    row = next(r for r in dbase.SteelIProfiles if r["Section"] == "IPE300")
    p = ProfileI(type="I", **row)
    for _ in range(2):
        p.update_strength(355.0, 1.1)
        assert p.Mpl_Rd_y == pytest.approx(row["Mpl_Rd_y"] * 355.0 / 235.0 / 1.1)


def test_us_channels_have_the_flange_of_their_properties():
    """Iz / Wel,z + ys is the width of the flange: C5x6.7 had the properties of a wider one."""
    rows = dbase.SteelProfilesUS["families"]["C"]
    for r in rows:
        assert r["Iz"] / r["Wel_z"] + r["ys"] == pytest.approx(r["b"], abs=0.1), r["Section"]
    c5 = next(r for r in rows if r["Section"] == "C5x6.7")          # Ix 7.49 in4, Sx 3.00 in3, Iy 0.48 in4, Sy 0.38 in3
    assert c5["Iy"] == pytest.approx(7.49 * 2.54**4, rel=0.01)
    assert c5["Wel_y"] == pytest.approx(3.00 * 2.54**3, rel=0.01)
    assert c5["Iz"] == pytest.approx(0.48 * 2.54**4, rel=0.01)
    assert c5["Wel_z"] == pytest.approx(0.38 * 2.54**3, rel=0.01)
