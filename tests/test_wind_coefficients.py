"""EN 1991-1-4 §7.2, against Tables 7.1 and 7.2 and Figures 7.4 to 7.6."""
import pytest

from eurocodepy.ec1.wind import coefficients as c


def test_walls():
    w = c.wall_cpe(1.0)
    assert [w[z][0] for z in "ABCDE"] == [-1.2, -0.8, -0.5, 0.8, -0.5]
    assert w["A"][1] == -1.4 and w["B"][1] == -1.1 and w["D"][1] == 1.0
    assert c.wall_cpe(0.1)["D"][0] == 0.7 and c.wall_cpe(0.1)["E"][0] == -0.3
    assert c.wall_cpe(8.0)["E"][0] == -0.7 and c.wall_cpe(3.0)["E"][0] == pytest.approx(-0.6)


def test_flat_roof_and_area():
    r = c.flat_roof_cpe()
    assert (r["F"], r["G"], r["H"], r["I"]) == ((-1.8, -2.5), (-1.2, -2.0), (-0.7, -1.2), (0.2, 0.2))
    assert c.flat_roof_cpe(0.05, -1)["F"] == (-1.4, -2.0) and c.flat_roof_cpe(0.05, -1)["I"] == (-0.2, -0.2)
    assert c.cpe_area(-2.5, -1.8, 10) == -1.8 and c.cpe_area(-2.5, -1.8, 0.5) == -2.5
    assert c.default_cpi() == (0.2, -0.3)
    assert [c.correlation_factor(x) for x in (0.5, 3.0, 6.0)] == pytest.approx([0.85, 0.925, 1.0])


def test_zones():
    assert c.windward_strips(8, 10) == [(0, 8, 8)]
    assert c.windward_strips(15, 10) == [(0, 10, 10), (10, 15, 15)]
    assert c.windward_strips(35, 10) == [(0, 10, 10), (10, 17.5, 17.5), (17.5, 25, 25), (25, 35, 35)]
    assert c.side_wall_zones(b=20, d=30, h=5) == [("A", 0, 2), ("B", 2, 10), ("C", 10, 30)]
    assert c.side_wall_zones(b=20, d=6, h=5) == [("A", 0, 2), ("B", 2, 6)]
    assert c.side_wall_zones(b=20, d=2, h=5) == [("A", 0, 2)]
    roof = c.flat_roof_zones(b=20, d=30, h=5)                       # e = 10
    assert [z[0] for z in roof] == ["F", "G", "F", "H", "I"]
    assert roof[1] == ("G", 0, 1, 2.5, 17.5) and roof[4] == ("I", 5, 30, 0, 20)
    assert sum((s1 - s0) * (t1 - t0) for _, s0, s1, t0, t1 in roof) == pytest.approx(600)
