"""EN 1998-2 4.1.6: the behaviour factor of a bridge, Table 4.1 and its reductions."""
import pytest

from eurocodepy.ec8.bridge import behaviour_factor, shear_span_factor, vertical_behaviour_factor


def test_table_4_1():
    assert behaviour_factor("rc_pier", "limited")["q"] == 1.5 and behaviour_factor("rc_strut", "limited")["q"] == 1.2
    assert behaviour_factor("rc_pier", "ductile", alpha_s=3.0)["q"] == pytest.approx(3.5) and behaviour_factor("rc_pier", "ductile", alpha_s=5.0)["q"] == pytest.approx(3.5)
    assert behaviour_factor("rc_pier", "ductile", alpha_s=1.5)["q"] == pytest.approx(3.5 * (1.5 / 3) ** 0.5) and behaviour_factor("rc_strut", "ductile", alpha_s=3)["q"] == pytest.approx(2.1)
    assert [behaviour_factor(m, "ductile")["q"] for m in ("steel_pier", "steel_strut", "steel_braced", "steel_eccentric", "abutment", "locked_in", "arch")] == [3.5, 2.0, 2.5, 3.5, 1.5, 1.0, 2.0]
    assert shear_span_factor(1.0) == pytest.approx((1 / 3) ** 0.5)
    with pytest.raises(ValueError):
        behaviour_factor("steel_eccentric", "limited")
    with pytest.raises(ValueError):
        behaviour_factor("rc_pier", "ductile")                       # no alpha_s
    with pytest.raises(ValueError):
        shear_span_factor(0.5)


def test_the_reductions():
    q = behaviour_factor("rc_pier", "ductile", alpha_s=4.0, eta_k=0.45)["q"]
    assert q == pytest.approx(3.5 - 0.15 / 0.3 * 2.5)                # (4.2)
    assert behaviour_factor("rc_pier", "ductile", alpha_s=4.0, eta_k=0.6)["q"] == 1.0 and behaviour_factor("rc_pier", "limited", eta_k=0.3)["q"] == 1.5
    assert behaviour_factor("rc_pier", "ductile", alpha_s=4.0, accessible=False)["q"] == pytest.approx(2.1)
    assert behaviour_factor("steel_pier", "ductile", accessible=False)["q"] == pytest.approx(2.1)
    assert behaviour_factor("abutment", "ductile", accessible=False)["q"] == 1.0            # not under 1.0
    assert behaviour_factor("steel_pier", "limited", accessible=False)["q"] == 1.5           # the 0.6 is for the ductile values
    assert vertical_behaviour_factor() == 1.0
