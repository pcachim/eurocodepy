"""The probability factor cprob of EN 1991-1-4 §4.2(2)P."""
import pytest

from eurocodepy.ec1.wind import c_prob, c_prob_of


def test_fifty_years_is_one():
    assert c_prob(0.02) == pytest.approx(1.0)
    assert c_prob_of(50, "EU") == pytest.approx(1.0) and c_prob_of(50, "PT") == pytest.approx(1.0)


def test_recommended_values_of_a_longer_and_a_shorter_return_period():
    # K = 0.2, n = 0.5, by hand: T = 100: sqrt((1 + 0.2 x 4.600) / (1 + 0.2 x 3.902)) = 1.0385; T = 10: sqrt(1.4501 / 1.7804) = 0.9025
    assert c_prob_of(100, "EU") == pytest.approx(1.0385, abs=1e-3)
    assert c_prob_of(10, "EU") == pytest.approx(0.9025, abs=1e-3)
    assert c_prob_of(10, "EU") < 1.0 < c_prob_of(100, "EU")


def test_the_portuguese_parameters_differ_from_the_recommended_ones():
    assert c_prob_of(100, "PT") != pytest.approx(c_prob_of(100, "EU"))        # K = 0.11, n = 1.0


def test_wrong_inputs():
    for bad in (0.0, 1.0, -0.1):
        with pytest.raises(ValueError):
            c_prob(bad)
    with pytest.raises(ValueError):
        c_prob_of(1.0)
