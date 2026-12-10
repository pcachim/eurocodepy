# Copyright (c) 2024 Paulo Cachim
# SPDX-License-Identifier: MIT

from dataclasses import dataclass, fields
from enum import Enum

import numpy as np

from eurocodepy import dbase

cemprops = {
    "Type S": [3, 0.13],
    "Type N": [4, 0.12],
    "Type R": [6, 0.11],
}


class ConcreteStressCurve(Enum):
    """Stress-strain cruves for concrete according to EN1992-1-1."""

    Parabole = "Parabole equation 3.14"
    ParaboleRectangle = "Parabole-Rectangle equation 3.17"
    Rectangle = "Rectangle"


MAX_BUNDLE_BARS = 4
MIN_BUNDLE_BARS = 2
REF_FCK = 50.0
REF_FCM = 35.0


GammaC = dbase.ConcreteParams["gamma_cc"]
GammaCT = dbase.ConcreteParams["gamma_ct"]
Weight = dbase.ConcreteParams["weigh"]
ConcreteClass = Enum(
    "ConcreteClass",
    {item: item.replace("_", "/") for item in dbase.ConcreteGrades},
)
SITUATIONS = ("persistent", "fatigue", "accidental", "serviceability")
LOADING_KEYS = {"late": "late_loading", "other": "other"}
KE_2023 = 9500.0  # EN 1992-1-1:2023 Eq. (5.1), quartzite aggregates


def _check_situation(situation: str) -> None:
    if situation not in SITUATIONS:
        msg = f"situation must be one of {SITUATIONS}, got '{situation}'"
        raise ValueError(msg)


def material_partial_factors(edition: str | None = None,
                             situation: str = "persistent",
                             annex: str | None = None) -> dict:
    """Return the partial factors for materials of an EN 1992-1-1 edition.

    Parameters
    ----------
    edition : str, optional
        ``"2004"`` or ``"2023"``; ``None`` is the default edition (2004).
    situation : str
        ``"persistent"`` (persistent and transient), ``"fatigue"``,
        ``"accidental"`` or ``"serviceability"``. EN 1992-1-1:2023 Table 4.3.
        The 2004 edition has only the persistent values in the database.
    annex : str, optional
        Country code of a national annex (see :mod:`eurocodepy.annex`); ``None``
        is the values recommended by the Eurocode.

    Returns
    -------
    dict
        ``gamma_s``, ``gamma_c``, ``gamma_ce``, ``gamma_ce_tested`` and
        ``gamma_v`` (``None`` when the edition or situation has no value).

    """
    _check_situation(situation)
    table = dbase.get_edition_params(
        "ec2", "partial_factors", edition, annex).get("materials")
    if table is None:
        if situation != "persistent":
            msg = (f"edition {dbase.resolve_edition('ec2', edition) or '2004'!r} "
                   f"has only the 'persistent' partial factors in the database")
            raise ValueError(msg)
        mats = dbase.get_edition_data_ro(
            "ec2", edition, annex, ("Reinforcement", "Concrete"))
        return {"gamma_s": mats["Reinforcement"]["Parameters"]["gamma_s"],
                "gamma_c": mats["Concrete"]["Parameters"]["gamma_cc"],
                "gamma_ce": None, "gamma_ce_tested": None, "gamma_v": None}
    return dict(table[situation])


def concrete_strength_factors(fck: float, edition: str | None = None,
                              loading: str = "late",
                              annex: str | None = None) -> tuple[float, float, float]:
    """Return ``(eta_cc, k_tc, k_tt)`` of EN 1992-1-1:2023 5.1.6, Eqs. (5.3)-(5.5).

    ``eta_cc = min((fck_ref/fck)^(1/3), 1)`` and ``k_tc``, ``k_tt`` by ``loading``
    (``"late"`` or ``"other"``, see :class:`Concrete`). ``(1, 1, 1)`` for
    editions without these factors (2004).
    """
    if loading not in LOADING_KEYS:
        msg = f"loading must be one of {tuple(LOADING_KEYS)}, got '{loading}'"
        raise ValueError(msg)
    params = dbase.get_edition_data_ro("ec2", edition, annex, ("Concrete",))["Concrete"]["Parameters"]
    if "k_tc" not in params:
        return 1.0, 1.0, 1.0
    key = LOADING_KEYS[loading]
    eta_cc = min((params["fck_ref"] / fck) ** (1.0 / 3.0), 1.0)
    return eta_cc, params["k_tc"][key], params["k_tt"][key]


class PartialFactorsMixin:
    """Adds :meth:`from_partial_factors` to a dataclass with ``gamma_*`` fields."""

    @classmethod
    def from_partial_factors(cls, edition: str | None = None,
                             situation: str = "persistent",
                             annex: str | None = None, **kwargs: object):
        """Build the input with ``gamma_c``, ``gamma_s`` and ``gamma_v`` of a design situation.

        The values come from :func:`material_partial_factors` (EN 1992-1-1:2023
        Table 4.3), only for the fields the class has; a factor with no value
        (``gamma_v`` for 2004 or serviceability) keeps the field default. If the
        class has an ``edition`` or ``annex`` field they are set too. ``kwargs`` are
        the other fields and take precedence.
        """
        factors = material_partial_factors(edition, situation, annex)
        names = {f.name for f in fields(cls)}
        values = {k: factors[k] for k in ("gamma_c", "gamma_s", "gamma_v")
                  if k in names and factors[k] is not None}
        if "edition" in names:
            values["edition"] = dbase.resolve_edition("ec2", edition) or "2004"
        if "annex" in names:
            values["annex"] = annex
        return cls(**{**values, **kwargs})


