"""Orography factor of EN 1991-1-4 Annex A."""
import pytest

from eurocodepy.ec1.wind import c_o


def test_downwind_of_a_hill_depends_on_x_over_ld():
    H, z = 20.0, 10.0
    near = c_o(z, 50.0, H, Lu=100.0, Ld=200.0)           # x/Ld = 0.25
    far = c_o(z, 75.0, H, Lu=100.0, Ld=300.0)           # the same x/Ld, the same z/Le
    assert near == pytest.approx(far) and 1.0 < near < c_o(z, 0.0, H, Lu=100.0, Ld=200.0)
    assert c_o(z, 450.0, H, Lu=100.0, Ld=200.0) == 1.0     # beyond 2 Ld
    assert c_o(z, 0.0, 4.0, Lu=100.0) == 1.0               # too gentle
