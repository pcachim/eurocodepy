"""Tests for the calculation report (``CalcReport``) collector and its renderers.

The checks that fill a report are not part of this package; the report is
filled here by hand, as a check would through ``trace=``.

Run on Python >= 3.11 with eurocodepy importable:
    pytest tests/test_calc_report.py
"""
import json

import pytest

from eurocodepy.calc_report import CalcReport, SCHEMA_VERSION


def _report():
    rep = CalcReport(title="Bending of a section", meta={"element": "B1"})
    rep.section("Resistance")
    rep.step("M_Ed", 120.0, "kNm", clause="6.1", note="design moment")
    rep.step("My_Rd", 150.0, "kNm", clause="6.2", expr="W_pl f_y / gamma_M0",
             subst="628400 * 275 / 1.0", ok=True)
    rep.section("Utilisation")
    rep.step("eta", 0.8, "", expr="M_Ed / My_Rd", ok=True)
    return rep


def test_structure():
    d = _report().to_dict()
    assert d["schema_version"] == SCHEMA_VERSION
    assert d["title"] == "Bending of a section"
    assert d["meta"] == {"element": "B1"}
    assert [s["title"] for s in d["sections"]] == ["Resistance", "Utilisation"]
    steps = d["sections"][0]["steps"]
    assert [s["symbol"] for s in steps] == ["M_Ed", "My_Rd"]
    assert steps[1]["clause"] == "6.2" and steps[1]["ok"] is True
    json.dumps(d)  # plain data


def test_step_without_section_opens_one():
    rep = CalcReport()
    rep.step("x", 1.0)
    assert len(rep.sections) == 1 and rep.sections[0].title == ""


def test_markdown():
    md = _report().to_markdown()
    assert md.startswith("# Bending of a section")
    assert "Resistance" in md and "Utilisation" in md
    assert "M_{Ed}" in md          # underscore texified to a subscript
    assert "M_{y,Rd}" in md        # base + axis letter go inside the subscript


if __name__ == "__main__":  # allow `python tests/test_calc_report.py`
    import sys
    sys.exit(pytest.main([__file__, "-q"]))
