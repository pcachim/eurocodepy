# Copyright (c) 2024 Paulo Cachim
# SPDX-License-Identifier: MIT

"""Eurocode 5 Timber Module.

This module provides classes and functions for Eurocode 5 timber design.
It includes properties for different timber grades and types, as well as calculations
for serviceability and ultimate limit states.
it also includes vibration and deformation calculations.
"""

from eurocodepy.ec5.materials import (
    CLT as CLT,
    GL as GL,
    LVL as LVL,
    ST as ST,
    Glulam as Glulam,
    Hardwood as Hardwood,
    LoadDuration as LoadDuration,
    RiskClass as RiskClass,
    ServiceClass as ServiceClass,
    Softwood as Softwood,
    SolidTimber as SolidTimber,
    Timber as Timber,
    TimberClass as TimberClass,
    TimberForcesType as TimberForcesType,
    TimberGrades as TimberGrades,
    TimberProduct as TimberProduct,
    TimberType as TimberType,
    GetTimberDesignValues as GetTimberDesignValues,
)

__all__ = [
    "CLT",
    "GL",
    "LVL",
    "ST",
    "Glulam",
    "Hardwood",
    "LoadDuration",
    "RiskClass",
    "ServiceClass",
    "Softwood",
    "SolidTimber",
    "Timber",
    "TimberClass",
    "TimberForcesType",
    "TimberGrades",
    "TimberProduct",
    "TimberType",
    "GetTimberDesignValues",
]
