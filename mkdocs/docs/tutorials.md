# Tutorials

Step-by-step worked examples that take you from zero to a working calculation.
Each tutorial is self-contained — copy, paste, and run.

---

## Tutorial 1 — Concrete and reinforcement (EN 1992)

This tutorial shows how to define concrete and reinforcement materials, in the
first and in the second generation of EN 1992-1-1.

```python
import eurocodepy as ec

# 1. Define materials
concrete = ec.Concrete('C30/37')   # fck = 30 MPa
reinf    = ec.Reinforcement('B500B')  # fyk = 500 MPa

print(f"fck  = {concrete.fck} MPa")
print(f"fcd  = {concrete.fcd:.2f} MPa")   # design value (fck / γc)
print(f"fyk  = {reinf.fyk} MPa")
print(f"fyd  = {reinf.fyd:.2f} MPa")      # design value (fyk / γs)

# 2. The same materials with the second-generation code (EN 1992-1-1:2023)
concrete23 = ec.ec2.get_concrete('C30/37', edition='2023')   # fcd = η_cc·k_tc·fck/γc, Eq. 5.3
reinf23 = ec.ec2.Reinforcement('B500B', edition='2023')
print(f"fcd (2023) = {concrete23.fcd:.2f} MPa,  fyd (2023) = {reinf23.fyd:.2f} MPa")

# For fck > 40 MPa the 2023 design strength is reduced by η_cc, and k_tc depends on the loading
c50 = ec.ec2.get_concrete('C50/60', edition='2023', loading='other')
print(f"C50/60: η_cc = {c50.eta_cc:.3f}, k_tc = {c50.k_tc}, fcd = {c50.fcd:.2f} MPa")
```

---

## Tutorial 2 — Design response spectrum (EN 1998, Portuguese NA)

This tutorial generates and plots the horizontal elastic design spectrum for a
building in Lisbon using the Portuguese National Annex.

```python
import eurocodepy as ec

# Spectrum parameters
# locale   : 'PT'  — Portuguese national annex
# code     : 'PT1' — type 1 spectrum (continental Portugal)
# imp_class: 'II'   — importance class II (ordinary buildings)
# soil     : 'C'    — medium-dense soil (Vs,30 = 180–360 m/s)
# zone     : '1_2'  — seismic zone 1.2
# behaviour: 3.0    — behaviour factor q for ductile frame

spec = ec.spectrum.get_spectrum_ec8(
    locale='PT',
    code='PT1',
    imp_class='II',
    soil='C',
    zone='1_2',
    behaviour=3.0,
)

# Print a few values
print("ag   =", spec.attrs['a_g'], "m/s2")   # design ground acceleration
print("S    =", spec.attrs['S'])             # soil factor
print("peak =", spec['value'].max(), "m/s2") # largest ordinate of the design spectrum

# Plot (show=True opens the window)
ec.spectrum.draw_spectrum_ec8(spec, show=False)

# Export to CSV for use in structural analysis software
ec.spectrum.write_spectrum_ec8(spec, filename='spectrum_PT1_II_C_1_2.csv')
```

---

## Tutorial 3 — Load combinations (EN 1990)

This tutorial builds a set of ULS and SLS load combinations from individual loads.

```python
from eurocodepy.ec1 import Load, LoadType, Loads

# Each load carries its partial factors (γ favourable and unfavourable) and ψ0, ψ1, ψ2
loads = Loads()
loads.add(Load("Self-weight", LoadType.PERMANENT, 1.0, 1.35, 0.0, 0.0, 0.0))
loads.add(Load("Live load",   LoadType.LIVE,      0.0, 1.50, 0.7, 0.5, 0.3))
loads.add(Load("Wind",        LoadType.WIND,      0.0, 1.50, 0.6, 0.2, 0.0))
loads.add(Load("Snow",        LoadType.SNOW,      0.0, 1.50, 0.5, 0.2, 0.0))

# ULS combinations (EN 1990 expression 6.10): {name: LoadCombination}
for name in loads.get_ULS_combos():
    print(name)

# SLS combinations: characteristic (SLS-K), frequent (SLS-FR) and quasi-permanent (SLS-QP)
for name, combo in loads.get_SLS_combos().items():
    if combo.type.value == "SLS-QP":
        print(name)

# Apply a combination to the values of the loads (here kN/m²)
values = {"Self-weight": 10.0, "Live load": 5.0, "Wind": 3.0, "Snow": 1.5}
combo = next(iter(loads.get_ULS_combos().values()))
print(sum(f * values[k] for k, (_, f) in combo.factors.items()))
```

---

## Tutorial 4 — Timber design strength (EN 1995)

This tutorial gets the design bending strength of a solid timber member from its strength class, the
service class and the load duration.

```python
from eurocodepy.ec5.materials import SolidTimber, ServiceClass, LoadDuration

# Define timber grade
timber = SolidTimber('C24')

# Material properties
print(f"fm,k  = {timber.fmk} MPa")        # characteristic bending strength
print(f"E0,mean = {timber.E0mean} MPa")   # mean modulus of elasticity

# Modification factor for Service Class 1, Medium-term loading
kmod = timber.k_mod(
    service_class=ServiceClass.SC1,
    load_duration=LoadDuration.MediumDuration,
)
print(f"kmod  = {kmod}")

# Design bending strength
fm_d = kmod * timber.fmk / timber.safety     # γM = 1.3 for solid timber (Table 2.3 EN 1995)
print(f"fm,d  = {fm_d:.2f} MPa")

# The same, in one call
print(timber.design_values(ServiceClass.SC1, LoadDuration.MediumDuration)["fmd"])
```

---

## Tutorial 5 — Steel grade and section (EN 1993)

The properties of a steel grade and of a rolled I section (EN 1993-1-1). Profile properties are in cm.

```python
import eurocodepy as ec

# Steel section (catalogue units: cm, cm², cm⁴)
steel   = ec.Steel('S355')
profile = ec.ec3.ProfilesI['IPE300']

print(f"fy   = {steel.fyk} MPa")
print(f"A    = {profile.A} cm²")
print(f"Iy   = {profile.Iy:.0f} cm⁴")

```
