"""One bolt and one weld section to EN 1993-1-8, values by hand."""
import math

import pytest

from eurocodepy.ec3 import bolts, welds

# M20 8.8 in S355 (fu = 490), hole 22, plate 10
A_S, D0 = 245.0, 22.0


def test_shear_tension_and_punching():
    assert bolts.shear_resistance(800, A_S, "8.8") == pytest.approx(0.6 * 800 * 245 / 1.25 / 1e3)
    assert bolts.shear_resistance(1000, A_S, "10.9") == pytest.approx(0.5 * 1000 * 245 / 1.25 / 1e3)
    assert bolts.shear_resistance(1000, 314, "10.9", threaded=False) == pytest.approx(0.6 * 1000 * 314 / 1.25 / 1e3)
    assert bolts.tension_resistance(800, A_S) == pytest.approx(141.12)
    assert bolts.punching_resistance(32, 10, 490) == pytest.approx(0.6 * math.pi * 32 * 10 * 490 / 1.25 / 1e3)
    assert bolts.punching_resistance(32, 10, 490, countersunk_d0=D0) == pytest.approx(0.3 * math.pi * 32 * 10 * 490 / 1.25 / 1e3)
    assert bolts.shear_tension_utilisation(47, 94, 70, 140) == pytest.approx(0.5 + 0.5 / 1.4)
    assert bolts.shear_tension_utilisation(0, 94, 140, 140) == pytest.approx(1.0)


def test_bearing_of_the_two_editions():
    # end bolt, e1 = 40, e2 = 35, p2 = 70
    old = bolts.bearing_resistance(20, 10, D0, 490, 800, e1=40, e2=35, p2=70)
    k1 = min(2.8 * 35 / D0 - 1.7, 1.4 * 70 / D0 - 1.7, 2.5)
    assert old == pytest.approx(k1 * 40 / (3 * D0) * 490 * 20 * 10 / 1.25 / 1e3)
    new = bolts.bearing_resistance(20, 10, D0, 490, 800, e1=40, edition="2024")
    assert new == pytest.approx(40 / D0 * 490 * 20 * 10 / 1.25 / 1e3)
    inner = bolts.bearing_resistance(20, 10, D0, 490, 800, p1=120, edition="2024")
    assert inner == pytest.approx(3.0 * 490 * 20 * 10 / 1.25 / 1e3)             # α_b limited to 3
    high = bolts.bearing_resistance(20, 10, D0, 550, 800, e1=40, edition="2024", steel_fy=460)
    assert high == pytest.approx(0.9 * 40 / D0 * 550 * 20 * 10 / 1.25 / 1e3)
    assert bolts.single_lap_bearing_limit(20, 10, 490) == pytest.approx(117.6)
    with pytest.raises(ValueError, match="e1"):
        bolts.bearing_resistance(20, 10, D0, 490, 800)
    with pytest.raises(ValueError, match="edition"):
        bolts.bearing_resistance(20, 10, D0, 490, 800, e1=40, edition="2004")


def test_slip_and_the_factors_of_the_joint():
    fpc = bolts.preload_force(800, A_S)
    assert fpc == pytest.approx(137.2)
    assert bolts.slip_resistance(fpc, 0.5) == pytest.approx(0.5 * 137.2 / 1.25)
    assert bolts.slip_resistance(fpc, 0.4, n=2, holes="oversized", f_t_ed=20, serviceability=True) == pytest.approx(
        0.85 * 2 * 0.4 * (137.2 - 16) / 1.1)
    assert bolts.long_joint_factor(200, 20) == 1.0 and bolts.long_joint_factor(700, 20) == pytest.approx(0.9)
    assert bolts.long_joint_factor(5000, 20) == 0.75
    assert bolts.packing_factor(20, 6) == 1.0 and bolts.packing_factor(20, 10) == pytest.approx(180 / 190)
    limits = bolts.spacing_limits(D0, 10)
    assert limits["e1"] == pytest.approx((26.4, 80)) and limits["p2"] == pytest.approx((52.8, 140))
    assert bolts.spacing_limits(D0, 10, exposed=False)["e2"][1] is None


def test_the_correlation_factor_changed_in_2024():
    assert welds.correlation_factor("S355N") == welds.correlation_factor("S355", "2024") == 0.9
    assert (welds.correlation_factor("S460"), welds.correlation_factor("S460", "2024")) == (1.0, 0.85)
    with pytest.raises(ValueError, match="β_w"):
        welds.correlation_factor("S690")


def test_the_two_methods_of_a_fillet_weld():
    # a = 5, S355: a force across the weld, in the plane of the plate it is welded to
    n, t_perp, t_par = welds.throat_stresses(5.0, n=600.0)
    assert (n, t_perp, t_par) == pytest.approx((600 / 5 / math.sqrt(2),) * 2 + (0.0,))
    r = welds.directional_stresses(n, t_perp, t_par, 490, 0.9)
    assert r["sigma"] == pytest.approx(2 * n) and r["sigma_rd"] == pytest.approx(490 / (0.9 * 1.25))
    assert r["util"] == pytest.approx(2 * n / r["sigma_rd"])
    # along the weld the two methods agree
    n, t_perp, t_par = welds.throat_stresses(5.0, v_l=600.0)
    along = welds.directional_stresses(n, t_perp, t_par, 490, 0.9)
    assert along["util"] == pytest.approx(600.0 / welds.simplified_resistance(5.0, 490, 0.9))


def test_lengths_and_filler_metal():
    assert welds.effective_length(100, 5) == 100 and welds.effective_length(100, 5, full_size=False) == 90
    assert welds.effective_length(29, 3) == 0 and welds.effective_length(35, 6) == 0
    assert welds.long_lap_factor(500, 5) == 1.0 and welds.long_lap_factor(1500, 5) == pytest.approx(0.8)
    assert welds.long_stiffener_factor(3400) == pytest.approx(0.9) and welds.long_stiffener_factor(20000) == 0.6
    assert welds.filler_strength(550, "69") == (pytest.approx(715.0), 1.09)
