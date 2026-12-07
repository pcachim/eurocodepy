# Copyright (c) 2024 Paulo Cachim
# SPDX-License-Identifier: MIT

"""EN 1991-1-5 - uniform temperature of buildings (§5).

The values are those of a national annex (``data/national_annexes``); only the
Portuguese one has them for now. Temperatures in °C, altitude in m.
"""
from eurocodepy import dbase


def thermal_parameters(locale: str = "PT") -> dict:
    """``T0``, ``colour``, ``interior`` and ``altitude_correction`` of an annex.

    Raises:
        KeyError: the annex has no thermal values.

    """
    table = dbase.Loads["Thermal"]["locale"]
    key = locale.strip().upper()
    if key not in table:
        msg = f"No thermal values for {locale!r}; expected one of {sorted(table)}"
        raise KeyError(msg)
    return table[key]


def altitude_correction(altitude: float, locale: str = "PT") -> tuple[float, float]:
    """What is taken from the maximum and the minimum air temperature at ``altitude``."""
    c = thermal_parameters(locale)["altitude_correction"]
    steps = int(max(altitude, 0.0) / c["step"] + 0.5)
    return c["max"] * steps, c["min"] * steps


def uniform_temperature_change(t_in: float, t_out: float, t0: float) -> float:
    """``dTu = T - T0`` with ``T = (t_in + t_out) / 2`` (EN 1991-1-5 §5.2)."""
    return (t_in + t_out) / 2 - t0
