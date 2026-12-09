# Copyright (c) 2024 Paulo Cachim
# SPDX-License-Identifier: MIT
"""Module for Eurocode 8 Seismic Design Response Spectrum calculations.

It includes functions for generating design response spectra,
retrieving national annex parameters, and writing design response spectra to a file.
It also includes classes for representing soil amplification, reference acceleration,
and spectrum shape parameters.
"""
from __future__ import annotations

from typing import TYPE_CHECKING

import numpy as np

from eurocodepy import dbase

if TYPE_CHECKING:                      # for type checkers only, never at runtime
    import pandas as pd

# pandas and matplotlib are imported inside the functions that need them.
# Both were module-level, so importing eurocodepy — which imports ec8, which
# imports this — pulled them into every application using the package, whether
# or not a spectrum was ever calculated. `from __future__ import annotations`
# is what lets the `-> pd.DataFrame` signatures survive without the import.


def get_spec_params(locale: str, code: str, class_imp: str,  # noqa: PLR0914
                    soil: str, zone: str) -> tuple:
    """Get the spectrum parameters.

    Args:
        locale (str): country code (EU, PT)
        code (str):
                CEN-1, CEN-2: standard Eurocode spectrums (EU)
                PT1, PT2, PTA: Portuguese National Annex spectrums (PT)
                (PT1 and PT2, for continent and Madeira, PTA for Azores)
        class_imp (str): importance class  (i, ii, iii, iv)
        soil (str): soil type (A, B, C, D, E)
        zone (str): (1_1, 1_2, 1_3, 1_4, 1_5, 1_6) for "PT-1"
                    (2.1, 2.2, 2.3, 2.4, 2.5) for "PT-2" and "PT-A"
                    (.1g, .2g, .3g, ..., .8g, .9g, 1_0g) for "CEN-1" and "CEN-2"

    Raises:
        ValueError: if locale is not available
        ValueError: if code is not available
        ValueError: if class_imp is not available

    Returns:
        list: soil amplification factor, acceleration, T_B, T_C, T_D

    """
    local = dbase.SeismicLoads["Locale"][locale]

    if code not in local["Types"]:
        msg = f"Code {code} not available for locale {locale}"
        raise ValueError(msg)

    class_imp = str.lower(class_imp)
    if class_imp not in local["ImportanceClass"]:
        msg = f"Class {class_imp} not available for locale {locale}"
        raise ValueError(msg)

    zone = zone.replace(".", "_")
    if zone not in local["a_gR"][code]:
        msg = f"Zone {zone} not available for locale {locale}"
        raise ValueError(msg)

    soil = str.upper(soil)
    if soil not in local["SoilType"]:
        msg = f"Soil {soil} not available for code {code}"
        raise ValueError(msg)

    importance_coef = local["ImportanceCoef"][code][class_imp]
    a_gr = local["a_gR"][code][zone]
    a_g = a_gr * importance_coef

    t_b = local["Spectrum"][code][soil]["T_B"]
    t_c = local["Spectrum"][code][soil]["T_C"]
    t_d = local["Spectrum"][code][soil]["T_D"]
    s_max = local["Spectrum"][code][soil]["S_max"]
    s_min = local["Spectrum"][code][soil]["S_min"]
    ag1 = local["Spectrum"][code][soil]["a_g1"]
    ag2 = local["Spectrum"][code][soil]["a_g2"]
    if a_g <= ag1:
        s_val = s_max
    elif a_g >= ag2:
        s_val = s_min
    else:
        s_val = s_max - (s_max - s_min) * (a_g - ag1) / (ag2 - ag1)
    return s_val, a_g, t_b, t_c, t_d


def seismic_codes() -> dict[str, dict]:
    """The codes of the spectra of every annex that has a seismic action, the recommended ones (EU) first.

    Each code (``"CEN-1"``, ``"PT-1"``...) is an entry ``Codes`` of the seismic data of an
    annex: ``{"locale", "type", "name", "zones", "horizontal", "vertical"}``, with ``type`` the
    key of its tables (``a_gR``, ``Spectrum``, ``ImportanceCoef``, ``avg_ahg``,
    ``VerticalSpectrum``), ``zones`` the zones as they are written (those of ``a_gR`` unless the
    annex lists them) and ``horizontal`` and ``vertical`` the tables of the standard they come from.
    """
    out = {}
    locales = dbase.SeismicLoads["Locale"]
    for locale in sorted(locales, key=lambda c: (c != "EU", c)):
        data = locales[locale]
        for code, info in data.get("Codes", {}).items():
            key = info["type"]
            out[code] = {"locale": locale, "type": key, "name": info.get("name", code),
                         "zones": tuple(info.get("zones") or data["a_gR"][key]),
                         "horizontal": info.get("horizontal", ""), "vertical": info.get("vertical", "")}
    return out


