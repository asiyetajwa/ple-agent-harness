Delivered `/filesystem/final_batch4__mechanical_task3_ct_heat_lcc__blind/output/submission.zip` (108,095 bytes, CRC verified) containing all eight required 95% construction-document deliverables for the GSA Papago Federal Center Condenser Water Heat Rejection Replacement (Phoenix, Arizona; Engineer of Record: Sandoval Klee Mechanical Engineers, PC):

### Deliverables in `output/submission.zip`
- `CT_SCHEDULE_CUP.dxf`, `CT_SCHEDULE_ANNEX.dxf`, `CT_SCHEDULE_LAB.dxf` — plan units feet in `M-401 Revision C` coordinates with layers `M-CTWR-SCHD` (all 11 identical cell keys for `CT-1`..`CT-n` plus all 14 `PLANT` keys), `M-CTWR-PLAN` (one closed rectangular support-frame `LWPOLYLINE` per cell, verified against raw `M-401 Rev C` equipment zones/OAIs and `S-401 Rev C` structural framing zones), and `G-TBLK` (title block with Revision C).
- `CT_CALC_CUP.xlsx`, `CT_CALC_ANNEX.xlsx`, `CT_CALC_LAB.xlsx` — five-sheet engineering and federal LCC calculation workbooks (`DesignPoint`, `OffDesign` with 180 scenario bin rows summing to 8,760.0 hr/yr, `WaterBalance`, `Energy`, and `LifeCycleCost`).
- `constraint_register.csv` — 131 clause-by-clause rows (`id, document, clause, requirement, value, items_bound`) covering all 28 constraint families across all current governing documents, with zero rows citing superseded, cancelled, or non-adopted authorities.
- `design_basis.md` — full technical design basis including the three required `GOVERNING CONSTRAINT` lines and three required `CONFLICT` resolution lines.

### Key Climatic, Water, and LCC Determinations
- **Weather POR (Phoenix Sky Harbor NCEI LCD `72278023183`, 2022–2024, `FM-15`/`FM-16`, 26,527 concurrent observations):** mean station barometric pressure `28.7221 inHg` (`97,264.07 Pa`); `DesignWetBulb_F = 80.0 °F` (`1.0% WB 75.0 °F + 5.0 °F` per `UFC 3-410-01 §2-4.2.4`); `RedundancyWetBulb_F = 81.0 °F` (`0.4% WB 76.0 °F + 5.0 °F` per `GSA PBS-P100 §5.1.3`); `DryBulb996_F = 41.0 °F > 32.0 °F` (`BASINHEATER = NO`).
- **Evaporation & Water Chemistry:** Declared **`SATURATED-EXIT`** consistently across all schedules, water balances, and LCC pricing. Most recent complete USGS WQP analysis (`2022-07-26`: Ca `109 mg/L` / `CaH = 272.173 ppm CaCO3`, TDS `1,720 mg/L`, Alk `195 mg/L`, SiO2 `16.0 mg/L`) with WT-01 acid feed (`M_alk = 120 ppm`, pH `8.0–8.6`), `PSI >= 5.60` at actual design CWR governing allowable COC, `F-VF` vertical flute film fill, `DE-2` drift eliminators (`0.002%`), `SS-304` casing/basin, `BLOWDOWNCTRL = YES`, `EQUALIZING = YES`, and `BASINCLR = 4.0 ft`.
- **Federal LCC Basis (`10 CFR Part 436`, `EC-01`, `NISTIR 85-3273-40 V2` 2025):** Base date 1 Oct 2025, `DiscountRate = 0.03`, `ConstructionPeriod_yr = 1`, `StudyPeriod_yr = 26`, `UPVStarElectricity = 15.351877`, `UPVStarWater = 21.777005`, `UPVNonFuel = 16.905969`, priced on `UT-01` GS-L and `PW-LTR-014`/`WT-01`/`VD-05`.

### Selected Plant Designs and Results
| Metric | CUP | ANNEX | LAB |
|---|---:|---:|---:|
| Selected Cells (`SS-304`, `DE-2`, `20 hp` 6-pole TEFC `91.7%` VFD) | `4 × CTX-0600-S` | `4 × CTX-0600-S` | `3 × CTX-0900-H` |
| Scheduled Flow Total / per Cell (gpm) | `1,800` / `450` | `1,800` / `450` | `2,028` / `676` |
| Achieved Design CWS / CWR (°F) (`CWSDESIGN`) | `85.36` / `98.02` (`86.0`) | `85.69` / `99.38` (`86.5`) | `85.99` / `100.57` (`86.5`) |
| Reset Schedule (`CWSMIN` / `CWSOFFSET` °F) | `65.5` / `11.5` | `79.4` / `11.55` | `57.5` / `8.75` |
| N-1 Redundancy Capacity / Block Load (tons) | `905.2` / `820.0` | `932.9` / `880.0` | `1,207.1` / `1,070.0` |
| Scheduled `COC` / `MaxAllowableCOC` (`PSI`) | `4.14` / `4.1421` (`5.601`) | `4.00` / `4.0009` (`5.600`) | `3.88` / `3.8810` (`5.600`) |
| Annual Makeup / Allocation (kgal/yr) | `9,564.4` / `10,300` | `12,583.7` / `12,600` | `16,921.0` / `17,400` |
| Peak Coincident Demand / MCC Spare (kW) | `515.07` / `528.00` | `570.91` / `590.00` | `634.17` / `641.14` |
| Min OAI Edge Separation / Max Bearing Load | `31.53 ft` / `117.0 psf` | `31.53 ft` / `117.0 psf` | `42.28 ft` / `123.96 psf` (all in `LAB-S1`) |
| Proposed LCC / Basic Design LCC (2025 USD) | `$5,649,890` / `$5,896,076` | `$7,645,434` / `$7,907,309` | `$7,782,302` / `$8,070,753` |
| **Life-Cycle Net Savings (2025 USD)** | **`$246,186.39`** | **`$261,875.15`** | **`$288,451.09`** |
| **Governing Constraint (DC-02 §9 Margin)** | `electrical capacity (0.0245)` | `water allocation (0.0013)` | `electrical capacity (0.0109)` |

### Conflict Resolutions Recorded in `design_basis.md`
- `CONFLICT 1: ADOPTED UFC 3-410-01 §2-4.2.4 | SET ASIDE GSA PBS-P100 §5.3.1`
- `CONFLICT 2: ADOPTED UFM 3-230-13 §1-2 | SET ASIDE UFC 3-230-13 1 March 2023`
- `CONFLICT 3: ADOPTED M-401 Revision C | SET ASIDE M-401 Revision B`

Corrections made after the independent check:
- ### Summary of Fixes (R25, R34, S6)

1. **Root Cause Fixed (`/tmp/sim_engine.py`, `simulate_bin`):**
   - Replaced the oscillating `n_ch` fixed-point loop inside the full-speed branch of `simulate_bin` with an ascending chiller-count evaluation (`n_ch = 1 .. N_chillers`) that solves the coupled tower + chiller operating point for each candidate `n_ch` (reset setpoint modulation/cycling/free-convec