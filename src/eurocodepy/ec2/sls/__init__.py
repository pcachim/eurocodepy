# Copyright (c) 2024 Paulo Cachim
# SPDX-License-Identifier: MIT

"""Eurocode 2 SLS (Serviceability Limit State).

Creep and shrinkage according to EN 1992-1-1.
"""
from eurocodepy.ec2.sls import (
    creep as creep,
    shrinkage as shrinkage,
)
from eurocodepy.ec2.sls.creep import creep_coef as creep_coef
from eurocodepy.ec2.sls.shrinkage import shrink_strain as shrink_strain


__all__ = [
    "creep",
    "shrinkage",
    "creep_coef",
    "shrink_strain",
]