def _code(code: str) -> dict:
    codes = seismic_codes()
    name = str(code).upper()
    if name not in codes:
        msg = f"Unknown spectrum code {code!r}: {', '.join(codes)}"
        raise ValueError(msg)
    return codes[name]


def lower_bound_factor(code: str) -> float:
    """``beta``, the lower bound of the design spectrum (EN 1998-1 sec. 3.2.2.5(4)), of the annex of a code."""
    info = _code(code)
    locales = dbase.SeismicLoads["Locale"]
    return float(locales[info["locale"]].get("beta", locales["EU"]["beta"]))


def soil_parameters(code: str, soil: str) -> dict:
    """``S_max``, ``S_min``, ``a_g1``, ``a_g2``, ``T_B``, ``T_C`` and ``T_D`` of a ground type for a code.

    ``S`` is ``S_max`` for ``ag`` up to ``a_g1``, ``S_min`` from ``a_g2``, linear between.
    """
    info = _code(code)
    table = dbase.SeismicLoads["Locale"][info["locale"]]["Spectrum"][info["type"]]
    soil = str(soil).upper()
    if soil not in table:
        msg = f"Soil {soil} not available for code {code}"
        raise ValueError(msg)
    return dict(table[soil])


def phi_factors(locale: str = "EU") -> dict[str, float]:
    """The factors ``phi`` of EN 1998-1 Table 4.2 (4.2.4(2)), with which the variable loads count in the mass, ``psi_E,i = phi psi_2,i``, of an annex (the recommended ones where it gives none).

    ``roof`` (roofs, and the snow on them), ``correlated`` (categories A to C, stories with correlated occupancies), ``independent`` (A to C, stories independently
    occupied) and ``storage`` (categories D to F and archives).
    """
    table = dbase.SeismicLoads["Locale"]
    return {**table["EU"]["phi"], **table.get(str(locale).strip().upper(), {}).get("phi", {})}


def reference_acceleration(code: str, zone: str) -> float:
    """``agR`` of a zone of a code, in m/s2 (``"2.1"`` and ``"2_1"`` are the same zone)."""
    info = _code(code)
    table = dbase.SeismicLoads["Locale"][info["locale"]]["a_gR"][info["type"]]
    key = str(zone).replace(".", "_")
    if key not in table:
        msg = f"Zone {zone} not available for code {code}: {', '.join(info['zones'])}"
        raise ValueError(msg)
    return float(table[key])


def get_spectrum_parameters(code: str, coef_imp: str, soil: str, zone: str) -> tuple:
    """Get the spectrum parameters.

    Args:
        code (str): a code of :func:`seismic_codes` (CEN-1, CEN-2, PT-1, PT-2, PT-A...)
                CEN-1, CEN-2: standard Eurocode spectrums
                PT-1, PT-2, PT-A: Portuguese National Annex spectrums
                    (PT-1 and PT-2, for continent and Madeira, PT-A for Azores)
        coef_imp (str): importance class (i, ii, iii, iv)
        soil (str): soil type (A, B, C, D, E)
        zone (str): zone (1_1, 1_2, 1_3, 1_4, 1_5, 1_6, 2.1, 2.2, 2.3, 2.4, 2.5, .1g,
            .2g, .3g, .4g, .5g, .6g, .7g, .8g, .9g, 1_0g); a dot and an underscore are the same

    Returns:
        list: soil amplification factor, acceleration, T_B, T_C, T_D

    """
    info = _code(code)
    return get_spec_params(info["locale"], info["type"], coef_imp, soil, zone)


