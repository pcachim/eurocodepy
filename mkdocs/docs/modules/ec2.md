# Eurocode 2 module: `ec2`

## Overview

The `ec2` module provides the materials of reinforced and prestressed concrete structures according to
EN 1992-1-1: concrete, reinforcement and prestressing steel, their partial factors, and creep, shrinkage
and relaxation. It supports the 2004 edition and the 2023 edition (second generation); see
[Editions and National Annexes](editions.md).

Strengths are in **MPa**. `time_dependent2023`, `sls.creep` and `sls.shrinkage` take the notional size
`hn` in mm and ages in days.

---

## Materials

### `Concrete`

*Code reference:* [`materials.Concrete`][eurocodepy.ec2.materials.Concrete], [`materials.get_concrete`][eurocodepy.ec2.materials.get_concrete]

```python
from eurocodepy.ec2 import Concrete

c = Concrete('C30/37')
c.fck      # characteristic compressive strength [MPa]
c.fcd      # design compressive strength (fck / γc)
c.fctm     # mean tensile strength
c.Ecm      # secant modulus of elasticity [MPa]
```

Available grades: 2004, C12/15 to C90/105; 2023 (Table 5.1), C12/15 to C100/115.

### EN 1992-1-1:2023

```python
c = Concrete('C30/37', edition='2023')                  # k_tc = 1.0 (late loading)
c = Concrete('C50/60', edition='2023', loading='other') # k_tc = 0.85
c.eta_cc, c.k_tc, c.fcd   # fcd = eta_cc * k_tc * fck / gamma_c  (Eq. 5.3)
Concrete('C30/37', edition='2023', situation='accidental').gamma_c   # 1.15 (Table 4.3)
Concrete('C30/37', edition='2023', k_cip=1.1)           # cast in the ground (4.3.3(4))

from eurocodepy.ec2 import material_partial_factors, prestress_partial_factors
material_partial_factors('2023', 'fatigue')   # gamma_s, gamma_c, gamma_ce, gamma_v
prestress_partial_factors('2023')             # Tables 4.1 and 4.2
```

`loading='late'` is `t_ref` ≤ 28 d (CN/CR) or 56 d (CS) with the design loading not expected for 3 months
after casting; `'other'` is every other case, including `fck(t)`. `Reinforcement` and `Prestress` take
`edition` and `situation` as well. The `edition=None` default is 2004.

Convenience instances are pre-created: `C20_25`, `C25_30`, `C30_37`, …, `C90_105`.

### `Reinforcement`

*Code reference:* [`materials.Reinforcement`][eurocodepy.ec2.materials.Reinforcement]

```python
from eurocodepy.ec2 import Reinforcement

r = Reinforcement('B500B')
r.fyk     # characteristic yield strength [MPa]
r.fyd     # design yield strength (fyk / γs)
r.Es      # elastic modulus [MPa]
```

Available grades: B400A/B/C, B500A/B/C, B600A/B/C, B700A/B/C, A400NR, A500NR,
A400NRSD, A500NRSD, A500EL.

### `Prestress`

*Code reference:* [`materials.Prestress`][eurocodepy.ec2.materials.Prestress]

```python
from eurocodepy.ec2 import Prestress
p = Prestress('Y1860S7 12.5')   # class and nominal diameter
p.fpk     # characteristic tensile strength [MPa]
p.fp0_1k  # 0.1% proof strength [MPa]
```

---

## Helper functions

```python
# Partial safety factors
from eurocodepy.ec2 import GammaC, GammaS, GammaCT, GammaP   # 1.5, 1.15, 1.5, 1.15 (floats)

# Time-dependent concrete strength factor
from eurocodepy.ec2 import beta_cc
s = beta_cc(t=28, s=0.25)   # βcc(t) of Eq. 3.2: 1.0 at 28 days, s = 0.25 for class N cement

# Creep and shrinkage (EN 1992-1-1:2004, Annex B)
from eurocodepy.ec2 import calc_creep_coef, calc_shrink_strain

# Creep and shrinkage (EN 1992-1-1:2023, Annex B): same model as ec2.time_dependent2023, validated
from eurocodepy.ec2 import creep_coef, shrink_strain
```

---

## Further reading

- [EN 1992-1-1 — Design of concrete structures](https://eurocodes.jrc.ec.europa.eu/EN-Eurocodes/eurocode-2-design-concrete-structures)
