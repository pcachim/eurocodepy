# Changelog

Versions up to 2026.7.28 are MIT-licensed; from 2027.0.0 on the package is licensed under the
GNU Lesser General Public License v3.0 or later.

## 2027.1.7 — 2026-12-27
### Added
- **An annex that keeps the recommended values says so** (`"recommended": true` in its edition): Portugal for EN 1994-1-1:2004, EN 1993-1-2 and EN 1995-1-2 (edition `fire`).
- **The Portuguese annex of EN 1995-1-1:2004** (NP EN 1995-1-1:2022): `load_duration` (the imposed loads of the roofs of category H are of short duration) and `vibration` (`a` = 1.3 mm/kN).
- **The Portuguese annex of EN 1993-1-1:2005** (`get_edition_patch("PT", "ec3", "2005")["ltb"]`): lateral-torsional buckling with λLT,0 = 0.2, β = 1 and the curves of its Table NA-6.5.
- **The Portuguese annex of EN 1992-1-1:2004** (`get_edition_params("ec2", "detailing", "2004", "PT")`): the spacing of the links of columns (15 φ, 300 mm) and the least diameters of columns and foundations (10 mm). It keeps the recommended value of every other parameter.
- **`ec1.bridge_climate`: the recommended values** (`annex="EU"`) of the temperature of the decks, beside the Portuguese ones: EN 1991-1-5 Figure 6.1, Table 6.1 (with the concrete box girder, `deck_type=4`), 6.1.5(1) and A.1(3). An annex without values of its own takes those of its base, else the recommended ones; `climate_annex` says which.
- **`ec8.bridge`** (new): the behaviour factor of a bridge, EN 1998-2 4.1.6: `behaviour_factor` (Table 4.1, λ(αs), expression (4.2), the reduction for inaccessible hinges), `shear_span_factor`, `vertical_behaviour_factor` (1.0).
- **`ec1.bridge_accident`** (new): the accidental actions of a bridge, EN 1991-1-7 (`pier_impact`, `deck_impact` with the reduction for the clearance, `ship_impact`), and the actions during execution, EN 1991-1-6 (`execution_loads`, `return_period`, `snow_during_execution`, `launching_friction`), with the recommended and indicative values (`data/bridge_factors.json`, `accident` and `construction`); `bridge_combos` takes the kind `construction` (γ 1.5, ψ0 = ψ2 = 1.0, no ψ1).
- **`bridge_combos`: accidental and seismic situations** (states `ULS-A` and `ULS-E`, kinds `accidental` and `seismic`): EN 1990 Table NA-A2.5, gamma 1, the main variable action at psi1 (accidental) and the others at psi2, no wind with an accidental action; an alternative tagged `alone` acts with no variable action.
- **`ec1.rail_bridge`** (the dynamic factor of EN 1991-2 6.4.5, the values of alpha) and **`bridge_combos` for railway bridges** (`Options(profile="rail")`): psi of Table NA-A2.3 for gr11 to gr31, wind 0.75/0.5/0, gamma 1.45 (1.20 for gr16 and gr17 in set B, 1.25 in set C), no wind with gr13, gr23, gr16, gr17, gr26, gr27, wind and temperature allowed together.
- **`bridge_combos`: footbridges** (`Options(profile="footbridge")`): the factors of EN 1990 Table A2.2 for gr1, Qfwk, gr2, the wind and the temperature, and Qfwk not combined with the wind or the temperature (A2.2.3(1)).
- **`ec1.bridge_climate`**: the wind and the temperature on the deck of a road bridge: the height of the reference area of the wind (EN 1991-1-4 8.3.1, Table 8.1, with or without traffic), the forces per metre in x, y and z (8.3.2 to 8.3.4), the uniform temperature of the types of deck and the linear difference (EN 1991-1-5 6.1.3 and 6.1.4.1, approach 1, ksur of Table 6.2) with the Portuguese annex. In `bridge_combos` the wind that goes with traffic has psi0 0.6 (the Portuguese annex does not limit it to F*W).
- **`ec1.bridge_combos`**: the combinations of the actions of a road bridge, EN 1990 annex A2 (persistent situations; ULS sets A, B and C, SLS characteristic, frequent and quasi-permanent), from actions with exclusive alternatives (traffic groups gr1a to gr5, a maximum and a minimum of the permanent actions, the directions of wind and temperature). Each action with several alternatives is one envelope, and each combination a sum of envelopes, instead of the product of the alternatives; the rules of A2.2.2 (gr1b alone with traffic, no wind with gr2, gr3 and gr4, the reduced wind with traffic, no wind with temperature) decide what is not combined. Values in `data/bridge_factors.json` (Tables A2.1 and A2.4 and the Portuguese National Annex: 6.10 only, no infrequent combination). Not made: rail, footbridges, accidental, seismic and execution situations.

