"""Monopitch and duopitch roofs: EN 1991-1-4 Tables 7.3a, 7.3b, 7.4a and 7.4b (NP EN 1991-1-4:2010) and Figs. 7.7 and 7.8."""
import pytest

from eurocodepy.ec1.wind import pitched as p


def test_the_tables_at_their_own_angles():
    assert p.roof_cpe("mono_0", 15, (-1,)) == {"F": (-0.9, -2.0), "G": (-0.8, -1.5), "H": (-0.3, -0.3)}
    assert p.roof_cpe("mono_0", 15, (1,)) == {"F": (0.2, 0.2), "G": (0.2, 0.2), "H": (0.2, 0.2)}
    assert p.roof_cpe("mono_180", 30) == {"F": (-1.1, -2.3), "G": (-0.8, -1.5), "H": (-0.8, -0.8)}
    assert p.roof_cpe("mono_90", 15)["Fup"] == (-2.4, -2.9) and p.roof_cpe("mono_90", 15)["Flow"] == (-1.6, -2.4)
    assert p.roof_cpe("duo_0", 30, (-1, -1)) == {"F": (-0.5, -1.5), "G": (-0.5, -1.5), "H": (-0.2, -0.2), "I": (-0.4, -0.4), "J": (-0.5, -0.5)}
    assert p.roof_cpe("duo_0", 30, (1, 1))["H"] == (0.4, 0.4) and p.roof_cpe("duo_0", 30, (1, 1))["J"] == (0.0, 0.0)
    assert p.roof_cpe("duo_0", -15) == {"F": (-2.5, -2.8), "G": (-1.3, -2.0), "H": (-0.9, -1.2), "I": (-0.5, -0.5), "J": (-0.7, -1.2)}
    assert p.roof_cpe("duo_90", -45)["I"] == (-0.9, -1.2) and p.roof_cpe("duo_90", 75) == {"F": (-1.1, -1.5), "G": (-1.2, -2.0), "H": (-0.8, -1.0), "I": (-0.5, -0.5)}


def test_interpolation_between_values_of_the_same_sign():
    v = p.roof_cpe("mono_0", 10, (-1,))                          # between 5 and 15 degrees
    assert v["F"] == (pytest.approx(-1.3), pytest.approx(-2.25)) and v["H"][0] == pytest.approx(-0.45)
    assert p.roof_cpe("mono_0", 10, (1,))["F"] == (pytest.approx(0.1), pytest.approx(0.1))
    assert p.roof_cpe("duo_0", -10, (-1, -1))["H"] == (pytest.approx(-0.85), pytest.approx(-1.2))       # -15 to -5


def test_the_arrangements():
    assert p.variants("mono_0", 15) == [(-1,), (1,)]
    assert p.variants("mono_0", 60) == [(1,)] and p.variants("mono_0", 50) == [(1,)]       # no negative values above 45 degrees
    assert p.variants("mono_180", 15) == [(-1,)] and p.variants("mono_90", 15) == [(-1,)]
    assert sorted(p.variants("duo_0", 15)) == [(-1, -1), (-1, 1), (1, -1), (1, 1)]          # note 1: four cases
    assert p.variants("duo_0", -30) == [(-1, -1)]
    assert sorted(p.variants("duo_0", -5)) == [(-1, -1), (-1, 1)]                           # F, G, H have one value at -5: the I, J signs only
    assert sorted(p.variants("duo_0", 5)) == [(-1, -1), (-1, 1), (1, -1), (1, 1)]          # I has -0.6 in both, J has +0.2 and -0.6: only J changes with its sign
    assert p.variants("duo_0", 60) == [(1, -1)] and p.variants("duo_90", 20) == [(-1,)]


def test_the_range_and_the_flat_roof():
    for kind, alpha in (("mono_0", 3), ("mono_0", 80), ("duo_0", 0), ("duo_0", -4.9), ("duo_90", -50), ("duo_0", 76)):
        with pytest.raises(ValueError):
            p.roof_cpe(kind, alpha)
    with pytest.raises(ValueError):
        p.roof_cpe("nothing", 15)
    with pytest.raises(ValueError):
        p.roof_cpe("duo_0", 15, (1,))                                                      # two signs needed


def _area(zones):
    return sum((s1 - s0) * (t1 - t0) for _, s0, s1, t0, t1 in zones)


def test_the_zones_cover_the_roof():
    b, d, h = 20.0, 12.0, 6.0                                                              # e = min(20, 12) = 12
    for kind in ("mono_0", "mono_180", "mono_90"):
        assert _area(p.mono_roof_zones(kind, b, d, h)) == pytest.approx(b * d)
    assert _area(p.duo_roof_zones("duo_90", b, d, h)) == pytest.approx(b * d)
    assert _area(p.duo_roof_zones("duo_0", b, d, h, ridge=5.0)) == pytest.approx(b * d)
    z = {n: (s0, s1, t0, t1) for n, s0, s1, t0, t1 in p.duo_roof_zones("duo_0", b, d, h, ridge=5.0) if n in "HJI"}
    assert z["H"] == (pytest.approx(1.2), 5.0, 0.0, b) and z["J"] == (5.0, pytest.approx(6.2), 0.0, b) and z["I"] == (pytest.approx(6.2), d, 0.0, b)
    zs = p.mono_roof_zones("mono_90", b, d, h)
    assert [x for x in zs if x[0] == "Flow"][0][3:] == (0.0, 3.0) and [x for x in zs if x[0] == "Fup"][0][3:] == (17.0, 20.0)
    assert [x for x in zs if x[0] == "I"][0][1] == pytest.approx(6.0)                      # e / 2