def prestress_partial_factors(edition: str | None = None,
                              annex: str | None = None) -> dict:
    """Return the partial factors and ``r_sup``/``r_inf`` for prestress.

    EN 1992-1-1:2023 Tables 4.1 (``characteristic``, by type of prestress)
    and 4.2 (``action``). Empty dict for editions not in the database.
    """
    pf = dbase.get_edition_params("ec2", "partial_factors", edition, annex)
    return {"action": pf.get("prestress_action", {}),
            "characteristic": pf.get("prestress_characteristic", {})}


ReinforcementClass = Enum("ReinforcementClass", list(dbase.ReinforcementGrades.keys()))
GammaS = dbase.ReinforcementParams["gamma_s"]
PrestressClass = Enum("PrestressClass", list(dbase.PrestressGrades.keys()))
GammaP = dbase.PrestressParams["gamma_p"]


class Bar:
    """Represents a reinforcement bar with a given diameter and number of bars.

    Attributes
    ----------
    diameter : float
        Diameter of the bar.
    area : float
        Area of the bar cross-section.
    number : int
        Number of bars in the bundle.

    Methods
    -------
    total_area
        Returns the total area of all bars.

    """

    def __init__(self, diameter: float | str, n: int = 1) -> None:
        if isinstance(diameter, str):
            self.bar = dbase.ReinforcementBars[diameter]
            self.diameter = self.bar["d"]
            self.area = self.bar["A"]
        else:
            self.diameter = diameter
            self.area = round(np.pi * diameter**2 / 400.0, 2)

        self.number = n

    def total_area(self) -> float:
        """Return the total area of all bars in the bundle.

        Returns
        -------
        float
            The total area of all bars in the bundle.

        """
        return self.number * self.area

    def __eq__(self, other: object) -> bool:
        """Compara barras com base no diâmetro e área.

        Returns
        -------
        bool
            True se as barras têm o mesmo diâmetro, False caso contrário.

        """
        return (
            isinstance(other, Bar) and
            self.diameter == other.diameter
        )

    def __hash__(self) -> int:
        """Make Bar hashable based on diameter.

        Returns
        -------
        int
            Hash value based on the bar's diameter.

        """
        return hash(self.diameter)

    def __repr__(self) -> str:
        """Return a string representation of the Bar object.

        Returns
        -------
        str
            String representation of the Bar object.

        """
        return f"Bar(diameter = {self.diameter}, area = {self.area})"


class Bundle:
    """Represents a bundle of reinforcement bars for concrete design.

    Attributes
    ----------
    bars : list[Bar]
        List of Bar objects included in the bundle.
    diameter : float
        Equivalent diameter of the bundle.
    area : float
        Total area of all bars in the bundle.
    number : int
        Number of bundles.

    Methods
    -------
    total_area
        Returns the total area of all bars in the bundle.
    equiv_diameter
        Calculates and returns the equivalent diameter of the bundle.

    """

    def __init__(self, bars: list[Bar]) -> None:
        """Initialize a Bundle with a list of Bar objects.

        Args:
            bars (list[Bar]): List of Bar objects to be included in the bundle.

        Raises:
            ValueError: If the number of bars in the bundle is less than 2 or
                greater than 4.

        """
        if len(bars) > MAX_BUNDLE_BARS:
            msg = "Number of bars in a bundle must be less or equal 4"
            raise ValueError(msg)
        if len(bars) < MIN_BUNDLE_BARS:
            msg = "Number of bars in a bundle must be more than 1"
            raise ValueError(msg)
        self.bars = bars
        self.diameter = np.sqrt(sum(x.diameter**2 for x in bars))
        self.area = sum(bar.area for bar in self.bars)
        self.number = 1

    @property
    def total_area(self) -> float:
        """Return the total area of all bars in the bundle."""
        return self.number * self.area

    @property
    def equiv_diameter(self) -> float:
        """Calculate and return the equivalent diameter of the bundle of bars.

        Returns
        -------
        float
            The equivalent diameter calculated as the sum of squared
            diameters divided by the sum of diameters.

        """
        num = sum(bar.diameter**2 for bar in self.bars)
        den = sum(bar.diameter for bar in self.bars)
        return num / den