### Fixed
- **Moments of the steel sections added in 2027.1.6** (IPN, HL, HD, HP, UPE, UPN, U, the other IPE and HE, GB, US, RU and JP: 828 sections): `Mel_Rd` and `Mpl_Rd` were ten times too small; they are in kN·m now, as the I table. Reported by Mikhail Nezhinsky (#6), like the next two.
- **Shear resistance of the hollow sections** (SHS, RHS and CHS: 410 sections): `Vpl_Rd` lacked the 1/√3 of EN 1993-1-1 (6.18) and was 73 % too large.
- **Material grades**: `ftk` of B500A, B700A, B700B, B700C and B450B; `fpk` of Y1670S7_15_2 (and its `fp0_1k`, 1470), Y1860S3_6_5a, Y1860S3_7_5a, Y1960S3_4_8 and Y2160S7_6_85; `d` of Y1770C6_0 and Y1860S7_16_0a; stiffness, strength or density of C30 and D40 (EN 338), and of GL22h, GL24h, GL32h, GL20c and GL28c (EN 14080).
- **`ec3.ProfileI` with `UserDefined=True`** stopped with an `AttributeError`, and its `Iy`, `Iz`, `Wpl` and shear resistances were wrong. The resistances follow the `fyd` given.
- **`ProfileI.update_strength`** divided by `gamma_M0` again at each call; `fyd` is now the design strength, `fyd / gamma_M0`.
- **`kdef` of plywood (EN 636-3), 2004 edition**: 0.8, 1.0 and 2.5 (EN 1995-1-1 Table 3.2), not those of solid timber.
- **C5x6.7 (US)**: the catalogue gives the properties of a flange of 47 mm, and the section has 1.75 in (44.5 mm). `I` and `Wel` are those of the American table; `Wpl`, `IT`, `Iw`, `ys` and `ym` are estimated from the catalogue's and the geometry.
- **Labels and small data**: the prestressing wires are of EN 10138-2 and the strands of EN 10138-3 (they were exchanged); the names of the bars D10, D12, D16 and D18; the area of `Mesh_30_30`.

## 2027.1.6 — 2026-12-19
### Added
- **`ec3.bolts`**: resistance of one bolt to EN 1993-1-8, 2005 and 2024: shear, bearing, tension, punching, shear with tension, preload, slip, long joints, packings and spacing limits.
- **`ec3.welds`**: welds to EN 1993-1-8, 2005 and 2024: correlation factor, directional and simplified methods, stresses on the throat, filler metal of another strength, effective length and long joints.
- **More steel sections** (ArcelorMittal catalogue, 2009; lengths in cm, areas in cm², inertias in cm⁴, resistances for S235 with γM0 = 1.0, as the I table):
  - European, next to `SteelIProfiles`, `SteelRHSProfiles`, `SteelSHSProfiles` and `SteelCHSProfiles`: `SteelIPNProfiles`, `SteelHLProfiles`, `SteelHDProfiles`, `SteelHPProfiles`, `SteelUPEProfiles`, `SteelUPNProfiles`, `SteelUProfiles` (commercial channels), `SteelEqualAngleProfiles`, `SteelUnequalAngleProfiles`, `SteelTProfiles` and `SteelIOtherProfiles` (the IPE A, AA, O and R, IPE 750, HE AA, HE C and the heavy HE that `SteelIProfiles` does not have).
  - Other countries, one file and one dictionary each, with the tables in `["families"]`: `SteelProfilesGB` (UB, J, UC, UBP, PFC, CH), `SteelProfilesUS` (W, S, HP, C, MC, L; `Section` is the imperial designation and `Metric` the metric one), `SteelProfilesRU` (HG, UE) and `SteelProfilesJP` (H).
  - The values have the three significant figures of the catalogue; the 90 sections of `SteelIProfiles` were found again in it and agree to 3 % (except It and Iw, up to 4 %).

## 2027.1.4 — 2026-12-16
### Added
- **`ec7.partial_factors(annex)` and `ec7.design_factors(limit_state, situation, annex, approach)`**: the partial factors of EN 1997-1 Annex A (actions, soil parameters and resistances of spread foundations, retaining structures, slopes, piles and anchorages), the correlation factors of Tables A.9 to A.11 and the model factors, for persistent, accidental and seismic (EN 1998-5 3.1(3)) design situations; data in `Editions.ec7` of `eurocodes.json`.
- **Portuguese annex of EN 1997-1** (`annex="PT"`): design approach 1 only, the accidental factors of Tables NA.I to NA.III, also used in seismic situations (NP EN 1998-5 NA), `ξ1` of Table NA-A.9, the model factors 1.5 (piles from ground parameters) and 1.1 (uplift with seepage) and the 1.5 of NA-11.5.1 for slopes where it controls serviceability.

## 2027.1.2 — 2026-12-12
### Fixed
- **`ec1.combos`: permanent actions only.** The ULS and SLS generators work with no variable actions (the SLS one raised `UnboundLocalError`), and leave
  out the empty combinations.

## 2027.1.1 — 2026-12-11
### Fixed
- **`ec2.materials.sigma_c`, the parabola-rectangle**: the parabola is that of EN 1992-1-1 (3.17), `fcd (1 - (1 - eps/eps_c2)^n)`; it was `fcd (2 eps/eps_c2 - (eps/eps_c2)^n)`, which is the same only for n = 2 (up to C50/60) and, for the high-strength classes, neither reached fcd at eps_c2 nor started with the right slope. A strain of tension gives no stress (it gave a negative one, or nan for n not whole).
### Added
- **`ec1.wind.pitched`: monopitch and duopitch roofs** (EN 1991-1-4 §7.2.4 and §7.2.5): the zones of Figs. 7.7 and 7.8 (`mono_roof_zones`, `duo_roof_zones`) and the coefficients of Tables 7.3a, 7.3b, 7.4a and 7.4b (`roof_cpe`, data in `wind_pitched_roofs.json`, checked against NP EN 1991-1-4:2010), with the arrangements of signs where the table gives both (`variants`, never mixed in one face) and the interpolation between values of the same sign.
- **`ec1.wind.dynamic`: the structural factor `cs cd`** (EN 1991-1-4 §6 and Annexes B and F): `cscd_is_one` (the criteria of §6.2(1), note 1), `cscd_annex_b` (the detailed procedure: `L(z)`, `B²`, `R²`, `ν`, `kp` and `cs cd`, for a structure that vibrates in its fundamental mode along the wind), `fundamental_frequency` (`n1 = 46 / h`, F.2) and `STRUCTURAL_DAMPING` (table F.2). The aerodynamic damping `delta_a` is left out, on the safe side.
- **`ec1.wind.c_prob(p, K, n)` and `c_prob_of(return_period, locale)`**: the probability factor `cprob` of EN 1991-1-4 §4.2(2)P (expression 4.2, note 2) for a return period other than 50 years, with the `K` and `n` of the annex (`wind_parameters(locale)["cprob"]`; recommended 0.2 and 0.5, Portuguese 0.11 and 1.0).
- **`ec8.phi_factors(locale)`**: the factors `phi` of EN 1998-1 Table 4.2 (4.2.4(2), `psi_E,i = phi psi_2,i` for the mass of the variable loads): `roof` 1.0, `correlated` 0.8 and `independent` 0.5 (categories A to C), `storage` 1.0 (D to F and archives). The recommended values are in the seismic data of `EU` (`phi`); an annex can give its own in `loads.seismic.phi`.

### Changed (national annexes)
- **UK annex (`UK.json`, snow only)**: NA to BS EN 1991-1-3:2003 with corrigendum 1: the ground snow load of the map zones (1, 2, 3, 4, 5, 6.5: 0.30 to 0.85 kN/m² at 100 m) with `sk = [0.15 + (0.1 Z + 0.05)] + (A - 100) / 525` (NA.2.8), `Cesl` 2.0, `Ce` 1.0 for every topography and `Ct` 1.0. New form of the ground snow of an annex, `zone_additive` (`s_ref`, `A_ref`, `D`), read by `ec1.snow.ground_snow_load`. The wind NA of the UK (map and charts) is not in this file.
- **Municipality data (`eurocode_data_portugal`)**: Caminha and Viana do Castelo had `Zona D` as the wind zone, which is not a zone of the annex (it comes from the ECLoads shapefile, where D is a municipality with no coast and no relief); both are `Zona B`, as their highest point is over 600 m (CSV, JSON and XLSX). `data/eurocode_data_portugal.md` says what `Zona A`, `B` and `C` mean in the file.
- **An annex over another**: `base` in the file of an annex (`"PT"`, another registered annex, or `"EU"` for the recommended values). What the annex does not give is that of its base, object by object (anything else is replaced), read when the annex is registered: `{"country": "X-1", "base": "PT", "loads": {"wind": {"c_season": 0.9}}}` is the Portuguese annex with one factor. An unknown base, an empty one or the annex itself is refused.
- **French annex (`FR.json`, seismic only).** The NF EN 1998-1/NA (December 2007) leaves the spectrum to the French Administration; the values are those of the Arrêté of 22 October 2010 (art. 2 and 4, consolidated): codes `FR-1-4` (zones 1 to 4: agR 0.4, 0.7, 1.1, 1.6 m/s²) and `FR-5` (zone 5, the Antilles: agR 3.0 m/s²), γI 0.8, 1.0, 1.2, 1.4, S that does not depend on ag, the corner periods of each ground type, the vertical spectrum as amended on 19 July 2011 (avg/ag 0.9 and 0.8) and β = 0.2.
- **An annex that gives no live loads has the recommended categories**: `ec1.live_categories_table(locale)`, which `action_factors` and `live_load_values` use (an unknown locale is still refused).
- **`beta`, `c_dir` and `c_season` are data of the annexes** (EU and PT: 0.2, 1.0, 1.0): `ec8.lower_bound_factor(code)` and `ec1.wind.wind_parameters(locale)` (the wind of an annex over the recommended one). `ec1.wind.k_r(z_0, z_0II)` (eq. 4.5), which `c_r` uses.
- **The spectra are read from the data of the annexes.** Each annex lists its spectrum codes in `Codes` of its seismic data (`CEN-1`, `CEN-2` in the recommended values; `PT-1`, `PT-2`, `PT-A` in `PT.json`), with their name, their zones as written and the tables they come from. `get_spectrum_parameters` and `get_vertical_spectrum_parameters` read the code from there instead of tables written in the code, so a new annex (`register_annex`) brings its own spectra. New: `seismic_codes()`, `soil_parameters(code, soil)` (`S_max`, `S_min`, `a_g1`, `a_g2` and the corner periods) and `reference_acceleration(code, zone)`. The values are the same as before for every code, zone, importance class and ground type.
- **Ground snow load of an annex**: `ec1.snow.ground_snow_load(zone, altitude, locale)` with the `ground` entry of the snow of the annex (`PT.json`: `sk = Cz [1 + (A / 500)²]`, Cz of zones Z1, Z2, Z3).
### Fixed (seismic)
- `S_max` of ground type D for the recommended type 2 spectrum was 1.88 in the database; it is 1.8 (EN 1998-1 Table 3.3). `get_spectrum_parameters` was right (its own tables); `get_spec_params` with `CEN_2` gave up to 1.88.
### Added (seismic)
- **Vertical spectrum** of EN 1998-1: `get_vertical_spectrum_parameters` (`avg` with the importance factor, `T_B`, `T_C`, `T_D` of Table 3.4 or of Table NA-3.4 of the Portuguese annex), `calc_vertical_elastic_spectrum` (§3.2.2.3, eqs. 3.8 to 3.11) and `calc_vertical_spectrum` (§3.2.2.5(5), the design spectrum with `avg` and `S` = 1). The corner periods are in `VerticalSpectrum` of the seismic data (EU and PT).
### Fixed (seismic)
- `avg_ahg` of the recommended values was 0.5 for both types: it is 0.90 for type 1 and 0.45 for type 2 (EN 1998-1 Table 3.4). This also changes `kv` of `ec7.materials` for CEN type 1 (`avg/ag` > 0.6: `kv = 0.5 kh`, EN 1998-5 §7.3.2.2(7)).

## 2027.1.0 — 2026-12-07
### Removed
- **Member design is no longer part of the package.** The ULS and SLS checks of members (`ec2.uls`, `ec2.uls2023`, `ec2.fire`, the crack width and deflection checks of `ec2.sls`, `ec3.uls`, `ec5.uls`, `ec5.uls2025`, `ec5.sls`, and the bearing resistance and earth pressures of `ec7`) and the names `ec2`, `ec3`, `ec5` and `ec7` re-exported from them are gone, with their tests, validation and documentation. `eurocodepy` keeps the database, the materials, the actions (EC1), the seismic spectra (EC8), the National Annexes, units, section properties, calculation reports, creep and shrinkage, and steel section classification. Versions up to 2027.0.13 keep the modules under their licence.
### Fixed (wind)
- Fixed `s_coef` downwind of a hill (EN 1991-1-4 Annex A): the exponent uses `x/Ld`, not `x/Lu`.
### Added (wind)
- `ec1.wind.coefficients`: pressure coefficients and zones of rectangular buildings (EN 1991-1-4 §7.2): vertical walls, flat roofs with sharp eaves or parapets, default `cpi`, `cpe` by loaded area, windward reference heights and the lack of correlation factor.
### Changed (combinations)
- **Snow cases are alternatives**: each is a complete arrangement (undrifted, drifted) and two are never summed in a combination. A model that split one snow action into several cases to add them must now put them in one case.
### Added (actions)
- `ec1.snow`: `mu1(alpha)`, `roof_snow_load(sk, mu, ce, ct)` and the recommended `Ce`, `Ct` (`snow_parameters`); the arrangements of pitched and cylindrical roofs (`pitched_roof`, `cylindrical_roof`), the drift below a taller construction (`abutting_roof`) and the exceptional ground snow (`exceptional_ground_snow`; `Cesl` 2.5 in the Portuguese annex).
- `ec1.thermal`: the uniform temperature of buildings with the values of the Portuguese annex (`T0`, interior temperatures, colour of the surface, altitude correction), in `PT.json`. The annexes take `snow` and `thermal` loads.
### Fixed (actions)
- Portuguese national annex, wind: `zmin` of terrain category II is 3 m (it had the 2 m of EN 1991-1-4).
- `ec1.combos`: temperature cases were left out of every combination of a model without wind cases, and with wind cases every combination had a temperature. Each wind case now combines with each temperature case and without temperature (temperature cases are never summed).
- `ec1.wind.v_p` returned `(1 + 7 Iv) vm`, without the square root: the peak velocity is `sqrt(1 + 7 Iv) vm`, so that `0.5 rho vp^2` is `q_p` (which was right).

## 2027.0.12 — 2026-10-20
### Added
- `ec2.sls.crack_opening_rect` and `is_cracked_rect`: the crack width (EN 1992-1-1 §7.3.4) and the cracking check of a rectangular
  section for arrays of stations at once (`As`, `Asc`, `M`, `N` as arrays), with the same numbers as `crack_opening` / `is_cracked`
  one station at a time (`tests/test_crack_rect_vs_scalar.py`). Releases before this one do not have them.
- CLT and LVL strength categories of EN 1995-1-1:2025 Annex N (Tables N.1-N.3) in `Materials.Timber.Grade`, so they exist in every
  edition: `CL24`, `LVL32P`/`35P`/`48P`/`50P`/`80P` and `LVL22C`/`25C`/`32C`/`36C`/`70C`/`75C` (a manufacturer's declared value
  or a property not produced is `null`). `TimberClass` returns `CLT`/`LVL` for them; `CLT` and `LVL` now work (the grade lists
  looked for `GL` labels). CLT has no `k_mod` in 2004, so `k_mod` raises `KeyError` there.
- Logo (`mkdocs/docs/assets/logo-mark.svg`, `logo.svg`): the symbol is the logo and favicon of the documentation site, and the logo with
  the name is at the top of the README (not on the site home page, which already has it in the header).

### Changed
- The M-N solver of `ec2.uls.bend_axial` is faster and vectorised (Illinois root finder instead of bisection, the concrete
  block force evaluated for arrays); same results (`tests/test_strain_vs_reference.py` compares with the previous solver).
- Less copying of the database: `dbase.get_edition_data_ro` returns the edition data without a copy for read-only use, and
  `ec2.materials` uses it.

## 2027.0.11 — 2026-10-14
### Added
- `UnitSystem.density` and `UnitSystem.power`; `convert_to` / `convert_from` support `TEMPERATURE` (differences), `DENSITY`, `WORK`,
  `ENERGY` and `POWER`.
- Documentation:
  - The home page is generated from `README.md` (`mkdocs/scripts/gen_index.py`: what is marked `docs:skip` goes, links to repository
    files become GitHub links, the navigation is added), so there is one text instead of two. The README is rewritten to the current API
    (grades, 2023 edition, annexes, units, reports; its examples ran against signatures that no longer exist).
  - The clause map and the EC2 pages link to the code reference.
  - `tests/test_docs_examples.py` also runs the code of the README and checks the code fences of every page.
- `tools/publish_release.sh` builds the documentation with `--strict` before tagging and deploys it (`mkdocs gh-deploy`) after the release.

### Changed
- `ec2/uls2023/__init__.py` lists the 2004 names it re-exports explicitly instead of `from eurocodepy.ec2.uls import *` (same result at
  run time). The code reference documented the 2004 functions under `ec2.uls2023.shear`, `torsion`, `punch`, `column` and
  `shear_torsion`, because `griffe` resolved those names through the star import.
- The code reference has no pages for private modules or for files that are not importable names (a stray `forces copy.py` had one).
- The 131 docstring warnings of the API reference are fixed (parameters documented with their types and the names of the signature,
  return annotations added where only the docstring had the type); `mkdocs build --strict` passes.
- `.gitignore`: `mkdocs/scripts/` is no longer ignored (the pattern `[Ss]cripts` hid `gen_ref_pages.py` and the other generators, which the
  documentation build needs).

### Fixed
- Unit systems (`units`, `ec1.forces`, `ec1.stresses`):
  - `SlabForce` and `ShellForce` converted `m_xx`, `m_yy`, `m_xy` as moments, but they are moments per unit width (kNm/m), which
    have the dimension of a force: `kN_m → N_mm` gave a factor 1·10⁶ instead of 1·10³ and `kN_m → kN_mm` 1·10³ instead of 1.
  - `TemperatureUnit.C` and `.K` had the same value, so `Enum` made `C` an alias of `K` (no Celsius at all); each member now carries
    `(scale, name)`. `UnitSystem.convert_temperature` compared a number with an enum member and used wrong formulas for every
    scale; it is rewritten through kelvin.
  - `convert_to` and `convert_from` returned 0.0 silently for `TEMPERATURE`, `DENSITY`, `WORK`, `ENERGY` and `POWER`; an unsupported
    type now raises `ValueError`.
  - `BaseStress.convert_to` did not convert and `Stresses3d.convert_to` / `Stresses2d.convert_to` raised `AttributeError`
    (they scaled fields that do not exist); adding stresses of different systems ignored the conversion. Stresses convert
    as pressures, return a copy, and `+` and `-` convert the second operand.

## 2027.0.10 — 2026-10-13
### Added
- Documentation: `modules/ec2` split into an index with the unit and sign conventions, EN 1992-1-1:2004, EN 1992-1-1:2023 and membranes/slabs/shells
  pages; a generated clause map of `uls2023` (`mkdocs/scripts/gen_clause_map.py`); a page on editions, national annexes and the `dbobj`
  migration; EC2 examples corrected. `tests/test_docs_examples.py` runs the code blocks of every page.
- **EN 1992-1-1:2023 Clause 4 (basis of design) in the database** (`Editions.ec2["2023"].partial_factors`):
  Table 4.3 (`γs`, `γc`, `γce` incl. the tested-`Ecm` value 1,3, `γv` for persistent/transient, fatigue,
  accidental and serviceability), `γSH` (4.3.1), `k_cip` (4.3.3(4)), Table 4.2 (`γP,fav/unfav`,
  `γΔP,sup/inf`) and Table 4.1 (`r_sup`/`r_inf` by type of prestress).
  `ec2.material_partial_factors(edition, situation)` and `ec2.prestress_partial_factors(edition)` read them.
- `Concrete`, `Concrete.from_fck`, `Reinforcement` and `Prestress` take `edition=` and `situation=`.
  With `edition="2023"`, `Concrete` uses the 2023 grades (incl. C100/115) and `Ecm`, and
  `fcd = η_cc·k_tc·fck/γc` (Eqs. 5.3-5.4, `η_cc = (40/fck)^(1/3) ≤ 1`) and `fctd = k_tt·fctk,0.05/γc`
  (Eq. 5.5), with the new attributes `eta_cc`, `k_tc`, `k_tt`, `gamma_ce`, `gamma_v`. `loading="late"`
  (default, `k_tc` = 1,0, `k_tt` = 0,8) or `"other"` (0,85 / 0,7) selects `k_tc`/`k_tt`; `k_cip=` multiplies `γc`.
  The 2023 `fcd` is not rounded. The default edition (2004) is unchanged.
- `ShearInput`, `SlabInput`, `MembraneInput`, `ShearTorsionInput` and `PunchInput` have
  `from_partial_factors(edition, situation, **fields)`, which sets `gamma_c`, `gamma_s` and `gamma_v` (Table 4.3)
  for the design situation (and `edition` in `PunchInput`), so the accidental/fatigue values need not be typed in.
- **EN 1992-1-1:2023 shear (Clause 8.2)**: `ec2.uls2023.shear` has the formulae of 8.2.1-8.2.6 (units m, MPa, kN):
  `ddg`, `τEd`, `τRdc,min` (8.20), `τRd,c` (8.27), the shear span `acs`/`av`/`kvp` (8.29-8.31), the effect of an
  axial force or prestress (8.32-8.37), planar members (8.21-8.26, 8.38-8.40), `cot θmin` (8.41), the
  compression field with vertical or inclined reinforcement (8.42-8.44, 8.58-8.63), the strain-based `ν` and chord
  forces (8.45-8.53, 8.56), concentrated loads near supports (8.55, 8.57), ducts (8.54), shear with transverse
  bending (8.64), web-flange shear (8.65-8.72) and interfaces (8.73-8.78, Table 8.2 in
  `Editions.ec2["2023"].shear_interface`). `ec2.uls2023.ShearInput` / `eurocode2_shear_check` /
  `ShearResult` run the 8.2.1 procedure (τRdc,min, τRd,c, then the flattest non-crushing strut with
  `ν = 0,5`, `cot θ ≤ cot θmin`) with `trace=` support. The 2004 shear functions keep their names in
  `uls2023`. Not covered: 8.2.2(8)-(11).
- **EN 1992-1-1:2023 detailing (Clause 12)**: `ec2.uls2023.detailing` has the minimum reinforcement rules (Eqs. 12.1-12.4,
  `ρw,min` with the class B/C reductions, `kdc`, `Mcr`), the beam (Table 12.1), slab (Table 12.2), column (Table 12.3)
  and wall/deep beam (Table 12.4) requirements, the shift of the moment curve (12.5)-(12.6), the punching-shear
  reinforcement limits (`φw,max`, Eqs. 12.7-12.9, spacings of Figure 12.7) and the integrity reinforcement against
  progressive collapse (Eqs. 12.10-12.12). The tables are NDPs (EC values).
- `uls2023.ShearInput.asw_min_s` now defaults to `None`: the minimum shear reinforcement is `ρw,min` of Eq. (12.4);
  `0.0` omits it.
- **National annexes** (`eurocodepy.annex`): one file per country in `data/national_annexes/<COUNTRY>.json`, applied as
  patches on the recommended values. Its `editions.<eurocode>.<edition>` has the shape of `Editions.<eurocode>.<edition>`
  (`overrides` dot-paths and sections, deep-merged), and `loads` (`wind`, `seismic`, `live`) hold the country data of an
  action. `register_annex` (file or dict, validated), `unregister_annex`, `available_annexes`, `get_annex` (a copy);
  an unknown country raises `ValueError` listing the available ones. `dbase.get_edition_data` / `get_edition_params` /
  `EurocodeMaterials` take `annex=`, as do `Concrete`, `Concrete.from_fck`, `Reinforcement`, `Prestress`,
  `material_partial_factors`, `prestress_partial_factors`, `concrete_strength_factors`,
  `PartialFactorsMixin.from_partial_factors`, `PunchInput.annex`, `uls2023.ShearInput.annex`,
  `uls2023.shear.interface_coefficients` / `calc_tau_rdi` and the table-based functions of `uls2023.detailing`.
- The NDP values of Tables 12.1-12.4 are in `Editions.ec2["2023"].detailing` (they were constants in code).
- **EN 1992-1-1:2023 torsion (Clause 8.3)**: `ec2.uls2023.torsion` has the thin-walled model (`t_eff`, `Ak`, `uk`, Eqs. 8.79-8.80),
  the reduced cover of 8.3.4(5), the resistances `τt,Rd,sw`, `τt,Rd,sl`, `τt,Rd,max` and their minimum (Eqs. 8.81-8.84), the
  `cot θ` range of Eq. (8.85), the share of `TEd` among sub-sections (8.3.1(3)) and the interaction of Eq. (8.86).
  `uls2023.calc_torsion` (same arguments and result keys as the 2004 one) designs the closed stirrups (8.82) and the
  longitudinal steel (8.83); `calc_torsion_resistance` gives the resistance of a section with given steel. `ν` (Annex G, not
  from Annex G): 0,60 at `cot θ = 1` (8.3.4(3)), otherwise Eq. (G.9) with `ε1 = max(G.10, G.11)` and the steel strain `fyd/Es`
  (0,38 at `cot θ = 2`, 0,29 at `cot θ = 2,5`); `nu=` overrides it.
- `uls2023.ShearTorsionInput` / `eurocode2_shear_torsion_check` are now the 2023 ones: the shear check of 8.2 and the torsion
  design of 8.3 with the shared `cot θ`, and the interaction of Eq. (8.86). `ShearTorsionResult` and
  `distribute_torsion_longitudinal` are shared with 2004.
- **EN 1992-1-1:2023 Annex G (membrane, shell and slab elements)**: `ec2.uls2023.annex_g` has the optimum reinforcement of
  membranes (Table G.1), the resistances for a chosen strut inclination (G.3-G.5), the deformation-capacity limits
  (G.6-G.7), `ν` (G.8-G.11, with the `ε1` estimates of G.3(7)), the sandwich model (G.12-G.17, `shell_design`), the slab
  formulae and optimum capacities (G.18-G.21, Tables G.2 and G.3) and the refined crack control of membranes (G.22-G.27,
  `cot θ` from the quartic G.27). `uls2023.MembraneInput` / `eurocode2_membrane_check` design the membrane with Table G.1
  and check `σcd ≤ ν·fcd` (`nu_mode="simple"` 0,4 or `"strain"`; `fcd` where no reinforcement is needed);
  `uls2023.slab_design.SlabInput` / `eurocode2_slab_check` size the four layers from `mEdx`, `mEdy`, `mEdxy` with
  Tables G.2/G.3 and the minimum reinforcement of Eq. (12.1). Where `|mEdxy| ≥ 0,07·d²·fcd` (or with in-plane forces
  `n_x`, `n_y`, `n_xy`) `method="auto"` (default) uses the **sandwich model** of G.4(1)-(3): two layers of thickness
  `2·c` at the lever arm `z = h − t`, each designed as a membrane (Table G.1, `As = ftd·t/fyd`) with the strut
  check `σcd ≤ ν·fcd` per layer (`nu_mode` "simple" 0,4 or "strain", Eq. G.9; `details["crushing"]`, `UserWarning`);
  `method="optimum"` forces the tables (warning outside their range), `"sandwich"` the layers.
- **Shell elements by the sandwich model**: `ec2.uls.eurocode2_shell_check` (`ShellInput`, `ShellResult`) designs the four
  orthogonal reinforcements of a shell element (forces `n` and moments `m`) with two layers of thickness `2·c`
  (EN 1992-2 Annex LL, Eqs. LL.113/LL.134-LL.142), each as a membrane (Annex F, as LL.112 asks), `As = ftd·t/fyd`, and
  checks the strut of each layer as the membrane (`strut_model` `"annex_f"` default or `"6.109"`). It first checks whether the
  element is cracked (Annex LL (107), Eqs. LL.101-LL.112, the Ottosen criterion on the principal stresses through the
  thickness, with the transverse shears `v_x`, `v_y`: `uls.shell.ottosen_phi`, `shell_stresses_at_level`, `shell_cracking`);
  an element that is not cracked has zero areas and only `σmin ≤ fcd` is checked (LL (103)); `check_cracking=False` designs it as
  cracked. Out-of-plane shear (LL (106), (109)-(111), (114)b; `ShellInput.v_x`, `v_y`, `check_shear`): the principal shear
  `vEd0 = √(vx² + vy²)` (LL.121-LL.122), the inner layer as a beam of unit width (6.2.2/6.2.3) with `ρl = ρx·cos²φ0 +
  ρy·sin²φ0` (LL.123) and, where stirrups are needed (`ShellResult.asw_s`, m²/m²), the truss force `vEd0·cot θ` added to the outer
  layers (LL.124-LL.127, LL.143-LL.148); `details["shear"]`. `uls2023.slab_design` / `eurocode2_shell_check` verify the shear
  with 8.2 (G.4(4); Eqs. 8.21-8.26, 8.38-8.40, 8.27, 8.44) and add the chord force (8.2.3(8), as Annex LL) to the sandwich layers.
  Not covered from Annex LL: the eccentric reinforcement of (115)c and the general `zn ≠ zt` of (108).
  `ν = 0,4` or Eq. G.9, `ηcc·ktc`), built on `slab_design`'s sandwich method. Tension and sagging moments are positive;
  `calc_reinf_shell` follows Annex LL (its "top" layer, `m` positive for tension on the top face).
