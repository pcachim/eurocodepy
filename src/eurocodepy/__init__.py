# Copyright (c) 2024 Paulo Cachim
# SPDX-License-Identifier: LGPL-3.0-or-later

# EurocodePy
"""Provide several functions to help designers working with Eurocodes.

The package provides modules for different Eurocodes and utilities, such as:

* `dbase`: access to the database of materials, loads, sections, etc.
* `utils`: utility functions for calculations, stress, and section properties.
* `ec1`: utility functions for ec1 calculations.<br>
* `ec2`: utility functions for ec2 calculations.<br>
* `ec3`: utility functions for ec3 calculations.<br>
* `ec5`: utility functions for ec5 calculations.<br>
* `ec7`: utility functions for ec7 calculations.<br>
* `ec8`: utility functions for ec8 calculations.

Disclaimer:
    This library is intended for educational and research purposes only. It is
    not a certified engineering tool and must not be used for final structural
    designs. Always verify calculations against the official Eurocode standards
    and applicable national annexes, and have final designs reviewed and
    approved by a qualified structural engineer. The authors assume no
    liability for design decisions made using this library.

License:
    Licensed under the GNU Lesser General Public License v3.0 (LGPLv3) or,
    at your option, any later version. See the LICENSE.md and COPYING files
    in the project repository for the full license text.
"""

from importlib.metadata import PackageNotFoundError, version as _pkg_version

try:
    __version__ = _pkg_version("eurocodepy")
except PackageNotFoundError:  # source tree that was never installed
    __version__ = "0+unknown"
"""Version of EurocodePy package (single source: ``pyproject.toml``)."""


from eurocodepy import (  # noqa: E402, I001
    dbase as dbase,
    ec1 as ec1,
    ec2 as ec2,
    ec3 as ec3,
    ec5 as ec5,
    ec7 as ec7,
    ec8 as ec8,
    units as units,
    utils as utils,
)

# Database imports
from eurocodepy.dbase import (  # noqa: E402
    BoltDiameters as BoltDiameters,
    BoltGrades as BoltGrades,
    Bolts as Bolts,
    ConcreteMaterial as ConcreteMaterial,
    ConcreteGrades as ConcreteGrades,
    ConcreteParams as ConcreteParams,
    DeadLoads as DeadLoads,
    Loads as Loads,
    Materials as Materials,
    PrestressMaterial as PrestressMaterial,
    PrestressGrades as PrestressGrades,
    PrestressParams as PrestressParams,
    ReinforcementMaterial as ReinforcementMaterial,
    ReinforcementBars as ReinforcementBars,
    ReinforcementGrades as ReinforcementGrades,
    ReinforcementParams as ReinforcementParams,
    SeismicLoads as SeismicLoads,
    SteelMaterial as SteelMaterial,
    SteelCHSProfiles as SteelCHSProfiles,
    SteelGrades as SteelGrades,
    SteelIProfiles as SteelIProfiles,
    SteelIPNProfiles as SteelIPNProfiles,
    SteelHLProfiles as SteelHLProfiles,
    SteelHDProfiles as SteelHDProfiles,
    SteelHPProfiles as SteelHPProfiles,
    SteelUPEProfiles as SteelUPEProfiles,
    SteelUPNProfiles as SteelUPNProfiles,
    SteelUProfiles as SteelUProfiles,
    SteelEqualAngleProfiles as SteelEqualAngleProfiles,
    SteelUnequalAngleProfiles as SteelUnequalAngleProfiles,
    SteelTProfiles as SteelTProfiles,
    SteelIOtherProfiles as SteelIOtherProfiles,
    SteelProfilesGB as SteelProfilesGB,
    SteelProfilesUS as SteelProfilesUS,
    SteelProfilesRU as SteelProfilesRU,
    SteelProfilesJP as SteelProfilesJP,
    SteelParams as SteelParams,
    SteelRHSProfiles as SteelRHSProfiles,
    SteelSHSProfiles as SteelSHSProfiles,
    TimberMaterial as TimberMaterial,
    TimberGrades as TimberGrades,
    TimberLoadDuration as TimberLoadDuration,
    TimberParams as TimberParams,
    TimberServiceClasses as TimberServiceClasses,
    WindLoads as WindLoads,
    available_annexes as available_annexes,
    db as db,
    get_annex as get_annex,
    register_annex as register_annex,
    unregister_annex as unregister_annex,
)

