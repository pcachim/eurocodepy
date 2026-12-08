"""The vertical spectrum of EN 1998-1 (sec. 3.2.2.3 and 3.2.2.5(5)), Table 3.4 and Table NA-3.4 of the Portuguese annex."""
import pytest

from eurocodepy import dbase
from eurocodepy.ec8 import (
    calc_spectrum,
    calc_vertical_elastic_spectrum,
    calc_vertical_spectrum,
    get_spectrum_parameters,
    get_vertical_spectrum_parameters,
)


@pytest.mark.parametrize(("code", "zone", "ratio", "tb", "tc", "td"), [
    ("CEN-1", ".3g", 0.90, 0.05, 0.15, 1.0),         # Table 3.4
    ("CEN-2", ".3g", 0.45, 0.05, 0.15, 1.0),
    ("PT-1", "1_1", 0.75, 0.05, 0.25, 1.0),          # Table NA-3.4
    ("PT-2", "2.1", 0.95, 0.05, 0.15, 1.0),
    ("PT-A", "2.1", 0.95, 0.05, 0.15, 1.0),
])
def test_parameters(code, zone, ratio, tb, tc, td):
    _, a_g, *_ = get_spectrum_parameters(code, "iii", "C", zone)
    a_vg, t_b, t_c, t_d = get_vertical_spectrum_parameters(code, "iii", zone)
    assert a_vg == pytest.approx(ratio * a_g)          # with the importance factor, without the soil factor
    assert (t_b, t_c, t_d) == (tb, tc, td)


def test_the_ratio_of_cen_is_that_of_table_3_4():
    assert dbase.SeismicLoads["Locale"]["EU"]["avg_ahg"] == {"CEN_1": 0.9, "CEN_2": 0.45}


def test_elastic_branches():
    a_vg, tb, tc, td = 2.0, 0.05, 0.15, 1.0
    assert calc_vertical_elastic_spectrum(0.0, a_vg, tb, tc, td) == pytest.approx(a_vg)
    assert calc_vertical_elastic_spectrum(0.1, a_vg, tb, tc, td) == pytest.approx(3.0 * a_vg)            # plateau 3.0
    assert calc_vertical_elastic_spectrum(0.5, a_vg, tb, tc, td) == pytest.approx(3.0 * a_vg * tc / 0.5)
    assert calc_vertical_elastic_spectrum(2.0, a_vg, tb, tc, td) == pytest.approx(3.0 * a_vg * tc * td / 4.0)
    assert calc_vertical_elastic_spectrum(0.1, a_vg, tb, tc, td, damping=10.0) < 3.0 * a_vg


def test_design_is_the_horizontal_with_avg_and_s_one():
    for t in (0.0, 0.03, 0.1, 0.5, 2.0, 4.0):
        assert calc_vertical_spectrum(t, 2.0, 1.5, 0.05, 0.15, 1.0) == pytest.approx(calc_spectrum(t, 2.0, 1.0, 1.5, 0.05, 0.15, 1.0))


def test_unknown_code():
    with pytest.raises(ValueError, match="no vertical spectrum"):
        get_vertical_spectrum_parameters("XX-1", "ii", ".3g")