- `ec2.get_concrete(concrete, edition=None, situation=, loading=, k_cip=, annex=)` builds the `Concrete` of an edition from a
  string or a `ConcreteClass` (it only accepted a string or a `Concrete`); a `Concrete` of another edition than the one
  asked for is refused instead of being used silently.
- **EN 1992-1-1:2023 Annex B (time-dependent behaviour)**: `ec2.time_dependent2023` — strength and stiffness development
  (`βcc`, `fcm(t)`, `fctm(t)`, `Ecm(t)`, Table B.2, Eqs. B.1-B.4), temperature-adjusted age and `t0,adj` (B.17-B.18), creep
  (`creep_basic`, `creep_drying`, `creep_coefficient`, non-linear B.19, characteristic values, `creep_strain`, creep function
  and superposition B.40-B.41), shrinkage (`shrinkage_basic`, `shrinkage_drying`, `shrinkage_total`, `αNDP`), the test
  calibration factors `ξ` (B.7), the simplified values after 50 years of Tables 5.2 and 5.3 (`creep_coefficient_50y`,
  `shrinkage_50y`; data in `Editions.ec2["2023"].creep_shrinkage`, Table 5.3 is an NDP: `annex=`) and the relaxation of
  prestressing steel (Table B.4, Eqs. B.43-B.44). Scalar and validated (RH 20-100 %, 12 ≤ fck ≤ 100 MPa, `t0 ≥ 1 d`, class
  CS/CN/CR); the functions of ages, humidity and strength accept numpy arrays. The equations reproduce Tables 5.2 and 5.3.
  `ec2.sls.creep_coef` / `shrink_strain` were already this Annex B model (array-friendly, without validation); they now
  delegate to it, so the arguments are validated (RH 20-100 %, 12 ≤ fck ≤ 100 MPa, `t0 ≥ 1 d`, `t ≥ t0`) and a strength
  development class other than CS/CN/CR is an error instead of a silent CN. The individual `beta`/`epsilon` helpers of
  those modules are unchanged.
