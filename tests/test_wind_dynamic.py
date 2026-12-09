"""The structural factor cs cd of the wind: EN 1991-1-4 §6.2, Annex B and Annex F."""
import math

import pytest

from eurocodepy.ec1.wind import dynamic as dyn


def test_the_criteria_of_6_2_note_1():
    assert dyn.cscd_is_one(14.9, 10)[0] and not dyn.cscd_is_one(15, 10)[0]
    assert dyn.cscd_is_one(60, 20, framed_with_walls=True)[0]                  # under 100 m and under 4 x 20
    assert not dyn.cscd_is_one(60, 10, framed_with_walls=True)[0]              # 60 > 4 x 10
    assert not dyn.cscd_is_one(110, 40, framed_with_walls=True)[0]
    assert not dyn.cscd_is_one(60, 20)[0]


def test_frequency_and_damping_of_annex_f():
    assert dyn.fundamental_frequency(92.0) == pytest.approx(0.5)
    assert dyn.STRUCTURAL_DAMPING == {"reinforced concrete": 0.10, "steel": 0.05, "composite": 0.08}


def test_the_length_scale():
    # terrain II (z0 = 0.05 m): alpha = 0.67 + 0.05 ln 0.05 = 0.5202, L(36) = 300 (36/200)^alpha = 122.9 m; below zmin it is that at zmin
    assert dyn.turbulence_length(36.0, 0.05, 2.0) == pytest.approx(122.94, abs=0.05)
    assert dyn.turbulence_length(1.0, 0.05, 2.0) == dyn.turbulence_length(2.0, 0.05, 2.0)


def test_annex_b_of_a_60_m_concrete_building_by_hand():
    # h = 60, b = 30, n1 = 46/60, delta = 0.10, terrain II, vb = 27: zs = 36, vm = 0.19 ln(36/0.05) 27 = 33.75 m/s, Iv = 1 / ln(36/0.05) = 0.1520
    r = dyn.cscd_annex_b(60.0, 30.0, 46.0 / 60.0, 0.10, 0.05, 2.0, 33.75, 0.1520)
    assert r["zs"] == pytest.approx(36.0) and r["B2"] == pytest.approx(0.5749, abs=2e-4) and r["R2"] == pytest.approx(0.1312, abs=5e-4)
    assert r["nu"] == pytest.approx(0.3305, abs=1e-3) and r["kp"] == pytest.approx(3.437, abs=3e-3) and r["cscd"] == pytest.approx(0.910, abs=2e-3)


def test_less_damping_and_a_softer_structure_give_more():
    base = dict(h=80.0, b=25.0, z0=0.05, z_min=2.0, vm=34.0, iv=0.15)
    stiff = dyn.cscd_annex_b(n1=1.2, delta=0.10, **base)["cscd"]
    soft = dyn.cscd_annex_b(n1=0.45, delta=0.10, **base)["cscd"]
    light = dyn.cscd_annex_b(n1=0.45, delta=0.05, **base)["cscd"]
    assert stiff < soft < light and math.isfinite(light)


def test_the_peak_factor_has_its_floor_and_the_reference_height_its_minimum():
    r = dyn.cscd_annex_b(5.0, 5.0, 4.0, 0.10, 0.05, 2.0, 20.0, 0.2)
    assert r["kp"] >= 3.0 and r["zs"] == 3.0                                   # 0.6 x 5 = 3 >= zmin
    assert dyn.cscd_annex_b(2.0, 5.0, 4.0, 0.10, 0.05, 2.0, 20.0, 0.2)["zs"] == 2.0


def test_wrong_inputs():
    with pytest.raises(ValueError):
        dyn.cscd_annex_b(60.0, 30.0, 0.0, 0.1, 0.05, 2.0, 30.0, 0.15)
    with pytest.raises(ValueError):
        dyn.fundamental_frequency(0)
