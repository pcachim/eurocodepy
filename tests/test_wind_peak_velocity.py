"""The peak velocity and the peak velocity pressure of EN 1991-1-4 agree."""
import pytest

from eurocodepy.ec1.wind import q_p, v_p


def test_the_pressure_of_the_peak_velocity_is_qp():
    args = (10.0, 30.0, 2.0, 0.05)
    vp = v_p(*args, 1.0067, 1.0)
    assert 0.5 * 1.25 * vp**2 == pytest.approx(q_p(*args, 1.0067, 1.0))
    assert vp == pytest.approx(46.0, abs=0.1)