class BarLayout:
    """Manages a layout of reinforcement bars or bundles for concrete design.

    Attributes
    ----------
    bars : list[Bar]
        List of Bar objects representing the reinforcement layout.

    Methods
    -------
    add_bar(item: Union[Bar, Bundle], n: int = 1)
        Adds a bar or bundle of bars to the layout.
    total_area
        Returns the total area of all bars in the layout.
    diameter
        Returns the diameter (to be implemented).

    """

    def __init__(self, bars: list[Bar]) -> None:
        """Initialize a BarLayout with a list of Bar objects.

        Args:
            bars (list[Bar]): List of Bar objects representing the reinforcement layout.

        """
        self.bars = bars if bars is not None else []

    def add_bar(self, item: Bar | Bundle, n: int = 1) -> None:
        """Adiciona uma barra ou um bundle de barras ao layout.

        Args:
            item (Bar or Bundle): objeto Bar individual ou Bundle de barras.
            n (int): número de vezes que o item será adicionado
                (aplicado ao número de barras).

        Raises:
            TypeError: Se o item não for do tipo Bar ou Bundle.

        """
        if isinstance(item, Bar):
            self._add_or_merge_bar(item, n)
        elif isinstance(item, Bundle):
            for bar in item.bars:
                self._add_or_merge_bar(bar, n)
        else:
            msg = "Item deve ser do tipo Bar ou Bundle"
            raise TypeError(msg)

    def _add_or_merge_bar(self, bar: Bar, n: int) -> None:
        for existing_bar in self.bars:
            if existing_bar == bar:
                existing_bar.number += bar.number * n
                return
        # Não encontrou igual, adiciona nova entrada
        self.bars.append(Bar(bar.diameter, bar.number * n))

    @property
    def total_area(self) -> float:
        """Retorna a área total considerando todas as barras."""
        return sum(bar.area * bar.number for bar in self.bars)

    @property
    def diameter(self) -> float:
        """Returns the diameter (to be implemented)."""
        return self.diameter


BarSizes = dbase.ReinforcementBars.keys()


