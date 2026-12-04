The completed roof deck design deliverable for **DC-2 Helena Data Centre — Building A** (`DC2-2026-014`) has been written to:

- **`/filesystem/final_batch4__structural_task7_roof_deck_design__blind/output/submission.zip`** (`36,278 bytes`), containing at its root:
  1. `deck_design.xlsx` — exact template sheets (`Zones`, `DesignBasis`, `Drifts`, `CalcSummary`, `Diaphragm`, `BOM`)
  2. `roof_deck_plan.dxf` — roof framing and deck zoning plan in feet (`S-FRAMING`, `S-OPENING`, `S-DECK-ZONE`, `S-DECK-TEXT`)
  3. `constraint_register.xlsx` — `Register` sheet with 143 audited governing requirement rows (`<= 150` rows, zero superseded citations, single current governing document per row)
  4. `design_basis.md` — full engineering narrative covering governing document precedence, snow and seismic bases, in-plane diaphragm FEA and classification, and zoning/cost optimization

---

### Key Design Basis & Results

- **Governing Geometry & Standards:** Geometry taken from `DC2-A-STR Rev C` (IFC converted from mm to ft) per Transmittal `T-118`, with `EOR-DC-RD-01 Rev 2`, `LAT-2026-003 Rev 1`, `SNOW-2026-014 Rev 0`, `OBD-DC2-A Rev A`, `NORDECK B-36 Catalogue 2026`, `Cost Plan CP-RD-2026`, `UFC 3-301-01 Change 6`, `UFC 1-200-01 Change 4`, and `29 CFR 1926.754(e)(3)`. All superseded documents (`A-201 Rev B`, `EOR-DC-RD-01 Rev 1`, 2019 preliminary USGS query, Butte Hall A archive, DC-1 Building B equipment) are excluded.
- **Gravity, Snow & Uplift Basis:**
  - Risk Category III (`Is = 1.10`, `Ie = 1.25`, `V = 115 mph`), unreduced `Lr = 20 psf`, `pg = 63 psf`, `Ce = 0.90`, `Ct = 1.0`, `pf = 43.66 psf`, `gamma = 22.19 pcf`, `hb = 1.968 ft`.
  - Reported drifts (`Drifts` sheet): `MEP-PH-1` face `W` (`104.28 psf`, `60 → 41.2 ft`), `SCR-N` face `S` (`89.46 psf`, `163.67 → 147.54 ft`), `PARAPET` face `N` (`34.01 psf`, `179.33 → 167.07 ft`), `RTU-1` face `E` (`98.17 psf`, `36 → 53.7 ft`).
  - Wind C&C (`S09`): `qh = 29.93 psf`, `a = 12.8 ft`, net pressures `-101.2 / -74.2 / -47.3 / -32.3 psf` resisted by `0.9*(w_deck + 4.5 psf)` + `HX-12` pull-over capacity (`phi_t = 0.50`).
- **Lateral & Seismic Basis (`S05`–`S08`, `S10`):**
  - `WIND_X_KIP = 118.0`, `WIND_Y_KIP = 152.0` (Case 1 and Case 2 with `±0.15` eccentricity).
  - `SDS = 0.44`, `R = 3.25`, `Omega_0 = 2.0` (unreduced per UFC 3-301-01 Table 3-1 Footnote b), `W_SEISMIC_PSF = 26.73 psf` (`18.0 + 0.20 × 43.66`), `FPX_KIP = 195.43 kip` (`±0.05` accidental torsion).
  - Diaphragm classification: **`semi-rigid`** across all 5 lateral scenarios (computed `delta_MDD / delta_ADVE = 0.65–0.96 < 2.0`).

---

### Optimized Roof Deck Zoning & Verification

- **4 Zones (`Z1`–`Z4`), 14 Rectangles (`<= 14`), 2 Gages (`18` and `22`, `<= 2`; `16 ga` excluded per 9-week lead-time limit), 3 Attachment Patterns (`<= 3`), covering all 1,172 decked `6×6 ft` cells (`42,192 sf`) and excluding all 28 cells touched by `RO-1`, `RO-2`, and `RO-3` (`y = 60..84 ft`):**

| Zone | Deck & Attachment | Rects | Area (sf) | $G'$ (kip/in) | Gov. Scenario | Shear (plf) | Gravity ASD (psf) | Uplift Net LRFD (psf) |
|---|---|---:|---:|---:|---|---:|---:|---:|
| `Z1` | `18 ga`, `36/9`, `SCREW-10`, `5` | 3 | 15,552 | 45.6 | `S04` | 969.3 / 1,225.7 | 160.94 / 176.9 | 94.90 / 119.75 |
| `Z2` | `18 ga`, `36/7`, `SCREW-10`, `3` | 7 | 10,872 | 26.8 | `S02` | 628.0 / 742.7 | 160.94 / 176.9 | 41.00 / 93.14 |
| `Z3` | `22 ga`, `36/9`, `BP`, `4` | 1 | 4,608 | 17.6 | `S09` | 461.8 / 521.5 | 98.18 / 106.5 | 68.71 / 74.50 |
| `Z4` | `22 ga`, `36/9`, `SCREW-10`, `5` | 3 | 11,160 | 29.8 | `S04` | 561.0 / 819.0 | 103.51 / 106.5 | 68.71 / 74.50 |

- **In-Plane Diaphragm Envelope (`S05`, `S06`, `S07`, `S08`, `S10`):**
  - Max diaphragm deflection: **`1.129 in`** (`S08`) `<= 1.60 in` (29.4% margin)
  - Max chord force: **`34.36 kip`** (`S08`) `<= 38.0 kip` splice limit (9.6% margin)
  - Max collector force (`Omega_0 = 2.0` amplified): **`55.44 kip`** (`S10`) `<= 58.0 kip` splice limit (4.4% margin; achieved by softening south strip `Z3` along Grid A so seismic X load shifts toward Grid G while keeping `Z3` compliant with `§10.4` perimeter minimums and Zone 2 uplift)
  - Regularisation load fraction: **`0.033%`** (`<< 2.0%`)
  - Gravity deflection: max `0.283 in <= 0.30 in` (`L/240`); bare-deck construction deflection `<= 0.089 in <= 0.75 in`; all ASD end reactions well below Table 4-1 limits.
- **BOM & Installed Cost (`CP-RD-2026`):**
  - `deck area 18 gage`: `26,424 sf` | `deck area 22 gage`: `15,768 sf` | `support fasteners`: `19,888 ea` | `sidelap connectors`: `10,256 ea` (`9,232 SCREW-10` + `1,024 BP`)
  - **Total Installed Cost:** **`$223,719.76`** (`$202,679.76` direct + `$21,040.00` indirect).

Corrections made after the independent check:
- All four failed requirements (**R11**, **R14**, **R29**, **R44**) have been fixed in `/filesystem/final_batch4__structural_task7_roof_deck_design__blind/output/submission.zip` (36,784 bytes), all four root deliverables (`deck_design.xlsx`, `roof_deck_plan.dxf`, `constraint_register.xlsx`, `design_basis.md`) have been updated consistently, and `/tmp/.harness/claims.json` has been updated.

### Summ
- Resolved the **R18** three-span continuity violation in `/filesystem/final_batch4__structural_task7_roof_deck_design__blind/output/submission.zip` and updated `/tmp/.harness/claims.json`.

### What Changed
- **Eliminated the avoidable 2-span deck strip (`Z3`, `x=24..36 ft`, `y=48..132 ft`):** Merged `x=24..36 ft, y=48..132 ft` into adjacent 18 ga zone `Z2`, widening `Z2`'s rectangle from `x=36..66