# General function imports
from eurocodepy.ec1 import wind as wind  # noqa: E402
from eurocodepy.ec8 import get_spec_params as get_spec_params, spectrum as spectrum  # noqa: E402
from eurocodepy.national_parameters import (  # noqa: E402
    local_name as local_name,
    locale as locale,
    locales as locales,
    get_national_params as get_national_params,
    seismic_get_params as seismic_get_params,
    wind_get_params as wind_get_params,
    NationalParams as NationalParams,
    LocaleData as LocaleData,
)
from eurocodepy.units import (  # noqa: E402
    UnitSystem as UnitSystem,
    UnitType as UnitType,
    Default as Default,
    SI as SI,
    kN_mm as kN_mm,
    N_mm as N_mm,
)
from eurocodepy.utils import (  # noqa: E402
    crosssection as crosssection,
    section_properties as section_properties,
    stress as stress,
)

# Materials imports
from eurocodepy.ec2.materials import Concrete as Concrete  # noqa: E402
from eurocodepy.ec2.materials import Reinforcement as Reinforcement  # noqa: E402
from eurocodepy.ec2.materials import Prestress as Prestress  # noqa: E402
from eurocodepy.ec3.materials import Steel as Steel  # noqa: E402
from eurocodepy.ec3.materials import Weld as Weld  # noqa: E402
from eurocodepy.ec5.materials import Timber as Timber  # noqa: E402


__all__ = [
    "dbase",
    "ec1",
    "ec2",
    "ec3",
    "ec5",
    "ec7",
    "ec8",
    "units",
    "utils",
    "BoltDiameters",
    "BoltGrades",
    "Bolts",
    "ConcreteMaterial",
    "ConcreteGrades",
    "ConcreteParams",
    "DeadLoads",
    "Loads",
    "Materials",
    "PrestressMaterial",
    "PrestressGrades",
    "PrestressParams",
    "ReinforcementMaterial",
    "ReinforcementBars",
    "ReinforcementGrades",
    "ReinforcementParams",
    "SeismicLoads",
    "SteelMaterial",
    "SteelCHSProfiles",
    "SteelGrades",
    "SteelIProfiles",
    "SteelIPNProfiles",
    "SteelHLProfiles",
    "SteelHDProfiles",
    "SteelHPProfiles",
    "SteelUPEProfiles",
    "SteelUPNProfiles",
    "SteelUProfiles",
    "SteelEqualAngleProfiles",
    "SteelUnequalAngleProfiles",
    "SteelTProfiles",
    "SteelIOtherProfiles",
    "SteelProfilesGB",
    "SteelProfilesUS",
    "SteelProfilesRU",
    "SteelProfilesJP",
    "SteelParams",
    "SteelRHSProfiles",
    "SteelSHSProfiles",
    "TimberMaterial",
    "TimberGrades",
    "TimberLoadDuration",
    "TimberParams",
    "TimberServiceClasses",
    "WindLoads",
    "available_annexes",
    "db",
    "get_annex",
    "register_annex",
    "unregister_annex",
    "wind",
    "get_spec_params",
    "spectrum",
    "local_name",
    "locale",
    "locales",
    "get_national_params",
    "seismic_get_params",
    "wind_get_params",
    "NationalParams",
    "LocaleData",
    "UnitSystem",
    "UnitType",
    "Default",
    "SI",
    "kN_mm",
    "N_mm",
    "crosssection",
    "section_properties",
    "stress",
    "Concrete",
    "Reinforcement",
    "Prestress",
    "Steel",
    "Weld",
    "Timber",
]


def __getattr__(name: str) -> object:
    """Forward the deprecated ``eurocodepy.dbobj`` to :mod:`eurocodepy.dbase` (PEP 562)."""
    if name == "dbobj":
        from eurocodepy import dbase  # noqa: PLC0415

        return dbase.__getattr__("dbobj")
    msg = f"module {__name__!r} has no attribute {name!r}"
    raise AttributeError(msg)