class Concrete:
    """Represents EC2 concrete properties and provides access to parameters.

    Attributes
    ----------
    grade : str
        The concrete grade (e.g., 'C30/37').
    name : str
        The normalized name of the concrete grade.
    fck : float
        Characteristic compressive strength (MPa).
    fcm : float
        Mean compressive strength (MPa).
    fctm : float
        Mean tensile strength (MPa).
    fctk_05 : float
        5% fractile tensile strength (MPa).
    fctk_95 : float
        95% fractile tensile strength (MPa).
    Ecm : float
        Modulus of elasticity (MPa).
    eps_c2 : float
        Strain at peak stress.
    eps_cu2 : float
        Ultimate compressive strain.
    n : float
        Parameter n for stress-strain curve.
    gamma_c : float
        Partial safety factor for concrete.
    fcd : float
        Design compressive strength (MPa).
    fctd : float
        Design tensile strength (MPa).
    weight : float
        Weight of the concrete per cubic meter (kN/m³).

    Methods
    -------
    __repr__()
        Returns a string representation of the Concrete object.
    __str__()
        Returns a user-friendly string representation of the Concrete object.
    from_fck(f_ck: int, name: object = None)
        Class method to create a Concrete instance from characteristic
        compressive strength.

    """

    def __init__(self, class_name: str = "C30/37", edition: str | None = None,
                 situation: str = "persistent", loading: str = "late",
                 k_cip: float = 1.0, annex: str | None = None) -> None:
        """Create a concrete of the given class.

        Parameters
        ----------
        class_name : str
            Strength class, e.g. ``"C30/37"``.
        edition : str, optional
            ``"2004"`` or ``"2023"``; ``None`` is the default edition (2004).
            It selects the grades (EN 1992-1-1:2023 Table 5.1, with C100/115),
            ``Ecm`` and the design values.
        situation : str
            Design situation for the partial factors (EN 1992-1-1:2023
            Table 4.3): ``"persistent"``, ``"fatigue"``, ``"accidental"`` or
            ``"serviceability"``. Only ``"persistent"`` for 2004.
        loading : str
            2023 only, selects ``k_tc`` and ``k_tt`` (5.1.6): ``"late"`` is
            ``t_ref`` <= 28 d (CN/CR) or 56 d (CS) with the design loading not
            expected for 3 months after casting (``k_tc`` = 1,0; ``k_tt`` = 0,8);
            ``"other"`` is every other case, including ``fck(t)``
            (``k_tc`` = 0,85; ``k_tt`` = 0,7).
        k_cip : float
            Factor on ``gamma_c`` for cast-in-place members cast in the ground
            without permanent casing (EN 1992-1-1:2023 4.3.3(4): 1,1 in
            general, 1,0 for EN 1536/1538/14199). Default 1,0.
        annex : str, optional
            Country code of a national annex (see :mod:`eurocodepy.annex`) whose
            values replace the recommended ones; ``None`` is the Eurocode.

        """
        if loading not in LOADING_KEYS:
            msg = f"loading must be one of {tuple(LOADING_KEYS)}, got '{loading}'"
            raise ValueError(msg)
        self.grade = class_name
        self.edition = dbase.resolve_edition("ec2", edition) or "2004"
        self.situation = situation
        self.loading = loading
        self.k_cip = k_cip
        self.annex = annex

        class_name = class_name.replace("/", "_").upper()
        mats = dbase.get_edition_data_ro("ec2", edition, annex, ("Concrete",))["Concrete"]
        grades = mats["Grade"]
        if class_name not in grades:
            grades_list = [item.replace("_", "/") for item in grades]
            msg = (
                f"Concrete class '{class_name}' not found in database. "
                f"Concrete type must be one of {grades_list}"
            )
            raise ValueError(msg)

        conc = grades[class_name]
        self.name = class_name
        self.fck = conc["fck"]  # MPa
        self.fcm = conc["fcm"]  # Mean compressive strength (MPa)
        self.fctm = conc["fctm"]  # Mean tensile strength (MPa)
        self.fctk_05 = conc["fctk05"]  # 5% fractile (MPa)
        self.fctk_95 = conc.get("fctk95", round(1.3 * self.fctm, 1))  # 95% fractile (MPa)
        self.Ecm = conc["Ecm"]  # Modulus of elasticity (MPa)
        self.eps_c2 = conc["epsc2"]  # Strain at peak stress
        self.eps_cu2 = conc["epscu2"]  # Ultimate compressive strain
        self.n = conc["n"]  # Ultimate compressive strain
        self.weight = Weight  # kN/m³

        self._set_design_values(mats["Parameters"])

    def _set_design_values(self, params: dict) -> None:
        """Set the partial factors, ``eta_cc``, ``k_tc``, ``k_tt``, ``fcd``, ``fctd``.

        2004: ``fcd = fck / gamma_c`` (``alpha_cc`` is not applied here; the
        ULS functions take it as an argument). 2023: Eqs. (5.3)-(5.5),
        ``fcd = eta_cc * k_tc * fck / gamma_c`` and
        ``fctd = k_tt * fctk,0.05 / gamma_c``.
        """
        factors = material_partial_factors(self.edition, self.situation, self.annex)
        self.gamma_c = factors["gamma_c"] * self.k_cip
        self.gamma_ce = factors["gamma_ce"]
        self.gamma_ce_tested = factors["gamma_ce_tested"]
        self.gamma_v = factors["gamma_v"]
        if "k_tc" not in params:  # EN 1992-1-1:2004
            self.eta_cc = 1.0
            self.k_tc = 1.0
            self.k_tt = 1.0
            self.fcd = round(self.fck / self.gamma_c, 1)  # Design strength (MPa)
            self.fctd = round(self.fctk_05 / (params["gamma_ct"] * self.k_cip), 1)
            return
        self.fck_ref = params["fck_ref"]
        self.eta_cc, self.k_tc, self.k_tt = concrete_strength_factors(
            self.fck, self.edition, self.loading, self.annex)  # (5.4)
        self.fcd = self.eta_cc * self.k_tc * self.fck / self.gamma_c  # (5.3)
        self.fctd = self.k_tt * self.fctk_05 / self.gamma_c  # (5.5)

    def __repr__(self) -> str:
        """Return a string representation of the Concrete object.

        Returns
        -------
        str
            String representation of the Concrete object.

        """
        return (
            f"Concrete(grade='{self.grade}', fck = {self.fck}, fcm = {self.fcm}, "
            f"fctm = {self.fctm}, fctk_05 = {self.fctk_05}, fctk_95 = {self.fctk_95}, "
            f"Ecm = {self.Ecm}, eps_c2 = {self.eps_c2}, eps_cu2 = {self.eps_cu2}, "
            f"n = {self.n}, fcd = {self.fcd}, fctd = {self.fctd})"
        )

    def __str__(self) -> str:
        """Return a string representation of the Concrete object.

        Returns
        -------
        str
            String representation of the Concrete object.

        """
        return (
            f"Concrete {self.grade} (\n    "
            f"fck = {self.fck} MPa, \n    "
            f"fcm = {self.fcm} MPa, \n    "
            f"fctm = {self.fctm:.1f} MPa, \n    "
            f"fctk_05 = {self.fctk_05:.1f} MPa, \n    "
            f"fctk_95 = {self.fctk_95:.1f} MPa, \n    "
            f"Ecm = {self.Ecm} MPa, \n    "
            f"eps_c2 = {self.eps_c2}, \n    "
            f"eps_cu2 = {self.eps_cu2}, \n    "
            f"n = {self.n}, \n    "
            f"fcd = {self.fcd} MPa, \n    "
            f"fctd = {self.fctd} MPa\n    "
            f"weight = self.weight kN/m³\n"
            f")"
        )

    @classmethod
    def from_fck(cls, f_ck: int, name: object = None, edition: str | None = None,
                 situation: str = "persistent", loading: str = "late",
                 k_cip: float = 1.0, annex: str | None = None) -> "Concrete":
        """Create a Concrete instance from characteristic compressive strength.

        Args:
            f_ck (int): Characteristic compressive strength of concrete (MPa)
            name (str, optional): Name for the concrete grade.
            edition (str, optional): ``"2004"`` (default) or ``"2023"``.
                For 2023, ``fctm`` follows Table 5.1 and ``Ecm`` Eq. (5.1)
                (``kE`` = 9500) and the parabola-rectangle diagram has ``εc2`` = 2,0 ‰,
                ``εcu`` = 3,5 ‰ and ``n`` = 2 for every class (8.1.2(1)).
            situation (str): design situation, see :class:`Concrete`.
            loading (str): loading case, see :class:`Concrete`.
            k_cip (float): cast-in-place factor, see :class:`Concrete`.
            annex (str | None): National Annex code, see :class:`Concrete`.

        Returns:
            Concrete: Concrete instance.

        """
        concrete = Concrete("C30/37", edition, situation, loading, k_cip, annex)  # Dummy
        fck = float(f_ck)
        concrete.fck = round(fck, 1)  # MPa
        concrete.fcm = round(fck + 8, 1)  # Mean compressive strength (MPa)
        if concrete.edition == "2004":
            concrete.fctm = round(0.30 * fck**(2 / 3), 1)  # Mean tensile strength (MPa)
            concrete.Ecm = round(22000 * (concrete.fcm / 10)**0.3, 1)  # (MPa)
        else:
            concrete.fctm = round(
                0.30 * fck**(2 / 3) if fck <= REF_FCK else 1.1 * fck**(1 / 3), 1)
            concrete.Ecm = round(KE_2023 * concrete.fcm ** (1 / 3), 1)
        concrete.fctk_05 = round(0.7 * concrete.fctm, 1)  # 5% fractile
        concrete.fctk_95 = round(1.3 * concrete.fctm, 1)  # 95% fractile
        if concrete.edition == "2004":
            concrete.eps_c2 = 2.0 if fck <= REF_FCK else 2.0 + 0.085 * (fck - 50) ** 0.53
            # Strain at peak stress
            concrete.eps_cu2 = (
                3.5 if fck <= REF_FCK
                else round(2.6 + 35 * ((90.0 - fck) / 100.0) ** 4, 1)
            )
            concrete.n = (
                2.0
                if fck <= REF_FCK
                else round(1.4 + 23.4 * ((90.0 - fck) / 100.0) ** 4, 1)
            )
        else:                       # EN 1992-1-1:2023 8.1.2(1), Eq. (8.4)
            concrete.eps_c2, concrete.eps_cu2, concrete.n = 2.0, 3.5, 2.0
        if name is not None:
            concrete.name = name
            concrete.grade = name
        else:
            concrete.name = f"C{f_ck}"
            concrete.grade = f"C{f_ck}"

        concrete._set_design_values(
            dbase.get_edition_data_ro("ec2", edition, annex, ("Concrete",))["Concrete"]["Parameters"])

        return concrete