- `ec2.concrete_strength_factors(fck, edition, loading)` returns `(η_cc, k_tc, k_tt)`.
### Deprecated
- `eurocodepy.dbobj` (and `eurocodepy.dbase.dbobj`): it was a snapshot of `db` built at import that did not follow
  national annexes registered later. It is now built only when asked for, with a `DeprecationWarning`, and is no longer in
  `__all__`; use dictionary access on `db` instead. It will be removed in 2028.
### Changed
- **Behaviour change (EN 1992-1-1:2004 membranes and slabs):**
  - `ec2.uls.eurocode2_membrane_check` verifies the concrete strut as EN 1992-1-1:2004 Annex F.1(3)-(4) asks: `σ ≤ fcd`
    where no reinforcement is required and "not generally exceed `ν·fcd`", `ν = 0,6·(1 − fck/250)` (Expression 6.5), with
    reinforcement. It compared with `fcd`, which was unsafe. `MembraneInput.strut_model="6.109"` uses instead the more detailed
    **EN 1992-2:2005 §6.109(103)** (to which EN 1992-2 Annex F refers): `0,85·fcd·(1 + 3,8α)/(1 + α)²` without reinforcement
    (Eq. 6.110) and `ν'·fcd·(1 − 0,032·|θ − θel|)` with yielding reinforcement (Eq. 6.112; `θ` the strut angle of the
    design, `θel` the elastic principal compression direction, `|θ − θel|` limited to 15°: beyond it
    `details["strut"]["angle_ok"]` is false and the strength is that of 15°). New `uls.shell.annex_f_strut_limit`,
    `membrane_strut_limit`, `strut_limit`, `principal_stresses`, `elastic_compression_angle` and
    `deformation_capacity_ok_2004` (`½·ft* ≤ ft ≤ 2·ft*`, F.1(4)); `MembraneResult.details` has `nu` (= σcd,max/fcd), `case`,
    `strut` and `strut_model`. Trace clauses cite Annex F.1 and §6.109 (there is no §6.109 in EN 1992-1-1:2004: it is EN 1992-2's).
  - `ec2.uls.calc_reinf_plane` returns `cot θ = inf` for `n_xy = 0` with compression in x (was 0) and `nan` where no
    reinforcement is required (the angle is undefined; it was a meaningless number).
  - `ec2.uls.slab_check` (and `uls2023.slab_design`) have `SlabInput.min_reinf`: `"demand"` (default, as before) gives 0 to
    a face whose moment needs no reinforcement; `"bottom"` also gives the minimum reinforcement to the bottom faces
    (§9.3.1.1: the span tension face) and `"all"` to the four faces. The 2004 check also warns when `x/d` exceeds 0,45
    (0,35 above C50/60): over-reinforced strip, no compression reinforcement.
- The Portuguese wind, seismic and live-load data moved from `eurocodes.json` to `data/national_annexes/PT.json`; it is
  merged into `db["Loads"]` at import, so `WindLoads["locale"]["PT"]`, `SeismicLoads["Locale"]["PT"]`,
  `Loads["Live"]["Locale"]["PT"]` and every function that reads them are unchanged.
- `Editions.ec2["2023"].overrides["Concrete.Parameters"]`: `k_tc`/`k_tt` key `short_loading` renamed
  `late_loading` (the condition is a design loading not expected for 3 months after casting).
### Fixed
- `ec8.get_spectrum_parameters` raised `NameError` (a stray `import pandas` had landed inside the docstring) and had `1_3` and `1_4` as the
  integers 15 and 10 instead of 1,5 and 1,0 m/s²; `ec8.draw_spectrum_ec8` raised `NameError` (`plt`) for the same reason.
- `ec5.Timber.design_values` returned `ft90d` under the key `kmod`.
- `ec5.GetTimberDesignValues` could not run (it read the service class and the load duration from the same combination attribute,
  which nothing sets). It now takes `service_class=` and uses the shortest action of each combination for `kmod` (EN 1995-1-1, 3.1.3(2)),
  with `attributes["loadduration"]` as an override; it raises `ValueError` instead of printing when the duration is unknown.
- `ec7.seismic_bearing_resistance` raised `AttributeError` on every call (`append` on an array); for coherent soil `Nmax` used a
  numerical constant instead of `cu`; the cases outside the domain of the criterion (uplift, `N ≥ Nmax`) counted as verified and now do not.
- `ec3.Bolt(d, grade)` with a numeric diameter used the gross area as the thread area, overestimating the tension resistance and the shear
  in the thread by about 28 % (M20: 120,6 kN instead of 94,1 kN). It takes the area of the standard size, else `0,78·A`.
- `ec3.BoltedConnection` against EN 1993-1-8, Table 3.4: `Fv_Rd` had `αv` reversed (0,5 for 4.6 and 5.6 and a non-existent 6.4, 0,6 for
  everything else): it is 0,6 for 4.6, 5.6 and 8.8 and 0,5 for 4.8, 5.8, 6.8 and 10.9 in the threaded plane, so grades 6.8 and 10.9 were 20 %
  unsafe. `Ft_Rd` with countersunk bolts used `k2 = 0,6` (it is 0,63). `Fb_Rd` used the `fu` of the outer plate with the thickness of the thinner one;
  it is now the smaller of the two plates, each with its own. `check()["Check"]` left out the punching check, and `Ft_Ed=None` (allowed by the
  signature) raised. The default `p1` was `REC_P2·d0` (3,0 d0) instead of `REC_P1·d0` (3,75 d0), which lowered `αd` and `Fb_Rd` by 25 %.
- `ec3.WeldConnection` added the inertia of each weld without the parallel-axis term and not about the centroid of the group (two welds
  100 mm apart gave `Iyy` 2083 instead of 2,5·10⁶ mm⁴), the elastic moduli divided by the wrong coordinate, and ignored the welds passed to
  the constructor. It now has `xg`, `yg` and centroidal `inertia_*` and `w_el_*`.
- `ec1.LoadCombinations.evaluate_all` and `worst_case` called a `LoadCombination.evaluate` that did not exist; it now does.
- Documentation: every example of every page now runs (module pages for EC1, EC3, EC5, EC7, EC8 and utils rewritten to the current API,
  tutorials and how-to guides fixed); `tests/test_docs_examples.py` keeps it so.
- `ec2.uls.shear.calc_vrd` returned `max(VRd,s, VRd,max)`; EN 1992-1-1:2004, 6.2.3 asks for the minimum, so the resistance was overestimated
  whenever the stirrups governed. `calc_asl` docstring: it returns three values (the area in cm², the steel strain and x/d).
- **EN 1992-1-1:2023 concrete grades** (`Editions.ec2["2023"]`, `Concrete(..., edition="2023")`): C55/67 to C90/105 had the
  2004 values of `fctm` and `fctk,0.05` (e.g. C60/75 `fctm` 4,4 instead of 4,3) and the reduced `εc2`, `εcu2`, `n` of
  high-strength concrete. They are now Table 5.1 (`fctm`, `fctk,0.05`, `fctk,0.95`, `fcm`) and 8.1.2(1) (`εc2` = 2,0 ‰,
  `εcu` = 3,5 ‰, `n` = 2 for every class); C12/15 and C16/20 are added; `Concrete.from_fck(..., edition="2023")` follows.
  The 2004 data and the creep/shrinkage functions (EN 1992-1-1:2004 3.1.4, Annex B: 2023 has Tables 5.2/5.3) are unchanged.
- `ec2.uls.calc_reinf_shell` (sandwich model, 2004) always raised `TypeError` (it called `cal_reinf_shell_plan` with six
  scalars); it returns the 8 values of the two layers now (`nan` if the layers overlap). Its units and the layer labels
  (its "top" is Annex G's "bottom") are documented.
- `ec2.uls.slab_check` returned `nan` silently where the moment exceeds a singly reinforced strip (`calc_asl` has no
  solution): it issues a `UserWarning`; the strip design is `slab_check.strip_reinforcement`.
- `seismic_get_params` returned the spectrum of the shared database and wrote `ImportanceCoef` into it; it now returns a
  copy and leaves the database untouched. Its "invalid importance class" error listed the seismic types instead of the
  classes. `wind_get_params` raised a bare `KeyError` for an unknown code, zone or terrain; it raises a `ValueError`
  that lists the valid values.
- `Concrete.fctk_05` was the table value times `fctm` (C30/37: 5,8 MPa instead of 2,0), so `Concrete.fctd` was
  too high (3,9 MPa instead of 1,3). `fctk_95` and the rest were not affected.

## 2027.0.9 — 2026-10-12
### Added
- **EN 1995-1-1:2025 timber parameters in the database** (`Editions.ec5["2025"]`, from Tables 4.1-4.5 and
  5.4-5.8): service classes incl. **SC4** (Table 4.2, `Timber.ServiceClassData`), `k_mod` of every product
  of Table 5.4 (ST SC3 0.55-1.00 and SC4 0.50-0.90; GL/LVL/PW SC3 0.55-1.00; panels, CLT, bonded-in rods),
  `k_def` (Table 5.5), `k_h` (Table 5.6, incl. LVL and tension parallel to grain), the material partial
  factors by product (`material_safety`, Table 4.3), the connection partial factors
  (`connection_safety`, Tables 4.4/4.5), `f_c,0,k` factors for SC (`Timber.fc0k_factor`), CLT limits,
  `G0.05/Gmean`, shrinkage and swelling (Tables 5.7/5.8) and the load-duration table.
- `Timber`, `SolidTimber`, `Glulam`, `LVL`, `CLT` and `TimberClass` take `edition=`; `None` (default) is the
  2004 edition, unchanged. `ServiceClass` now also has `SC4`; a grade with no `k_mod` for a service class
  raises a `KeyError` that says so.
### Fixed
- `dbase.get_edition_data` / `get_edition_params` shared lists and dicts of an edition's overrides with the
  global database (editing a result edited the database); they are copied now.
- EC5 §6.4 (`ec5.uls.special_beams`, also in `uls2025` for now): `check_tapered_edge`
  (`k_m,α`, single tapered beams) and `check_apex_zone` (`k_l`, `k_p`, `k_r`, `k_dis`,
  `k_vol`, tension perpendicular to the grain and its interaction with shear) for double
  tapered, curved and pitched cambered beams, with `trace=` support (`CalcReport`). Checked against
  the text of EN 1995-1-1:2004 §6.4; the apex-zone volume of curved beams is passed by the caller
  (`ApexInput.zone_volume`). `ec5.uls2025.special_beams` follows EN 1995-1-1:2025 §8.3.3/§8.3.4: `k_τ`, `k_dis` 1.3/1.15,
  `k_vol = (600/h_ap)^0.3`, the interaction with `k_v`, and the (optional) reinforcement recommendations of §8.3.1. `ApexInput.reinforced` / `a1`: with
  reinforcement Eqs. 8.67 and 8.70 are not applied (§8.3.4.2(1)) and `F_t,90,rf,Ed` (Eq. 8.76) is returned. `PlaneReinforcement`, `check_plane_reinforcement` (Eqs. 8.48-8.51),
  `reinforcement_layout` (Figure 8.11, `k_ka`) and `check_dowel_spacing` (§8.3.4.2(4)).
  New `ec5.uls2025.fasteners` (EN 1995-1-1:2025 §11.2.2: `f_w,k` of screws and rods, Eqs. 11.1, 11.3,
  11.4) and `DowelReinforcement` / `check_dowel_reinforcement` (§8.3.2(8)).

## 2027.0.8 — 2026-10-05
### Fixed
- `CircularCrossSection`: radius of gyration was `r/√2` (the polar radius); now `r/2`.
- `RectangularCrossSection`: `inertia_y` / `inertia_z` were swapped relative to
  `bend_mod_*` and `radius_*`. Now y is the strong axis (`I_y = b·h³/12`) and z the weak axis
  (`I_z = h·b³/12`), following EN 1995-1-1.
- **Behaviour change:** EC5 lateral-torsional buckling (`M_y,crit`, `k_crit`) uses `I_z`, which
  for rectangular sections was returning the strong-axis value. Results for rectangular beams
  change (previously unconservative).

## 2027.0.7 — 2026-10-04
### Added
- Default EN 1990 action factors and characteristic values of live loads.

## 2027.0.6 — 2026-10-04
### Added
- `tools/publish_release.sh`: tag, GitHub release and PyPI upload in one step.
### EC5 / EC3 / data (2026-10-02 and 2026-10-03)
- EC5: shear `k_cr`, torsion modulus, combined shear + torsion; calculation-report fixes.
- EC3 §6.3.3: corrected Annex B `k_zz` (class 1/2) and added Annex A (Method 1).
- Fixed the CHS catalogue: minor-axis properties were in shifted columns.
- Renamed "prEN 1992-1-1:2023" to "EN 1992-1-1:2023".

## 2027.0.1 – 2027.0.5 — 2026-08-29 to 2026-10-01
- EC2: anchorage and lap lengths of ribbed bars (EN 1992-1-1 §8.4, §8.7).
- EC2 N–M (bending + axial) design: corrections and tests.
- Updated material data in `eurocodes.json`.
- Fixed missing subscript underscore in EC2 trace symbols.
- `calc_vedp`: avoid division by zero when `N_Ed = 0`.
- EC3/EC5 cross-section updates; repository clean-up (removed generated files, `.DS_Store`).
- Added a `validation/` suite that checks the package's functions against independent
  hand-written implementations of the Eurocode expressions, plus per-edition data
  (`uls2023`) handling and tests.

## 2027.0.0 — 2026-08-13
### Changed
- **License: MIT → GNU LGPL v3.0 or later.** Added `COPYING`, new `LICENSE.md`, SPDX headers
  (`LGPL-3.0-or-later`), updated README, docs and PyPI classifier.
### Added
- EC2 slab and membrane checks (`slab_check`, `membrane_check`).
- Torsion improvements; EC5 and EC3 cross-section updates; calculation-report updates.
