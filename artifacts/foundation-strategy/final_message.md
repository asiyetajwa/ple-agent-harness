I have delivered the Phase 1 foundation strategy package for Ardent Vale Infrastructure LLC's Cattail Run Data Campus (`AV-CR-2604`) in Loudoun County, Virginia.

### Deliverable Path
- **`/filesystem/dc_structural__foundation_strategy__blind/output/submission.zip`** (46.2 KB, 6 root files, 0 verification errors):
  1. `foundation_geometry.json` — Revit parameter file conforming strictly to `AV-CR-2604_BIM_parameter_standard.md` (Rev. 2) for all 6 pads (`CR-P1`–`CR-P6`) and all 36 foundations (`F1`–`F5` columns + `W1` 24-ft shear wall per pad).
  2. `ground_improvement_plan.json` — Campus rammed-aggregate-pier programme (`ns = 10.0`, 30-in piers, 2 rigs mobilised, 4 improved pads, pad-specific `k_g`, treatment depths, linear feet, and 1 ASTM D1143 production modulus test per improved pad).
  3. `foundation_schedule.xlsx` — 36-row foundation schedule built on `AV-CR-2604_foundation_schedule_TEMPLATE.xlsx`, matching `foundation_geometry.json` cell for cell.
  4. `foundation_feasibility_matrix.md` — Per-pad and per-foundation feasibility and optimisation matrix with demands, bearing checks, settlements, adjacent angular distortions, `W1` stability checks, governing constraints, and spread-only versus improved-spread cost comparisons.
  5. `constraint_register.xlsx` — 82-row register ($\le 96$-row cap) built on `constraint_register_template.xlsx`, registering every governing document, clause, table, and equation applied across all 32 requirement families and explicitly marking all cancelled/superseded/excluded references as set aside.
  6. `design_basis.md` — Opens with the required fenced ` ```json ` summary block followed by the full engineering narrative documenting governing and rejected criteria, bearing and settlement methods, FS basis, tolerable movements, ground-improvement parameters and authorities, resolution of all 12 document conflicts, and campus rig optimisation.

### Key Results
- **Frost Protection:** Loudoun County station of record `USC00444909` (LINCOLN, VA) in the governing **1981–2010** NOAA NCEI AFI product has a 100-year AFI of **`556 deg F-days`** (`> 500` $\Rightarrow$ **`42 in`** minimum frost depth per AHJ Letter `LC-BD-26-0774` Amendment 3 and `RFI-007`), setting aside the superseded 1951–1980 value (`416 deg F-days`, which would have yielded 30 in).
- **Optimal Campus Programme (`$352,936.28` total cost vs. `$819,458.03` all-spread, saving `$466,521.75`):**
  - **2 Rigs Mobilised (`$80,000.00`, max 2 pads/rig):** `RIG-1` serves `CR-P1` and `CR-P2`; `RIG-2` serves `CR-P4` and `CR-P6`. Because the three heavily loaded Data Halls (`CR-P1`, `CR-P2`, `CR-P6`) already mandate 2 rigs, improving **`CR-P4`** uses the open 4th rig slot at **$0 marginal mobilisation cost** and saves **`$22,727.79`** over spread footings.
  - **Pad Summary:**
    - `CR-P1` (Light Industrial, Public; `FS=3.5`; `4,000 psi`, `w/cm <= 0.50`, `S1` 0.14%): **`IMPROVED_SPREAD`**, `Df = 42 in`, `SETTLEMENT`, `$56,144.22` ex-mob vs. `$242,955.02` spread-only (537 LF piers, max depth 9 ft, `k_g = 165 pci`).
    - `CR-P2` (Light Industrial, Public; `FS=3.5`; `4,500 psi`, `w/cm <= 0.45`, `S2` 0.23%): **`IMPROVED_SPREAD`**, `Df = 42 in`, `SETTLEMENT`, `$67,723.70` ex-mob vs. `$254,834.50` spread-only (702 LF piers, max depth 10 ft, `k_g = 140 pci`).
    - `CR-P3` (Light Industrial, Public; `FS=3.5`; `4,000 psi`, `w/cm <= 0.50`, `S0` 0.07%): **`SPREAD`**, `Df = 42 in`, `BEARING`, `$33,715.84` vs. `$39,902.68` improved.
    - `CR-P4` (Apartments, Office; `FS=3.0`; `4,000 psi`, `w/cm <= 0.50`, `S1` 0.11%): **`IMPROVED_SPREAD`**, `Df = 42 in`, `SETTLEMENT`, `$36,163.52` ex-mob vs. `$58,891.31` spread-only (344 LF piers, max depth 8 ft, `k_g = 195 pci`).
    - `CR-P5` (Warehouse; `FS=2.5`; `5,000 psi`, `w/cm <= 0.40`, `S0` 0.05%, `F3` governs): **`SPREAD`**, `Df = 45 in`, `BEARING`, `$18,178.85` vs. `$33,752.43` improved.
    - `CR-P6` (Light Industrial, Public; `FS=3.5`; `4,500 psi`, `w/cm <= 0.45`, `S2` 0.26%): **`IMPROVED_SPREAD`**, `Df = 42 in`, `SETTLEMENT`, `$61,010.14` ex-mob vs. `$210,882.51` spread-only (607 LF piers, max depth 11 ft, `k_g = 155 pci`).
- **Compliance Verification:** All 36 foundations pass site-specific bearing capacity (with groundwater correction and no presumptive values), total settlement ($\le 0.996\text{ in} \le 1.0\text{ in}$), adjacent angular distortion ($\le 0.00181 \le 1/500$), `W1` stability (`sliding_fs = 2.54–2.76 >= 2.0`, `eccentricity_in = 6.93–7.52 in <= B/6`, `uplift_fs = 2.94–3.12 >= 1.0`), concrete shear ($\phi = 0.75$) and flexural/thick-footing reinforcement ($\rho \ge 0.0018$, 2-face split for $h > 36\text{ in}$), explicit pier packing ($\ge 1.0\text{ ft}$ clear spacing, $0.340 \le R_a \le 0.459$, $q_g \le 17,932 \le 18,000\text{ psf}$), and 0 dewatering days across all selected pads.

Corrections made after the independent check:
- Fixed requirement **S8** (IBC frost-depth specification amendment in `UFC 3-301-01`) with minimal, targeted edits to two files in `/filesystem/dc_structural__foundation_strategy__blind/output/submission.zip` while leaving the other four deliverables byte-for-byte unchanged:

### Changes Made
1. **`constraint_register.xlsx`** (in `output/submission.zip`):
   - Added row 84 (`REQ-083`, 83rd data row