ConcreteGrades = {item.replace("_", "/"): Concrete(item.replace("_", "/"))
            for item in dbase.ConcreteGrades}


def get_concrete(concrete: "str | Concrete | ConcreteClass", edition: str | None = None,
                 situation: str = "persistent", loading: str = "late",
                 k_cip: float = 1.0, annex: str | None = None) -> Concrete:
    """Return a Concrete instance from a string, Concrete, or ConcreteClass input.

    Parameters
    ----------
    concrete : str, Concrete, or ConcreteClass
        The concrete specification as a string (e.g., 'C30/37'), a Concrete object,
        or a ConcreteClass enum.
    edition, situation, loading, k_cip, annex :
        As in :class:`Concrete` (``edition=None`` is the default edition, 2004). They
        build the object from a string or an enum. A ``Concrete`` is returned as it is,
        and an explicit ``edition`` that is not its own is refused, so that a 2004
        object is not silently used where 2023 was asked for.

    Returns
    -------
    Concrete
        A Concrete instance corresponding to the input.

    Raises
    ------
    TypeError
        If the input is not a str, Concrete, or ConcreteClass.
    ValueError
        If ``concrete`` is a ``Concrete`` of another edition than ``edition``.

    """
    if isinstance(concrete, Concrete):
        if edition is not None and (dbase.resolve_edition("ec2", edition) or "2004") != concrete.edition:
            msg = (f"the Concrete is of edition {concrete.edition!r}, not {edition!r}: "
                   "build it with that edition")
            raise ValueError(msg)
        return concrete
    if isinstance(concrete, ConcreteClass):
        concrete = concrete.value
    if isinstance(concrete, str):
        return Concrete(concrete, edition, situation, loading, k_cip, annex)

    msg = "Input must be a str, Concrete, or ConcreteClass"
    raise TypeError(msg)


class Reinforcement:
    """Represents Eurocode 2 steel reinforcement properties.

    Attributes
    ----------
    grade : str
        Steel type label (e.g., 'B500B', 'B500C').
    name : str
        Name of the reinforcement type.
    fyk : float
        Characteristic yield strength (MPa).
    epsilon_uk : float
        Ultimate strain (‰).
    ftk : float
        Characteristic tensile strength (MPa).
    Es : float
        Modulus of elasticity (MPa).
    ClassType : str
        Class type ('A', 'B', or 'C').
    gamma_s : float
        Partial safety factor for reinforcement.
    fyd : float
        Design yield strength (MPa).

    Methods
    -------
    __repr__()
        Returns a string representation of the Reinforcement object.
    __str__()
        Returns a user-friendly string representation of the Reinforcement object.

    """

    def __init__(self, type_label: str | ReinforcementClass = "B500B",
                 edition: str | None = None, situation: str = "persistent",
                 annex: str | None = None) -> None:
        """Create a reinforcement; ``edition``/``situation``/``annex`` select ``gamma_s``."""
        if isinstance(type_label, ReinforcementClass):
            type_label = type_label.name
        self.grade = type_label
        self.name = type_label

        if type_label not in dbase.ReinforcementGrades:
            msg = (
                f"Steel type '{type_label}' not found in database. "
                f"Steel type must be one of {list(dbase.ReinforcementGrades.keys())}"
            )
            raise ValueError(msg)

        reinf = dbase.ReinforcementGrades[type_label]
        self.fyk = reinf["fyk"]  # Characteristic yield strength (MPa)
        self.epsilon_uk = reinf["epsuk"]  # Ultimate strain (‰)
        self.ftk = reinf["ftk"]  # Characteristic tensile strength (MPa)
        self.Es = reinf["Es"]  # Modulus of elasticity (MPa)
        self.ClassType = reinf["T"]  # 'A', 'B', or 'C'

        # Partial safety factor (EN 1992-1-1:2023 Table 4.3 by situation)
        self.gamma_s = material_partial_factors(edition, situation, annex)["gamma_s"]
        self.fyd = round(self.fyk / self.gamma_s, 1)  # Design yield strength (MPa)

    def __repr__(self) -> str:
        """Return a string representation of the Reinforcement object.

        Returns
        -------
        str
            String representation of the Reinforcement object.

        """
        return (
            f"Reinforcement(grade='{self.grade}', fyk = {self.fyk}, "
            f"epsilon_uk = {self.epsilon_uk}, ftk = {self.ftk}, Es = {self.Es}, "
            f"ClassType='{self.ClassType}', fyd = {self.fyd})"
        )

    def __str__(self) -> str:
        """Return a string representation of the Reinforcement object.

        Returns
        -------
        str
            String representation of the Reinforcement object.

        """
        return (
            f"Reinforcement {self.grade} (\n"
            f"   fyk = {self.fyk} MPa,\n"
            f"   epsilon_uk = {self.epsilon_uk} ‰,\n"
            f"   ftk = {self.ftk} MPa,\n"
            f"   Es = {self.Es} MPa,\n"
            f"   ClassType = '{self.ClassType}',\n"
            f"   fyd = {self.fyd} MPa\n"
            f")"
        )


