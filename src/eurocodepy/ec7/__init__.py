# Copyright (c) 2024 Paulo Cachim
# SPDX-License-Identifier: MIT

"""Eurocode 7 - Geotechnical materials.

Soil materials, partial safety factors and seismic soil parameters according to
Eurocode 7 (EN 1997-1:2004).
"""

from .materials import (
    Soil as Soil,
    SoilEnum as SoilEnum,
    SoilSafetyFactors as SoilSafetyFactors,
    SoilSafetyFactorsEnum as SoilSafetyFactorsEnum,
    SoilSeismicParameters as SoilSeismicParameters,
    SoilSurcharge as SoilSurcharge,
    get_soil_seismic_parameters as get_soil_seismic_parameters,
)
from .partial_factors import (
    design_factors as design_factors,
    partial_factors as partial_factors,
)

__all__ = [
    "Soil",
    "SoilEnum",
    "SoilSafetyFactors",
    "SoilSafetyFactorsEnum",
    "SoilSeismicParameters",
    "SoilSurcharge",
    "design_factors",
    "get_soil_seismic_parameters",
    "partial_factors",
]
