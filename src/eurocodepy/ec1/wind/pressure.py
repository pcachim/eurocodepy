from math import log10, log, exp, sqrt


# z0 = {"EU": {"0": 0.003, "I": 0.01, "II": 0.05, "III": 0.3, "IV": 1},
#       "PT": {"I": 0.005, "II": 0.05, "III": 0.3, "IV": 1}}
# zmin = {"EU": {"0": 1, "I": 1, "II": 2, "III": 5, "IV": 10},
#         "PT": {"I": 1, "II": 3, "III": 8, "IV": 15}}

# zz0 = z0["EU"]
# zzmin = zmin["EU"]


def s_coef(x: float, z: float, H: float, Lu: float, Ld: float = 1000) -> float:
    """Calculate coefficient s.

    Args:
        x (float): horizontal distance
        z (float): vertical distance
        H (float): height of the hill/cliff
        Lu (float): length of the hill/cliff
        Ld (float, optional): length of the cliff. Defaults to 1000, meaning is a cliff.

    Returns:
        float: _description_

    """
    phi0 = H / Ld
    phi = H / Lu

    if phi < 0.05: return 0.0
    orography_type = "hill" if phi0 > 0.05 else "cliff"

    Le = H/0.3 if phi >= 0.3 else Lu
    x_Lu = x/Lu
    z_Le = z/Le

    s = 0.0
    if x_Lu <= 0:
        if -1.5 < x_Lu and z_Le < 2:
            A = (
                0.1552 * z_Le**4 - 0.8575 * z_Le**3 +
                1.8133 * z_Le**2 - 1.9115 * z_Le + 1.0124
                )
            B = 0.3542 * z_Le**2 - 1.0577 * z_Le + 2.6456
            s = A * exp(B * x_Lu)
        elif x_Lu < -1.5 or z_Le >= 2:
            s = 0.0
    elif orography_type == "hill":
        x_Ld = x/Ld
        if x_Ld < 2 and z_Le < 2:
            A = (
                0.1552 * z_Le**4 - 0.8575 * z_Le**3 +
                1.8133 * z_Le**2 - 1.9115 * z_Le + 1.0124
            )
            B = -0.3056 * z_Le**2 + 1.0212 * z_Le - 1.7637
            s = A * exp(B * x_Ld)
        elif x_Ld >= 2 or z_Le >= 2:
            s = 0.0
    else:  # orography_type == 'cliff'
        x_Le = x/Le
        z_Le = max(z_Le, 0.1)
        if (0.1 < x_Le < 3.5) and (z_Le < 2):
            logzle = log10(z_Le)
            A = -1.3420*logzle**3 -0.8222 * logzle**2 + 0.4609 * logzle - 0.0791
            B = -1.0196*logzle**3 -0.8910 * logzle**2 + 0.5343 * logzle - 0.1156
            C = 0.8030*logzle**3 + 0.4236 * logzle**2 - 0.5738 * logzle + 0.1606
            logxle = log10(x/Le)
            s = A*logxle**2 + B*logxle + C
        elif (0.1 >= x_Le) and (z_Le < 2):
            s1 = (
                0.1552 * z_Le**4
                - 0.8575 * z_Le**3
                + 1.8133 * z_Le**2
                - 1.9115 * z_Le
                + 1.0124
            )
            logzle = log10(z_Le)
            A = -1.3420 * logzle**3 - 0.8222 * logzle**2 + 0.4609 * logzle - 0.0791
            B = -1.0196 * logzle**3 - 0.8910 * logzle**2 + 0.5343 * logzle - 0.1156
            C =  0.8030 * logzle**3 + 0.4236 * logzle**2 - 0.5738 * logzle + 0.1606
            logxle = log10(0.1 / Le)
            s2 = A * logxle**2 + B * logxle + C
            s = s1 + x_Le*(s2 - s1) / 0.1
        elif x_Le >= 3.5 or z_Le >= 2:
            s = 0.0

    return s


def c_o(z: float, x: float=0, H: float = 0, Lu: float = 10, Ld: float = 1000) -> float:
    """Calculate the orography factor.

    Args:
        z (float): vertical distance
        x (float, optional): horizontal distance. Defaults to 0.
        H (float, optional): height of the hill/cliff. Defaults to 0.
        Lu (float, optional): length of the hill/cliff. Defaults to 10.
        Ld (float, optional): length of the cliff. Defaults to 1000, meaning it's a cliff.

    Returns:
        float: orography factor

    """
    phi = H/Lu
    if phi < 0.05: return 1.0
    s = s_coef(x, z, H, Lu, Ld)
    return 1.0 + 2.0 * s * phi if phi < 0.3 else 1.0 + 0.6 * s


def k_r(z_0: float, z_0II: float = 0.05) -> float:
    """Terrain factor ``k_r = 0.19 (z_0 / z_0,II)^0.07`` (EN 1991-1-4 eq. 4.5)."""
    return 0.19 * ((z_0 / z_0II) ** 0.07)


def wind_parameters(locale: str = "EU") -> dict:
    """The wind values of an annex (``base_velocity``, ``terrain``, ``cprob``, ``k_I``, ``c_dir``,
    ``c_season``); the recommended ones where it gives none."""
    from eurocodepy import dbase
    table = dbase.Loads["Wind"]["locale"]
    return {**table["EU"], **table.get(str(locale).strip().upper(), {})}