ReinforcementGrades = {item: Reinforcement(item)
            for item in dbase.ReinforcementGrades}


def get_reinforcement(
    reinforcement: str | Reinforcement,
) -> Reinforcement:
    """Return a Reinforcement object from string, Reinforcement, or ReinforcementGrade.

    Parameters
    ----------
    reinforcement : str, Reinforcement, or ReinforcementGrade
        The reinforcement specification as a string (e.g., 'B500B'), a
        Reinforcement object, or a ReinforcementGrade enum.

    Returns
    -------
    Reinforcement
        A Reinforcement instance corresponding to the input.

    Raises
    ------
    TypeError
        If the input is not a str, Reinforcement, or ReinforcementGrade.

    """
    if isinstance(reinforcement, Reinforcement):
        return reinforcement

    if isinstance(reinforcement, str):
        return Reinforcement(reinforcement)

    msg = "Input must be a str, Reinforcement, or ReinforcementGrade"
    raise TypeError(msg)


class Prestress:
    """Represents Eurocode 2 prestressing steel properties.

    Attributes
    ----------
    name : str
        Name of the prestressing steel type.
    pType : str
        Type of prestressing steel ('strand', 'bar', or 'wire').
    zone : str
        Zone classification.
    fpk : float
        Characteristic prestress force (MPa).
    fp0_1k : float
        Characteristic prestress force at 0.1% strain (MPa).
    Ep : float
        Modulus of elasticity (MPa).
    d : float
        Diameter (mm).
    Ap : float
        Cross-sectional area (cm²).
    gamma_P : float
        Partial safety factor for prestressing steel.
    fpd : float
        Design yield strength (MPa).

    Methods
    -------
    __repr__()
        Returns a string representation of the Prestress object.
    __str__()
        Returns a user-friendly string representation of the Prestress object.

    """

    def __init__(self, type_label: str | PrestressClass = "Y1860S7 12.5",
                 edition: str | None = None, situation: str = "persistent",
                 annex: str | None = None) -> None:
        """Create a prestressing steel; ``edition``/``situation``/``annex`` select ``gamma_P``."""
        if isinstance(type_label, PrestressClass):
            class_name = type_label.name
            self.name = class_name.replace("_", " ", 1).replace("_", ".", 1)
        elif isinstance(type_label, str):
            self.name = type_label
            class_name = type_label.replace(" ", "_")
            class_name = class_name.replace(".", "_")
        else:
            msg = "type_label must be a string or PrestressClass enum"
            raise TypeError(msg)

        if class_name not in dbase.PrestressGrades:
            grades_list = [
                item.replace("_", " ", 1).replace("_", ".", 1)
                for item in dbase.PrestressGrades
            ]
            msg = (
                f"Prestress steel class '{class_name}' not found in database. "
                f"Prestress type must be one of {grades_list}"
            )
            raise ValueError(msg)

        reinf = dbase.PrestressGrades[class_name]
        self.pType = reinf["T"]  # 'strand', 'bar', or 'wire'
        self.zone = reinf["zone"]
        self.fpk = reinf["fpk"]  # Characteristic prestress force (MPa)
        # Characteristic prestress force at 0.1% strain (MPa)
        self.fp0_1k = reinf["fp0_1k"]
        self.Ep = reinf["Ep"]  # Modulus of elasticity (MPa)
        self.d = reinf["d"]  # Diameter (mm)
        self.Ap = reinf["Ap"]  # Cross-sectional area (cm²)

        # Partial safety factor (EN 1992-1-1:2023 Table 4.3 gives gamma_S for
        # reinforcing and prestressing steel alike)
        if dbase.get_edition_params("ec2", "partial_factors", edition, annex):
            gamma_p = material_partial_factors(edition, situation, annex)["gamma_s"]
        else:
            _check_situation(situation)
            gamma_p = dbase.get_edition_data(
                "ec2", edition, annex, ("Prestress",))["Prestress"]["Parameters"]["gamma_p"]
        self.gamma_P = gamma_p
        self.fpd = round(self.fp0_1k / gamma_p, 0)  # Design yield strength (MPa)

    def __repr__(self) -> str:
        """Return a string representation of the Prestress object.

        Returns
        -------
        str
            String representation of the Prestress object.

        """
        return (
            f"Prestress(name='{self.name}', pType='{self.pType}', zone='{self.zone}', "
            f"fpk = {self.fpk}, fp0_1k = {self.fp0_1k}, Ep = {self.Ep}, d = {self.d}, "
            f"Ap = {self.Ap}, fpd = {self.fpd})"
        )

    def __str__(self) -> str:
        """Return a string representation of the Prestress object.

        Returns
        -------
        str
            String representation of the Prestress object.

        """
        return (
            f"Prestress {self.name} (pType='{self.pType}', zone='{self.zone}', "
            f"fpk = {self.fpk} MPa, fp0_1k = {self.fp0_1k} MPa, Ep = {self.Ep} MPa, "
            f"d = {self.d} mm, Ap = {self.Ap} cm², fpd = {self.fpd} MPa)"
        )


