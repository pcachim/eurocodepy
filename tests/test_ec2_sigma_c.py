"""The parabola-rectangle of EN 1992-1-1 (3.17)-(3.18) (``ec2.materials.sigma_c``)."""
import numpy as np
import pytest

from eurocodepy.ec2.materials import ConcreteStressCurve, get_concrete, sigma_c

PR = ConcreteStressCurve.ParaboleRectangle


@pytest.mark.parametrize("grade", ["C30/37", "C50/60", "C70/85", "C90/105"])
def test_the_parabola_rectangle_of_every_class(grade):
    c = get_concrete(grade)
    eps = np.linspace(0.0, c.eps_c2, 11)
    expected = c.fcd * (1.0 - (1.0 - eps / c.eps_c2) ** c.n)
    assert np.allclose(sigma_c(eps, c, PR), expected)
    assert float(sigma_c(c.eps_c2, c, PR)) == pytest.approx(c.fcd)                   # it reaches fcd at eps_c2, the slope 0 there
    assert float(sigma_c(0.5 * (c.eps_c2 + c.eps_cu2), c, PR)) == pytest.approx(c.fcd)
    assert float(sigma_c(1.01 * c.eps_cu2, c, PR)) == 0.0
    assert float(sigma_c(-0.5, c, PR)) == 0.0                                          # no tension


def test_up_to_c50_it_is_the_usual_parabola():
    c = get_concrete("C30/37")
    assert c.n == pytest.approx(2.0)
    x = 0.4
    assert float(sigma_c(x * c.eps_c2, c, PR)) == pytest.approx(c.fcd * (2 * x - x * x))
