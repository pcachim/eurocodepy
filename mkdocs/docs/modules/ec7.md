# Eurocode 7 module: `ec7`

## Overview

The `ec7` module provides the soils of geotechnical design according to EN 1997-1: soil definitions,
partial factors of the design approaches and the seismic soil parameters of EN 1998-5.

`Soil(friction_angle=30.0)` takes degrees and stores radians.

---

## Soil materials

### `Soil` and `SoilEnum`

```python
from eurocodepy.ec7 import Soil, SoilEnum

soil = Soil("Dense sand", unit_weight=19.0, friction_angle=34.0, cohesion=0.0)   # degrees, kN/m³, kPa
soil.unit_weight, soil.friction_angle, soil.cohesion          # friction_angle in radians
soil.is_drained, soil.is_coherent, soil.young, soil.poiss, soil.ks, soil.sig_adm

SoilEnum.Sand, SoilEnum.Clay, SoilEnum.Gravel, SoilEnum.Rock   # typical soils
```

### `SoilSafetyFactors` and `SoilSafetyFactorsEnum`

Partial factors of the geotechnical design approaches (EN 1997-1).

```python
from eurocodepy.ec7 import SoilSafetyFactorsEnum

sf = SoilSafetyFactorsEnum.STRGEO_A2
sf.phi, sf.c, sf.cu, sf.gamma                  # on tan φ', c', cu and γ
sf.perm_unfav, sf.var_unfav                    # on actions
sf.bearing, sf.slide                           # on resistances
```

Members (each is a `SoilSafetyFactors`): `EQU`, `EQU_ACC`, `STRGEO_A1`, `STRGEO_A2`, `STRGEO_B`, `STRGEO_C`, `STRGEO_ACC`, `STRGEO_SLS`.

### Seismic parameters

```python
from eurocodepy.ec7 import get_soil_seismic_parameters

params = get_soil_seismic_parameters("S1", "PT", "C", "ii", "PT1", "1_2")   # name, code, soil, class, spectrum, zone
params.alpha, params.smax, params.avg_ahg, params.r
params.kh, params.kv                             # horizontal and vertical seismic coefficients
```

### `SoilSurcharge`

`SoilSurcharge(q=10.0, psi0=0.6, psi1=0.4, psi2=0.2)`: a surcharge on the soil surface with its combination coefficients.

---

## Compliance

Values follow EN 1997-1:2004 and EN 1998-5.

## Further reading

- [EN 1997-1 — Geotechnical design](https://eurocodes.jrc.ec.europa.eu/EN-Eurocodes/eurocode-7-geotechnical-design)