def calc_spectrum(period: float, a_g: float, s_val: float, q: float,  # noqa: PLR0913, PLR0917
            t_b: float, t_c: float, t_d: float, beta: float = 0.2) -> float:
    """Calculate the spectrum value for a given period, T.

    Args:
        period (float): period (s)
        a_g (float): acceleration (m/s2)
        s_val (float): soil amplification factor
        q (float): behaviour factor
        t_b (float): spectrum parameter
        t_c (float): spectrum parameter
        t_d (float): spectrum parameter
        beta (float, optional): the limiting value of the spectrum. Defaults to 0.2.

    Returns:
        float: the spectrum value

    """
    ag_s = a_g * s_val

    if t_b > period:
        spec = ag_s * (2.0 / 3.0 + period / t_b * (2.5 / q - 2.0 / 3.0))
    elif t_c > period:
        spec = ag_s * 2.5 / q
    elif t_d > period:
        # Lower bound is beta*ag (EN 1998-1 eq. 3.15) — without the soil factor S.
        spec = max(ag_s * 2.5 / q * (t_c) / period, beta * a_g)
    else:
        spec = max(ag_s * 2.5 / q * (t_c * t_d) / period**2, beta * a_g)

    return spec


def damping_correction(damping: float = 5.0) -> float:
    """Damping correction factor eta per EN 1998-1 (eq. 3.6).

    Args:
        damping (float): viscous damping ratio in percent. Defaults to 5.0.

    Returns:
        float: eta = sqrt(10 / (5 + damping)), not less than 0.55.

    """
    return max((10.0 / (5.0 + damping)) ** 0.5, 0.55)


def calc_elastic_spectrum(period: float, a_g: float, s_val: float,  # noqa: PLR0913, PLR0917
            t_b: float, t_c: float, t_d: float, damping: float = 5.0) -> float:
    """Elastic horizontal response spectrum Se(T), EN 1998-1 sec. 3.2.2.2.

    Unlike :func:`calc_spectrum` (the *design* spectrum, which uses a behaviour
    factor q and the beta lower bound), this is the *elastic* spectrum and uses
    the damping correction factor eta.

    Args:
        period (float): period (s)
        a_g (float): design ground acceleration (m/s2)
        s_val (float): soil amplification factor
        t_b (float): spectrum parameter
        t_c (float): spectrum parameter
        t_d (float): spectrum parameter
        damping (float, optional): viscous damping ratio (%). Defaults to 5.0.

    Returns:
        float: the elastic spectral acceleration Se (m/s2)

    """
    eta = damping_correction(damping)
    ag_s = a_g * s_val

    if period < t_b:
        return ag_s * (1.0 + period / t_b * (eta * 2.5 - 1.0))
    if period < t_c:
        return ag_s * eta * 2.5
    if period < t_d:
        return ag_s * eta * 2.5 * (t_c / period)
    return ag_s * eta * 2.5 * (t_c * t_d / period ** 2)


def get_vertical_spectrum_parameters(code: str, coef_imp: str, zone: str) -> tuple:
    """Get the parameters of the vertical elastic spectrum, EN 1998-1 sec. 3.2.2.3.

    ``avg/ag``, ``T_B``, ``T_C`` and ``T_D`` are those of the annex of the code (``vertical``
    of :func:`seismic_codes`: Table 3.4 for CEN-1 and CEN-2, Table NA-3.4 of the Portuguese
    annex for PT-1, PT-2 and PT-A). The vertical spectrum has no soil factor.

    Args:
        code (str): a code of :func:`seismic_codes` with a vertical spectrum
        coef_imp (str): importance class (i, ii, iii, iv)
        zone (str): zone, as :func:`get_spectrum_parameters` takes it

    Returns:
        tuple: a_vg (m/s2, with the importance factor), T_B, T_C, T_D

    Raises:
        ValueError: if the code has no vertical spectrum

    """
    codes = seismic_codes()
    info = codes.get(str(code).upper())
    local = dbase.SeismicLoads["Locale"][info["locale"]] if info else {}
    key = info["type"] if info else None
    if key not in local.get("VerticalSpectrum", {}) or key not in local.get("avg_ahg", {}):
        msg = f"Code {code} has no vertical spectrum: {', '.join(codes)}"
        raise ValueError(msg)
    _, a_g, *_ = get_spectrum_parameters(code, coef_imp, "A", zone)
    shape = local["VerticalSpectrum"][key]
    return a_g * local["avg_ahg"][key], shape["T_B"], shape["T_C"], shape["T_D"]


