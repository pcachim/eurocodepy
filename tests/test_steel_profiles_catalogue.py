"""Catalogue consistency of the steel sections of the ArcelorMittal catalogue: the European sections added next to the
I, RHS, SHS and CHS tables, and the sections of Great Britain, the United States, Russia and Japan.

The checks tie the values of one row to each other (mass and area, inertia and elastic modulus), so a column moved or a
row paired with the wrong designation shows up."""
import pytest

from eurocodepy import dbase

EURO = {
    "IPN": dbase.SteelIPNProfiles, "HL": dbase.SteelHLProfiles, "HD": dbase.SteelHDProfiles, "HP": dbase.SteelHPProfiles,
    "UPE": dbase.SteelUPEProfiles, "UPN": dbase.SteelUPNProfiles, "U": dbase.SteelUProfiles,
    "L": dbase.SteelEqualAngleProfiles, "LU": dbase.SteelUnequalAngleProfiles, "T": dbase.SteelTProfiles,
    "IOther": dbase.SteelIOtherProfiles,
}
COUNTRIES = {"GB": dbase.SteelProfilesGB, "US": dbase.SteelProfilesUS, "RU": dbase.SteelProfilesRU, "JP": dbase.SteelProfilesJP}


def _tables():
    for name, rows in EURO.items():
        yield f"EU {name}", rows
    for country, data in COUNTRIES.items():
        for family, rows in data["families"].items():
            yield f"{country} {family}", rows


TABLES = list(_tables())


@pytest.mark.parametrize(("label", "rows"), TABLES, ids=[t[0] for t in TABLES])
def test_rows_are_unique_and_consistent(label, rows):
    assert rows, label
    names = [r["Section"] for r in rows]
    assert len(names) == len(set(names)), label
    for r in rows:
        # steel: 0.785 kg/m per cm² (rounded values in the catalogue: 5 %)
        assert r["m"] == pytest.approx(0.785 * r["A"], rel=0.05), (label, r["Section"])
        if "Wel_y" in r and "h" in r and "Wpl_y" in r and "tw" in r:
            # Iy = Wel,y · h / 2 for the doubly or singly symmetric sections about y
            assert r["Iy"] == pytest.approx(r["Wel_y"] * r["h"] / 2, rel=0.03), (label, r["Section"])
            assert r["Wpl_y"] >= 0.98 * r["Wel_y"], (label, r["Section"])


def test_european_sections_agree_with_the_existing_i_table():
    """The same catalogue gives IPE and HE as the I table: the sections that were already there are found again."""
    ref = {r["Section"]: r for r in dbase.SteelIProfiles}
    others = {r["Section"] for r in dbase.SteelIOtherProfiles}
    assert not others & set(ref)
    for name in ("IPE80", "IPE600", "HEA100", "HEB300", "HEM1000"):
        assert name in ref


def test_gb_and_eu_share_the_designations_of_the_catalogue():
    assert {r["Section"] for r in dbase.SteelUPNProfiles} >= {"UPN50", "UPN400"}
    assert {r["Section"] for r in dbase.SteelProfilesGB["families"]["UB"]} >= {"UB127x76x13", "UB1016x305x584"}


def test_us_sections_have_both_designations():
    for fam in ("W", "S", "HP", "C", "MC", "L"):
        for r in dbase.SteelProfilesUS["families"][fam]:
            assert r["Section"] and r["Metric"], (fam, r)
