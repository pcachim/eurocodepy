"""EN 1991-1-3 and EN 1991-1-5 values and functions."""
import pytest

from eurocodepy.ec1 import snow, thermal


def test_snow():
    assert [snow.mu1(a) for a in (0, 30, 45, 60, 80)] == pytest.approx([0.8, 0.8, 0.4, 0.0, 0.0])
    assert snow.mu1(45, "PT") == pytest.approx(0.4)
    assert snow.roof_snow_load(2.0, 0.8, 1.2, 0.5) == pytest.approx(0.96)
    assert (snow.snow_parameters()["Ce"], snow.snow_parameters()["Ct"]) == (1.0, 1.0)


def test_roof_arrangements():
    r = snow.pitched_roof(30, 45)
    assert r["undrifted"] == pytest.approx((0.8, 0.4))
    assert r["drifted_side_1"] == pytest.approx((0.4, 0.4))
    assert r["drifted_side_2"] == pytest.approx((0.8, 0.2))
    c = snow.cylindrical_roof(1.0, 10.0)
    assert c["undrifted"] == 0.8 and c["drifted"] == pytest.approx((0.6, 1.2))
    assert snow.cylindrical_roof(5.0, 10.0)["drifted"][1] == 2.0


def test_abutting_roof():
    d = snow.abutting_roof(h=3.0, b1=10.0, b2=8.0, sk=1.0)
    assert (d.mu_w, d.mu2, d.ls, d.mu_end) == pytest.approx((3.0, 3.0, 6.0, 0.8))
    short = snow.abutting_roof(h=1.0, b1=10.0, b2=2.5, sk=1.0, mu_s=0.4)
    assert (short.mu_w, short.mu2, short.ls, short.mu_end) == pytest.approx((2.0, 2.4, 5.0, 1.6))
    with pytest.raises(ValueError):
        snow.abutting_roof(0.0, 10.0, 8.0, 1.0)


def test_exceptional():
    assert snow.exceptional_ground_snow(1.0) == 2.0
    assert snow.exceptional_ground_snow(1.0, "PT") == 2.5


def test_thermal():
    p = thermal.thermal_parameters("PT")
    assert p["T0"] == 15.0 and p["interior"] == {"summer": 25.0, "winter": 18.0}
    assert thermal.altitude_correction(300) == (3.0, 1.5)
    assert thermal.uniform_temperature_change(25, 40, 15) == pytest.approx(17.5)
    with pytest.raises(KeyError):
        thermal.thermal_parameters("EU")