def calc_vertical_elastic_spectrum(period: float, a_vg: float,  # noqa: PLR0913, PLR0917
            t_b: float, t_c: float, t_d: float, damping: float = 5.0) -> float:
    """Elastic vertical response spectrum Sve(T), EN 1998-1 eqs. (3.8) to (3.11).

    Args:
        period (float): period (s)
        a_vg (float): design ground acceleration in the vertical direction (m/s2)
        t_b (float): spectrum parameter
        t_c (float): spectrum parameter
        t_d (float): spectrum parameter
        damping (float, optional): viscous damping ratio (%). Defaults to 5.0.

    Returns:
        float: the elastic vertical spectral acceleration Sve (m/s2)

    """
    eta = damping_correction(damping)
    if period < t_b:
        return a_vg * (1.0 + period / t_b * (eta * 3.0 - 1.0))
    if period < t_c:
        return a_vg * eta * 3.0
    if period < t_d:
        return a_vg * eta * 3.0 * (t_c / period)
    return a_vg * eta * 3.0 * (t_c * t_d / period ** 2)


def calc_vertical_spectrum(period: float, a_vg: float, q: float,  # noqa: PLR0913, PLR0917
            t_b: float, t_c: float, t_d: float, beta: float = 0.2) -> float:
    """Design vertical spectrum, EN 1998-1 sec. 3.2.2.5(5).

    The design spectrum of eqs. (3.13) to (3.16) with ``a_vg`` in place of ``a_g`` and
    ``S`` = 1.0. Sec. 3.2.2.5(6): ``q`` should in general not exceed 1.5.

    Args:
        period (float): period (s)
        a_vg (float): design ground acceleration in the vertical direction (m/s2)
        q (float): behaviour factor
        t_b (float): spectrum parameter
        t_c (float): spectrum parameter
        t_d (float): spectrum parameter
        beta (float, optional): the lower bound factor. Defaults to 0.2.

    Returns:
        float: the design vertical spectral acceleration (m/s2)

    """
    return calc_spectrum(period, a_vg, 1.0, q, t_b, t_c, t_d, beta)


def get_elastic_spectrum_user(  # noqa: PLR0913, PLR0917
    a_g: float,
    s_val: float,
    t_b: float,
    t_c: float,
    t_d: float,
    damping: float = 5.0,
    t_max: float = 4.0,
) -> pd.DataFrame:
    """Generate the elastic response spectrum Se(T) as a DataFrame.

    Args:
        a_g (float): design ground acceleration (m/s2)
        s_val (float): soil amplification factor
        t_b (float): spectrum parameter
        t_c (float): spectrum parameter
        t_d (float): spectrum parameter
        damping (float, optional): viscous damping ratio (%). Defaults to 5.0.
        t_max (float, optional): largest period to tabulate (s). Defaults to 4.0.

    Returns:
        pd.DataFrame: columns "period" and "value".

    """
    import pandas as pd
    periods = np.linspace(0.0, t_b, 10, endpoint=False)
    periods = np.append(periods, np.linspace(t_b, t_c, 10, endpoint=False))
    periods = np.append(periods, np.linspace(t_c, t_d, 10, endpoint=False))
    periods = np.append(periods, np.linspace(t_d, t_max, 30))

    value = [calc_elastic_spectrum(T, a_g, s_val, t_b, t_c, t_d, damping)
             for T in periods]

    spec = pd.DataFrame({"period": periods, "value": value})
    spec.attrs["name"] = (
        "elastic_t_b_" + str(t_b) + "_t_c_" + str(t_c) +
        "_t_d_" + str(t_d) + "_xi_" + str(damping)
    )
    spec.attrs["S"] = s_val
    spec.attrs["a_g"] = round(a_g, 5)
    spec.attrs["damping"] = damping
    return spec


def get_spectrum_ec8(locale: str, code: str, imp_class: str, soil: str, zone: str,  # noqa: PLR0913, PLR0917
                behaviour: float) -> pd.DataFrame:
    """Generate the spectrum DataFrame for the given parameters.

    Args:
        locale (str): country code (EU, PT)
        code (str): the code of the spectrum (CEN-1, CEN-2, PT-1, PT-2, PT-A)
        imp_class (str): importance class (I, II, III, IV)
        soil (str): type of soil (A, B, C, D, E)
        zone (str): seismic zone
        behaviour (float): behaviour factor

    Returns:
        pd.DataFrame: the spectrum DataFrame

    """
    import pandas as pd
    txt = (
        code + "_" + imp_class + "_" + soil + "_"
        + str.replace(zone, "_", ".") + "_" + str(behaviour)
    )

    s_val, a_g, t_b, t_c, t_d = get_spec_params(locale, code, imp_class, soil, zone)

    perds = np.linspace(0.0, t_b, 10, endpoint=False)
    perds = np.append(perds, np.linspace(t_b, t_c, 10, endpoint=False))
    perds = np.append(perds, np.linspace(t_c, t_d, 10, endpoint=False))
    perds = np.append(perds, np.linspace(t_d, 10, 30))

    value = [calc_spectrum(T, a_g, s_val, behaviour, t_b, t_c, t_d, 0.2) for T in perds]
    data = {"period": perds,
            "value": value}

    spec = pd.DataFrame(data)
    spec.attrs["name"] = txt
    spec.attrs["S"] = s_val
    spec.attrs["a_g"] = a_g
    spec.attrs["q"] = str(behaviour)

    return spec


