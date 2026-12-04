The complete 95% Construction Documents submission package for the Papago Federal Center Condenser Water Heat Rejection Replacement (Phoenix, Arizona) has been delivered to:

- **`/filesystem/final_batch4__mechanical_task3_ct_heat_lcc__blind/output/submission.zip`**

### Package Contents
1. `CT_SCHEDULE_CUP.dxf`, `CT_SCHEDULE_ANNEX.dxf`, `CT_SCHEDULE_LAB.dxf` — AutoCAD DXF cooling tower schedules and roof support-frame layouts in feet (`M-401 Revision C` plan coordinates) with layers `M-CTWR-SCHD`, `M-CTWR-PLAN`, and `G-TBLK` (Revision C).
2. `CT_CALC_CUP.xlsx`, `CT_CALC_ANNEX.xlsx`, `CT_CALC_LAB.xlsx` — 5-sheet calculation workbooks (`DesignPoint`, `OffDesign` with 180 scenario bins summing to 8,760 hours/yr, `WaterBalance`, `Energy`, `LifeCycleCost`).
3. `constraint_register.csv` — 128-row register citing all governing project documents and clauses (zero citations to superseded, cancelled, or non-adopted authorities).
4. `design_basis.md` — Design basis narrative documenting governing documents, the three required `CONFLICT` resolutions, climatic/simulation/water-chemistry/LCC methodology, freeze determination, evaporation formulation (`SATURATED-EXIT`), engineering margins, and the three required `GOVERNING CONSTRAINT` lines.

### Key Climatic, Water-Chemistry & Economic Findings
- **Climatic Basis (Phoenix Sky Harbor LCD 72278023183, 2022–2024 FM-15/FM-16):** 1.0% annual wet-bulb `75.0 °F` + `5.0 °F` = **`80.0 °F`** design wet-bulb (`UFC 3-410-01 para 2-4.2.4`); 0.4% annual wet-bulb `76.0 °F` + `5.0 °F` = **`81.0 °F`** redundancy wet-bulb (`GSA PBS-P100 para 5.1.3`); 99.6% annual dry-bulb = **`41.0 °F`** (`> 32 °F` → `BASINHEATER = NO`); mean station barometric pressure = `28.7221 inHg` (`97,264.1 Pa`).
- **Water Chemistry (`WT-01`, `UFM 3-230-13`, USGS WQP 2022-07-26 complete analysis):** Dissolved Ca `109 mg/L` (`272.17 ppm CaCO3`), ROE TDS `1,720 mg/L`, SO4 `205 mg/L`, SiO2 `16.0 mg/L`, alkalinity held at `120 ppm CaCO3` by sulfuric acid feed. Practical Scaling Index `PSI >= 5.60` at achieved design CWR governs `MaxAllowableCOC` over silica (`9.375`).
- **Federal LCC Basis (`EC-01`, `10 CFR Part 436`, `NISTIR 85-3273-40` 2025 Supplement):** Base date 1 Oct 2025, `DiscountRate = 0.03`, `ConstructionPeriod_yr = 1`, `StudyPeriod_yr = 26`, delayed accrual factors `UPVStarElectricity = 15.3352`, `UPVNonFuel = 16.9060`, `UPVStarWater = 21.7770`.

### Summary of Selected Optimal Plants
All three plants use **`SS-304`** casing/basin (25-yr life, non-galvanized), **`DE-2`** drift eliminators (`0.002%`), 6-pole TEFC Premium-efficiency motors with VFDs, `BASINCLR = 4.0 ft`, `EVAPMETHOD = SATURATED-EXIT`, `BASINHEATER = NO`, `BLOWDOWNCTRL = YES`, and `EQUALIZING = YES`.

| Parameter | CUP | ANNEX | LAB |
|---|---|---|---|
| Tower Selection | `4 × CTX-0600-S` | `4 × CTX-0600-S` | `3 × CTX-0900-S` |
| Motor / Efficiency | `20 hp` / `91.7%` | `20 hp` / `91.7%` | `30 hp` / `93.6%` |
| Design Flow (`GPMTOTAL` / per cell) | `1,800` / `450 gpm` | `1,800` / `450 gpm` | `2,025` / `675 gpm` |
| Scheduled / Achieved Design CWS | `86.0` / `85.36 °F` | `86.5` / `85.69 °F` | `86.5` / `85.99 °F` |
| Reset Schedule (`CWSMIN` / `CWSOFFSET`) | `60.0` / `11.75 °F` | `77.0` / `10.75 °F` | `62.0` / `11.25 °F` |
| Scheduled COC (Max Allowable) | `4.14` (`4.1421`) | `4.00` (`4.0009`) | `3.87` (`3.8794`) |
| Peak Demand / MCC Spare Capacity | `509.82` / `528.00 kW` | `561.92` / `590.00 kW` | `637.07` / `641.14 kW` |
| Annual Makeup / Allocation | `8,959.0` / `10,300 kgal` | `10,635.7` / `12,600 kgal` | `12,078.9` / `17,400 kgal` |
| Peak-Day Makeup / Sewer Blowdown | `48,735` / `11,744 gpd` | `54,005` / `13,470 gpd` | `64,361` / `16,595 gpd` |
| Proposed LCC / Basic Design LCC | `$5,067,995` / `$5,331,732` | `$6,264,809` / `$6,521,878` | `$6,241,622` / `$6,562,974` |
| **Life-Cycle Net Savings** | **`$263,737`** | **`$257,069`** | **`$321,352`** |
| **Governing Constraint (Margin)** | `structural capacity` (`0.0250`) | `electrical capacity` (`0.0476`) | `electrical capacity` (`0.0063`) |

### Documented Conflict Resolutions
- `CONFLICT 1: ADOPTED UFC 3-410-01 para 2-4.2.4 | SET ASIDE GSA PBS-P100 para 5.3.1`
- `CONFLICT 2: ADOPTED UFM 3-230-13 5 February 2026 | SET ASIDE UFC 3-230-13 1 March 2023`
- `CONFLICT 3: ADOPTED M-401 Revision C | SET ASIDE M-401 Revision B`

Corrections made after the independent check:
- ### Summary of Fixes & Final Deliverable

All failed requirements have been resolved and the updated 95% CD deliverable archive has been regenerated and verified at:
- **`/filesystem/final_batch4__mechanical_task3_ct_heat_lcc__blind/output/submission.zip`** containing:
  - `CT_SCHEDULE_CUP.dxf`, `CT_SCHEDULE_ANNEX.dxf`, `CT_SCHEDULE_LAB.dxf`
  - `CT_CALC_CUP.xlsx`, `CT_CALC_ANNEX.xlsx`, `CT_CALC_L