def c_r(z: float, z_min: float, z_0: float, z_0II: float) -> float:
    """Calculate the roughness factor.

    Args:
        z (float): vertical distance.
        z_min (float, optional): minimum height.
        z_0 (float, optional): roughness length.
        z_0II (float, optional): roughness length for terrain II.

    Returns:
        float: the roughness factor

    """
    zeff = z if z >= z_min else z_min
    return k_r(z_0, z_0II) * log(zeff/z_0)


def c_prob(p: float, K: float = 0.2, n: float = 0.5) -> float:
    """The probability factor ``cprob = ((1 - K ln(-ln(1 - p))) / (1 - K ln(-ln 0.98)))^n`` (EN 1991-1-4 §4.2(2)P, expression 4.2, note 2) of an annual probability of
    exceedance ``p`` (1 / the return period; 0.02 for 50 years gives 1). ``K`` and ``n`` are national parameters (recommended 0.2 and 0.5)."""
    from math import log
    if not 0.0 < p < 1.0:
        msg = f"the annual probability of exceedance must be between 0 and 1, not {p}"
        raise ValueError(msg)
    base = 1.0 - K * log(-log(0.98))
    return ((1.0 - K * log(-log(1.0 - p))) / base) ** n


def c_prob_of(return_period: float, locale: str = "EU") -> float:
    """``cprob`` of a return period in years (50 years: 1) with the ``K`` and ``n`` of an annex (``wind_parameters(locale)["cprob"]``)."""
    if return_period <= 1.0:
        msg = f"the return period must be over 1 year, not {return_period}"
        raise ValueError(msg)
    given = wind_parameters(locale)["cprob"]
    return c_prob(1.0 / return_period, given["K"], given["n"])


def v_b(vb_0: float, c_season: float=1.0, c_dir: float=1.0) -> float:
    """Calculate the basic wind velocity.

    Args:
        vb_0 (float): fundamental value of the basic wind velocity
        c_season (float, optional): seasonal factor. Defaults to 1.0.
        c_dir (float, optional): directional factor. Defaults to 1.0.

    Returns:
        float: basic wind velocity

    """
    return c_season * c_dir * vb_0


def v_m(z: float, vb: float, cr: float, co: float) -> float:
    """Calculate the mean wind velocity, vm(z), at a height z above the terrain.

    Depends on the terrain roughness and orography and on the basic wind velocity.

    Args:
        z (float): vertical distance
        vb (float): basic wind velocity
        cr (float): terrain roughness factor.
        co (float): orography factor.

    Returns:
        float: mean wind velocity, vm(z)

    """
    return cr * co * vb


def I_v(z: float, z_min: float, z_0: float, co: float, k_I: float = 1) -> float:
    """Calculate the turbulence intensity, Iv(z), at height z.

    It is defined as the standard deviation of the turbulence divided by the mean wind velocity.

    Args:
        z (float): vertical distance
        z_min (float, optional): minimum height.
        z_0 (float, optional): roughness length.
        co (float): orography factor.
        k_I (float, optional): turbulence intensity factor. Defaults to 1.

    Returns:
        float: turbulence intensity

    """
    zeff = max(z, z_min)
    Iv = k_I / co / log(zeff/z_0)
    return Iv


def v_p(z: float, vb: float, z_min: float, z_0: float, cr: float, co: float, k_I:float=1) -> float:
    """Calculate the peak velocity, vp(z), at height z.

    which includes mean and short-term velocity fluctuations.

    Args:
        z (float): vertical distance
        vb (float): fundamental value of the basic wind velocity
        z_min (float, optional): minimum height.
        z_0 (float, optional): roughness length.
        cr (float): terrain roughness factor.
        co (float): orography factor.
        k_I (float, optional): turbulence intensity factor. Defaults to 1.

    Returns:
        float: peak velocity [m/s], the one whose pressure 0.5 rho vp^2 is qp(z)

    """
    v = cr * co * vb
    zeff = max(z, z_min)
    Iv = k_I / co / log(zeff / z_0)
    vp = sqrt(1.0 + 7 * Iv) * v
    return vp


def q_p(z: float, vb: float, z_min: float, z_0: float, cr: float, co: float,
        rho: float=1.25, k_I: float = 1) -> float:
    """Calculate the peak velocity pressure, qp(z), at height z.

    Peak velocity includes mean and short-term velocity fluctuations.

    Args:
        z (float): vertical distance.
        vb (float): fundamental value of the basic wind velocity.
        z_min (float, optional): minimum height.
        z_0 (float, optional): roughness length.
        cr (float): terrain roughness factor.
        co (float): orography factor.
        rho (float, optional): air density. Defaults to 1.25 kg/m3.
        k_I (float, optional): turbulence intensity factor. Defaults to 1.

    Returns:
        float: peak velocity pressure

    """
    v = cr * co * vb
    zeff = max(z, z_min)
    Iv = k_I / co / log(zeff/z_0)
    qp = 0.5 * (1.0 + 7*Iv) * v**2 * rho
    return qp