def get_spectrum_user(  # noqa: PLR0913, PLR0917
    a_g: float,
    s_val: float,
    q: float,
    t_b: float,
    t_c: float,
    t_d: float,
    beta: float = 0.2,
) -> pd.DataFrame:
    """Generate the spectrum DataFrame for the given parameters.

    Args:
        a_g (float): acceleration (m/s2)
        s_val (float): soil amplification factor
        q (float): behaviour factor
        t_b (float): spectrum parameter
        t_c (float): spectrum parameter
        t_d (float): spectrum parameter
        beta (float, optional): the limiting value of the spectrum. Defaults to 0.2.

    Returns:
        pd.DataFrame: _description_

    """
    import pandas as pd
    txt = (
        "t_b_" + str(t_b) + "_t_c_" + str(t_c) +
        "_t_d_" + str(t_d) + "_b_" + str(beta)
        )

    periods = np.linspace(0.0, t_b, 10, endpoint=False)
    periods = np.append(periods, np.linspace(t_b, t_c, 10, endpoint=False))
    periods = np.append(periods, np.linspace(t_c, t_d, 10, endpoint=False))
    periods = np.append(periods, np.linspace(t_d, 10, 30))

    value = [calc_spectrum(T, a_g, s_val, q, t_b, t_c, t_d, beta) for T in periods]
    data = {"period": periods,
            "value": value}

    spec = pd.DataFrame(data)
    spec.attrs["name"] = txt
    spec.attrs["S"] = s_val
    spec.attrs["a_g"] = round(a_g, 5)
    spec.attrs["q"] = q

    return spec


def write_spectrum_ec8(spectrum: pd.DataFrame, filename: str | None = None,
                        separator: str = ",") -> None:
    """Generate a text file with the spectrum data.

    Args:
        spectrum (pd.DataFrame): a pandas DataFrame with the
        spectrum data (columns: period, value)
        filename (str | None): the filename to use when saving the spectrum data
            (if None, a default is used)
        separator (str): a string with the separator to be used in the text file

    """
    import pandas as pd
    # separator was defined as " " (space) for SAP2000 compatibility.
    # any other can be used
    if filename is None:
        filename = "spectrum_" + spectrum.attrs["name"] + ".csv"

    spectrum.to_csv(filename, index=False, sep=separator)


def draw_spectrum_ec8(spectrum: pd.DataFrame, save: bool = False,  # noqa: FBT001, FBT002
            filename: str | None = None, show: bool = True) -> None:  # noqa: FBT001, FBT002
    """Draw the spectrum using matplotlib.

    Args:
        spectrum (pd.DataFrame): a pandas DataFrame with the
            spectrum data (columns: period, value)
        save (bool): whether to save the plot as an image file
        filename (str | None): the filename to use when saving the plot
            (if None, a default is used)
        show (bool): whether to display the plot window

    """
    import matplotlib.pyplot as plt

    # plot the spectrum
    plt.plot(spectrum["period"].to_numpy(), spectrum["value"].to_numpy())
    s = (
        spectrum.attrs["name"]
        + ":    S=" + str(round(spectrum.attrs["S"], 3))
        + " a_g=" + str(round(spectrum.attrs["a_g"], 3))
        + " q=" + str(spectrum.attrs["q"])
    )
    plt.title(s)
    plt.xlabel("Period (s)")
    plt.ylabel("Spectrum value (m/s2)")
    if save:
        if filename is None:
            filename = s + ".png"
        plt.savefig(filename, dpi=300, bbox_inches="tight")
    if show:
        plt.show()
