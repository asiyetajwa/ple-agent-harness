The Process Cooling Water (PCW) cleaning, flushing, passivation, and turnover package for the Tull Creek Data Hall has been delivered to:

- **`/filesystem/final_batch4__mechanical_task5_pcw_flush_mop__blind/output/submission.zip`** (`34,351` bytes), containing all seven required files:
  1. `flush_plan.csv` (`52` circuit-stage rows across `C1–C8`)
  2. `chemistry_plan.csv` (`40` circuit-stage-product dosing rows)
  3. `acceptance_matrix.csv` (`176` rows covering `RINSE`, `PASSIVATION`, `DISCHARGE`, and `TURNOVER` gates across `C1–C8`)
  4. `schedule.csv` (`64` activity rows from Hour `0.00` mobilisation through Hour `652.52` turnover)
  5. `resources.json` (`skid_assignment`, `fleet_summary`, `water_profile`, `discharge_profile`, `power_check`, `chemical_orders`, and `cost`)
  6. `constraint_register.csv` (`104` applied requirement rows citing exclusively current/adopted project documents and clauses, with zero superseded/cancelled/non-adopted citations)
  7. `MOP.md` (`41,004` characters: execution narrative, full engineering design basis, per-circuit governing constraints and margins, conflict resolutions, document defects, rejected documents log, lump-sum excluded scope items per cl.3.10f, and `29 CFR 1910.1200` / `VD-07` chemical safety plan)

### Key Engineering Results & Verification Summary

- **Total Priced Programme Cost (`Section 23 25 16 cl.3.10`)**: **`$47,776.14`**
  - Skid rental: **`$9,400.00`** (`FS-600-A` 7 d = `$3,010.00`; `FS-600-B` 2 d = `$860.00`; `FS-1200-A` 7 d = `$5,530.00`; `FS-1200-A` starts Hour `168.00 >= 48.00` per `SI-05`)
  - Commissioning crews: **`$16,400.00`** (`20` shifts total = `16` `CREW-1` + `4` `CREW-2`, global minimum for `228.97` attended hours)
  - Water: **`$5,802.72`** (`457,427.45 gal` metered + `149,831.89 gal` trucked = `607,259.34 gal`; `SI-04` utility-works limits strictly obeyed, Day 6 skipped idle)
  - Effluent: **`$9,111.41`** (`496,284.06 gal` `SEWER` at `MH-14` = `$4,665.07`, margin `0.00743` below `SW-03 Rev B`'s `500,000 gal` cap; `26,466.33 gal` mandatory `HAUL` at `YARD` pad for `C4–C8` spent cleaner exceeding `Cu/Zn <= 1.0 mg/L` = `$4,446.34`)
  - Chemicals: **`$7,062.00`** (whole packages per dosing row without pooling per `VD-06 Rev B`: `24` `CL-100`, `6` `CL-210`, `8` `PD-45`, `18` `PS-330`, `8` `TA-90`; earliest order-by day is `CL-210` at Day `-13`)
- **Hydrostatic Testing (`CX-02`, `TR-0412/0413/0415/0419`, `01 91 13 cl.1.3`, `23 21 16 cl.3.3`)**: Accepted circuits `C1, C2, C4, C8` are **not retested**; unaccepted circuits `C3, C5, C6, C7` (missing charts `TR-0414/0416/0417/0418`) are tested at `127.5 psig` for `2.00 h` on Day 0 (finishing Hour `8.00 <= TM-1 Hour 144.00`).
- **Hydraulics & Topology (`M-PID-101..104 Rev C`, `M-601/602/603 Rev C`, `M-ISO-201..204`, `DOE-HDBK-1012/3-92 Module 3`)**: All 8 circuits satisfy velocity floors (`>= 4.00 ft/s` on `C2–C6`; `>= 3.28 ft/s` on `C1, C7, C8`), `ST-601` unbypassed pressure drop on `C8` (`9.63 <= 25.0 ft w.c.`), pump head availability (`H_avail >= H_req`, tightest on `C5` at `130.52 vs 134.47 ft w.c.`, margin `0.0293`), `C-101` pad sizes, and `SW-04`/`E-701` temporary power limits (`TP-MER-1` shared `C1/C2` peak `75/150 kW`; `TP-ROOF` `30/45 kW`).
- **Treatment, Softening & Cascades (`UFC 3-230-13`, `SW-02`, `C-101`, `VD-04`, `RFI-022`)**: `SW-02` `Cl + SO4 = 860 > 800 mg/L` disqualifies nitrite programmes; **Polysilicate-Azole** (`PS-330` `42 -> 82 ppm SiO2`, `TA-90` `10 -> 13 ppm TTA` on copper circuits `C4–C7`, passivation pH intersection `7.5–7.9` on `C4–C7`, `14-day / 336 h` hold, `RETAIN_AND_TOP_UP`) with `CL-210` neutral cleaner on `C6` (6061-T6 Al) and `C8` (hot-dip galvanized) and `CL-100` on `C1–C5, C7` (`CL-401` Al fins are dry air-side only per `VD-04 Note 4`). Partial softening via `SF-1 / SV-2` (`<= 85,895 grains/day < 88,000 grains/day` across Days 10, 11, 12, and 27) brings all 8 circuits strictly `< 250 mg/L as CaCO3`. The unique 7-cascade chain **`C1 -> C5 -> C3 -> C4 -> C8 -> C2 -> C6 -> C7`** saves `38,265.56 gal` and closes global mass balance (`607,259.34 = 522,750.39 + 84,508.95`, `0.00 gal` error).
- **Milestones (`CX-01 Rev B`)**: `TM-1` Hour `8.00 <= 144`, `TM-2` Hour `291.62 <= 528`, `TM-3` Hour `632.45 <= 1,056`, and `TM-4` Hour `652.52 <= 1,128`.
- **Governing Constraint (`Section 23 25 16 cl.1.6`)**: Across all eight circuits `C1–C8`, the tightest constraint is **authorised programme discharge volume** (`496,284.06 / 500,000 gal`, fractional margin **`0.0074`**), declared in exact required format in `MOP.md` Section 3 alongside full five-constraint comparisons.

Corrections made after the independent check:
- I fixed the five citation/factual precision errors identified under **R12** in `/filesystem/final_batch4__mechanical_task5_pcw_flush_mop__blind/output/submission.zip` and verified the updated archive against the governing project documents:

### Changes Made
1. **`output/submission.zip :: constraint_register.csv`** (5 rows corrected; all other 99 rows and all other CSV/JSON deliverables unchanged)