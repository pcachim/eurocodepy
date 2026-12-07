# Eurocode 5 module: `ec5`

## Overview

The `ec5` module provides tools for the design of timber structures according to
EN 1995-1-1: material classes, modification factors and design values, for the 2004 edition and for
the second generation (EN 1995-1-1:2025).

Strengths and moduli are in MPa.

---

## Materials

### `Timber` and its products

```python
from eurocodepy.ec5.materials import SolidTimber, Glulam

t = SolidTimber("C24")
t.fmk      # characteristic bending strength [MPa]
t.ft0k     # tension parallel to grain
t.fc0k     # compression parallel to grain
t.fvk      # shear
t.E0mean   # mean modulus parallel to grain [MPa]
t.E0k      # 5th percentile modulus [MPa]
t.Gmean    # mean shear modulus [MPa]
t.rhok     # characteristic density [kg/m³]
t.rhom     # mean density [kg/m³]
t.safety   # γM (Table 2.3)

g = Glulam("GL28h")        # GL20h … GL32h (homogeneous) and GL20c … GL32c (combined)
```

| Class | Product |
|-------|---------|
| `SolidTimber` (alias `ST`, `Softwood`, `Hardwood`) | sawn timber, strength classes C and D |
| `Glulam` (alias `GL`) | glued laminated timber |
| `CLT`, `LVL` | not implemented (the grade tables are missing) |

### `ServiceClass` and `LoadDuration`

`ServiceClass`: `SC1`, `SC2`, `SC3`, `SC4`. `LoadDuration`: `Permanent`, `LongDuration`,
`MediumDuration`, `ShortDuration`, `Instantaneous`.

### `k_mod` and design values

```python
from eurocodepy.ec5.materials import ServiceClass, LoadDuration

kmod = t.k_mod(ServiceClass.SC1, LoadDuration.MediumDuration)       # 0.8 (Table 3.1)
d = t.design_values(ServiceClass.SC1, LoadDuration.MediumDuration)   # fmd, ft0d, fc0d, fvd, fc90d, ft90d, kmod, safety
d["fmd"]                                                            # kmod·fmk/γM [MPa]
```

`GetTimberDesignValues(timber, combos, service_class=ServiceClass.SC1)` returns the design values of each
combination of a `Loads`: `kmod` is that of the shortest action in the combination (EN 1995-1-1, 3.1.3(2)),
`attributes["loadduration"]` of a `LoadCombination` overrides it, and serviceability combinations give
`{"design": False}`.

```python
from eurocodepy.ec1 import Load, LoadType, Loads
from eurocodepy.ec5.materials import GetTimberDesignValues

loads = Loads()
loads.add(Load("G", LoadType.PERMANENT, 1.0, 1.35, 0.0, 0.0, 0.0))
loads.add(Load("W", LoadType.WIND, 0.0, 1.5, 0.6, 0.2, 0.0))
values = GetTimberDesignValues(t, loads.get_ULS_combos().values(), ServiceClass.SC2)
{name: v["kmod"] for name, v in values.items()}          # short-term kmod in the combinations with wind
```

---

## Compliance

Values follow EN 1995-1-1:2004+A2:2014 and EN 1995-1-1:2025.

## Further reading

- [EN 1995-1-1 — Design of timber structures](https://eurocodes.jrc.ec.europa.eu/EN-Eurocodes/eurocode-5-design-timber-structures)