C20_25 = Concrete("C20/25")
C25_30 = Concrete("C25/30")
C30_37 = Concrete("C30/37")
C35_45 = Concrete("C35/45")
C40_50 = Concrete("C40/50")
C45_55 = Concrete("C45/55")
C50_60 = Concrete("C50/60")
C55_67 = Concrete("C55/67")
C60_75 = Concrete("C60/75")
C70_85 = Concrete("C70/85")
C80_95 = Concrete("C80/95")
C90_105 = Concrete("C90/105")

A400NR = Reinforcement("A400NR")
A500NR = Reinforcement("A500NR")
A500EL = Reinforcement("A500EL")
A400NRSD = Reinforcement("A400NRSD")
A500NRSD = Reinforcement("A500NRSD")
B400A = Reinforcement("B400A")
B400B = Reinforcement("B400B")
B400C = Reinforcement("B400C")
B500A = Reinforcement("B500A")
B500B = Reinforcement("B500B")
B500C = Reinforcement("B500C")
B600A = Reinforcement("B600A")
B600B = Reinforcement("B600B")
B600C = Reinforcement("B600C")
B700A = Reinforcement("B700A")
B700B = Reinforcement("B700B")
B700C = Reinforcement("B700C")

Y1770S7_16_0a = Prestress("Y1770S7 16.0a")
Y1860S7_12_5a = Prestress("Y1860S7 12.5a")
Y1860S7_13_0a = Prestress("Y1860S7 13.0a")
Y1860S7_15_2a = Prestress("Y1860S7 15.2a")
Y1860S7_16_0a = Prestress("Y1860S7 16.0a")

def beta_cc(t: float, s: float = 0.25) -> float:
    """Calculate the strength hardening coefficient.

    Args:
        t (float): time (days)
        s (float): cement type parameter. Optional, defaults to 0.25 (Type N cement)

        s = 0.20, fast hardening R: CEM42,5R, CEM52,5N e CEM52,5R
        s = 0.25, normal hardening N: CEM32,5R, CEM42,5N
        s = 0.38, slow hardening S: CEM32,5N

    Returns:
        float: strength hardening coefficient

    """
    return np.exp(s * (1 - np.sqrt(28.0 / t)))


def beta_ce(t: float, s: float = 0.25) -> float:
    """Calculate the modulus of elasticity hardening coefficient.

    Args:
        t (float): time (days)
        s (float): cement type parameter. Optional, defaults to 0.25 (Type N cement)

        s = 0.20, fast hardening R: CEM42,5R, CEM52,5N e CEM52,5R
        s = 0.25, normal hardening N: CEM32,5R, CEM42,5N
        s = 0.38, slow hardening S: CEM32,5N

    Returns:
        float: modulus of elasticity hardening coefficient

    """
    return (np.exp(s * (1 - np.sqrt(28.0 / t))))**0.3


@dataclass
class CreepParams:
    """Data class for storing parameters used in creep coefficient calculations.

    Attributes:
        t (int): Time in days.
        h0 (int): Effective height in mm.
        rh (int): Relative humidity in percent.
        t0 (int): Initial time in days.
        fck (float): Concrete compressive strength in MPa.
        cem (float): Cement parameter.

    """

    t: int = 1000000
    h0: int = 100
    rh: int = 65
    t0: int = 10
    fck: float = 20.0
    cem: float = 0.0


def _calc_fcm(fck: float) -> float:
    return fck + 8


def _calc_alphas(fcm: float) -> tuple:
    alpha1 = (35 / fcm)**0.7
    alpha2 = (35 / fcm)**0.2
    alpha3 = min(1.0, (3 / fcm)**0.5)
    return alpha1, alpha2, alpha3


def _calc_tt0(t0: float, cem: float) -> float:
    return t0 * ((1.0 + 9.0 / (2.0 + t0**1.2))**cem)


def _calc_phi_rh(rh: float, h0: float, fcm: float,
                alpha1: float, alpha2: float) -> float:
    phi_rh = (1.0 - rh / 100) / (0.1 * (h0**0.33333333))
    if fcm <= REF_FCM:
        return 1.0 + phi_rh
    return (1.0 + phi_rh * alpha1) * alpha2


def _calc_beta_fcm(fcm: float) -> float:
    return 16.8 / np.sqrt(fcm)


def _calc_beta_t0(tt0: float) -> float:
    return 1.0 / (0.1 + tt0**0.2)


