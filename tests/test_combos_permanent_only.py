"""The combinations of a structure with permanent loads only: one of each kind, no error."""
from eurocodepy.ec1.combos import Load, Loads, LoadType


def test_sls_with_permanent_loads_only():
    loads = Loads()
    loads.add(Load("G", LoadType.PERMANENT, 1.0, 1.35, 0.0, 0.0, 0.0))
    found = loads.get_SLS_combos()
    assert sorted(found) == ["SLS-FR: +1.00_G", "SLS-K: +1.00_G", "SLS-QP: +1.00_G"]


def test_uls_with_permanent_loads_only():
    loads = Loads()
    loads.add(Load("G", LoadType.PERMANENT, 1.0, 1.35, 0.0, 0.0, 0.0))
    assert list(loads.get_ULS_combos()) == ["ULS: +1.35_G"]


def test_nothing_gives_nothing():
    assert not Loads().get_SLS_combos() and not Loads().get_ULS_combos()
