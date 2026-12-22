"""Wind and temperature of a bridge deck, by hand from the expressions of EN 1991-1-4 section 8 and EN 1991-1-5 section 6."""
import pytest

from eurocodepy.ec1 import bridge_climate as bc


def test_the_height_of_the_reference_area():
    assert bc.dtot(2.0) == 2.0
    assert bc.dtot(2.0, "open", 2) == pytest.approx(2.6) and bc.dtot(2.0, "open", 1) == pytest.approx(2.3)
    assert bc.dtot(2.0, "solid", 2, d1=1.1) == pytest.approx(4.2) and bc.dtot(2.0, "open_both", 2) == pytest.approx(3.2)
    assert bc.dtot(2.0, "open", 2, traffic=True) == pytest.approx(4.0)                      # 2 m above the carriageway are more than 0.6 m of parapet
    assert bc.dtot(2.0, "solid", 2, d1=1.5, traffic=True) == pytest.approx(5.0)             # and not more than 1.5 m of solid barrier on each side
    with pytest.raises(ValueError):
        bc.dtot(2.0, "wall")


def test_the_forces_on_the_deck():
    f = bc.wind_per_metre(qp=1.5, d_tot=3.2, b=12.0)
    assert f["x"] == pytest.approx(1.5 * 1.3 * 3.2) and f["z"] == pytest.approx(1.5 * 0.9 * 12.0) and f["y"] == pytest.approx(0.25 * f["x"]) and f["e"] == 3.0
    assert bc.wind_per_metre(1.5, 3.2, 12.0, "truss")["y"] == pytest.approx(0.5 * f["x"])


def test_the_uniform_temperature_of_the_types():
    """Portugal: type 3 Te = Tmax, Tmin; type 1 +15 and -10; type 2 +3 and -3 (NA-6.1.3.1(4)); T0 = 15."""
    c = bc.uniform_range(3, 38.0, -5.0)
    assert (c["Te_max"], c["Te_min"], c["dTN_exp"], c["dTN_con"]) == (38.0, -5.0, 23.0, 20.0)
    s = bc.uniform_range(1, 38.0, -5.0)
    assert (s["Te_max"], s["Te_min"], s["dTN_exp"], s["dTN_con"]) == (53.0, -15.0, 38.0, 30.0)
    m = bc.uniform_range(2, 38.0, -5.0, t0=10.0)
    assert (m["dTN_exp"], m["dTN_con"]) == (31.0, 18.0)


def test_the_gradient_and_the_surfacing():
    assert bc.gradient(3) == {"heat": 15.0, "cool": 5.0, "k_heat": 1.0, "k_cool": 1.0}
    g = bc.gradient(3, "100")
    assert g["heat"] == pytest.approx(10.5) and g["cool"] == pytest.approx(5.0)
    assert (bc.gradient(1)["heat"], bc.gradient(1)["cool"]) == (18.0, 12.0) and (bc.gradient(2)["heat"], bc.gradient(2)["cool"]) == (15.0, 15.0)
    assert bc.gradient(1, "waterproof")["heat"] == pytest.approx(18.0 * 1.6)
    assert bc.omegas() == (0.8, 0.8)


def test_the_dynamic_factor_of_a_railway_bridge():
    """EN 1991-2 eqs. 6.4, 6.5 and 6.8 by hand."""
    from math import sqrt

    from eurocodepy.ec1 import rail_bridge as rb
    assert rb.dynamic_factor(10.0) == pytest.approx(2.16 / (sqrt(10) - 0.2) + 0.73)
    assert rb.dynamic_factor(10.0, "careful") == pytest.approx(1.44 / (sqrt(10) - 0.2) + 0.82)
    assert rb.dynamic_factor(0.5) == 2.0 and rb.dynamic_factor(0.5, "careful") == 1.67 and rb.dynamic_factor(200.0) == 1.0 and rb.dynamic_factor(30.0) == pytest.approx(2.16 / (sqrt(30) - 0.2) + 0.73)
    assert rb.dynamic_factor(10.0, cover=3.0) == pytest.approx(2.16 / (sqrt(10) - 0.2) + 0.73 - 0.2)
    assert rb.dynamic_factor(1000.0, cover=10.0) == 1.0
    assert 1.0 in rb.alpha_values() and len(rb.alpha_values()) == 8
    with pytest.raises(ValueError):
        rb.dynamic_factor(10.0, "poor")


def test_the_factor_of_the_track_irregularities():
    from math import exp

    from eurocodepy.ec1 import rail_bridge as rb
    # 20 m, 8.3 Hz: 56 e^-4 + 50 (20 x 8.3 / 80 - 1) e^-1, in %
    assert rb.phi_irregularities(20.0, 8.3) == pytest.approx((56 * exp(-4) + 50 * (20 * 8.3 / 80 - 1) * exp(-1)) / 100)
    assert rb.phi_irregularities(20.0, 8.3, 11.0) == pytest.approx(rb.phi_irregularities(20.0, 8.3) / 2)
    assert rb.phi_irregularities(20.0, 8.3, 30.0) == rb.phi_irregularities(20.0, 8.3)
    assert rb.phi_irregularities(20.0, 2.0) == pytest.approx(max(0.0, (56 * exp(-4) + 50 * (0.5 - 1) * exp(-1)) / 100))
    assert rb.phi_irregularities(200.0, 1.0) == pytest.approx(0.0, abs=1e-12)
    for bad in ((0.0, 5.0), (10.0, 0.0)):
        with pytest.raises(ValueError):
            rb.phi_irregularities(*bad)


def test_the_recommended_temperatures_of_the_decks():
    """EN 1991-1-5: Figure 6.1, Table 6.1, 6.1.5(1) and T0 = 10 of A.1(3)."""
    te = lambda kind: tuple(bc.uniform_range(kind, 40.0, -10.0, annex="EU")[k] for k in ("Te_max", "Te_min"))    # noqa: E731
    assert (te(1), te(2), te(3), te(4)) == ((56.0, -12.5), (44.0, -5.5), (41.5, -2.5), (41.5, -2.5))
    assert bc.uniform_range(3, 40.0, -10.0, annex="EU")["dTN_exp"] == 31.5
    assert [(g["heat"], g["cool"]) for g in (bc.gradient(k, annex="EU") for k in (1, 2, 3, 4))] == [(18.0, 13.0), (15.0, 18.0), (15.0, 8.0), (10.0, 5.0)]
    assert bc.gradient(4, "100", "EU")["heat"] == pytest.approx(7.0) and bc.omegas("EU") == (0.35, 0.75)
    assert bc.gradient(4) == bc.gradient(3)                                  # the Portuguese annex has one concrete deck


def test_an_annex_without_decks_takes_those_of_its_base():
    from eurocodepy import dbase
    dbase.register_annex({"country": "X-B1", "name": "x", "base": "PT", "loads": {}})
    try:
        assert [bc.climate_annex(a) for a in ("PT", "eu", "FR", "X-B1")] == ["PT", "EU", "EU", "PT"] and bc.omegas("X-B1") == (0.8, 0.8)
    finally:
        dbase.unregister_annex("X-B1")
    with pytest.raises(ValueError):
        bc.omegas("X-B1")