def _calc_betah(alpha3: float, rh: float, h0: float) -> float:
    return min(
        1500 * alpha3,
        1.5 * (1.0 + np.power(0.012 * rh, 18)) * h0 + 250 * alpha3,
    )


def _calc_betacc(t: float, t0: float, betah: float) -> float:
    return np.power((t - t0) / (betah + t - t0), 0.3)


def calc_creep_coef(params: CreepParams) -> float:
    """Calculate the creep coefficient using EN1992-1:2004.

    This function calculates the creep coefficient of concrete based on the time,
    effective height, relative humidity, initial time, concrete compressive strength,
    and cement parameter. The creep coefficient is a measure of the time-dependent
    deformation of concrete under sustained load. It is calculated using the
    coefficients defined for different concrete compressive strengths and the effects
    of relative humidity and time.

    Args:
        params (CreepParams): Parameters for the creep coefficient calculation.

    Returns:
        float: the creep coeficient

    """
    t = params.t
    h0 = params.h0
    rh = params.rh
    t0 = params.t0
    fck = params.fck
    cem = params.cem

    fcm = _calc_fcm(fck)
    alpha1, alpha2, alpha3 = _calc_alphas(fcm)
    tt0 = _calc_tt0(t0, cem)
    phi_rh = _calc_phi_rh(rh, h0, fcm, alpha1, alpha2)
    beta_fcm = _calc_beta_fcm(fcm)
    beta_t0 = _calc_beta_t0(tt0)
    phi_0 = beta_fcm * beta_t0 * phi_rh

    try:
        betah = _calc_betah(alpha3, rh, h0)
        betacc = _calc_betacc(t, t0, betah)
        phi = betacc * phi_0
    except (ZeroDivisionError, ValueError, OverflowError):
        phi = 0.0

    return phi


@dataclass
class ShrinkStrainParams:
    """Data class for storing parameters used in shrinkage strain calculations.

    Attributes:
        t (int): Time in days.
        h0 (int): Effective height in mm.
        ts (int): Time of shrinkage start in days.
        rh (int): Relative humidity in percent.
        fck (float): Concrete compressive strength in MPa.
        cem (str): Cement type.

    """

    t: int = 1000000
    h0: int = 100
    ts: int = 3
    rh: int = 65
    fck: float = 20.0
    cem: str = "Type N"


def calc_shrink_strain(params: ShrinkStrainParams) -> float:
    """Calculate the total shrinkage strain. Uses EN1992-1:2004.

    This function calculates the total shrinkage strain of concrete based on the time,
    effective height, time of shrinkage start, relative humidity, concrete compressive
    strength, and cement type. The shrinkage strain is calculated using the coefficients
    defined for different cement types and the concrete compressive strength.

    Args:
        params (ShrinkStrainParams): Parameters for shrinkage strain calculation.

    Returns:
        float: the total shrinkage strain

    """
    t = params.t
    h0 = params.h0
    ts = params.ts
    rh = params.rh
    fck = params.fck
    cem = params.cem

    fcm = fck + 8
    alpha1 = cemprops[cem][0]
    alpha2 = cemprops[cem][1]

    eps_ca = 25.0e-6 * (fck - 10)
    beta_as = 1.0 - np.exp(-0.2 * (t**0.5))

    beta_rh = 1.55 * (1.0 - (rh / 100)**3)
    eps_cd = beta_rh * 0.85e-6 * ((220 + 110 * alpha1) * np.exp(-alpha2 * fcm / 10.0))
    beta_ds = (t - ts) / ((t - ts) + 0.4 * h0**1.5)

    return beta_as * eps_ca + beta_ds * eps_cd


def sigma_c(epsilon: float | np.ndarray, conc: Concrete,
            method: ConcreteStressCurve) -> float | np.ndarray:
    """Stress value from epsilon.

    Args:
        epsilon (float | np.ndarray): the deformation (positive compression)
        conc (Concrete): the concrete object
        method (ConcreteStressCurve): the curve

    Raises:
        ValueError: If an invalid concrete stress-strain curve is provided.

    Returns:
        The concrete stress.

    """
    epsilon = np.asarray(epsilon)

    if method is ConcreteStressCurve.Parabole:
        sigc = 0.0
    elif method is ConcreteStressCurve.ParaboleRectangle:
        eps_c2 = conc.eps_c2
        eps_cu2 = conc.eps_cu2
        n = conc.n
        # EN 1992-1-1 (3.17): sigma_c = fcd (1 - (1 - eps/eps_c2)^n) up to eps_c2 (2 x - x^2 only when n = 2, up to C50/60); none in tension
        ratio = np.clip(epsilon / eps_c2, 0.0, 1.0)
        sigc = np.where(
            epsilon <= 0.0,
            0.0,
            np.where(
                epsilon <= eps_c2,
                conc.fcd * (1.0 - (1.0 - ratio) ** n),
                np.where(epsilon <= eps_cu2, conc.fcd, 0.0),
                ),
            )
    elif method is ConcreteStressCurve.Rectangle:
        eps_cu2 = conc.eps_cu2
        sigc = np.where(
            epsilon <= eps_cu2,
            conc.fcd,
            0.0,
            )
    else:
        msg = "Invalid concrete stress-strain curve."
        raise ValueError(msg)
    return sigc
