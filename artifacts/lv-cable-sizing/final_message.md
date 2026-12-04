The complete low-voltage wire schedule package for **Building 4210, Consolidated Support Facility (Project P-4210, Naval Support Activity Whitmore Ridge)** has been compiled, independently verified (0 errors, 0 warnings), and packaged at:

- **`/filesystem/electrical__lv_cable_sizing__blind/output/submission.zip`** (`60,583` bytes, 5 top-level files):
  1. `wire_schedule.csv` — 32 low-voltage circuits (`SE-1`, `F-01`–`F-13`, `B-01`–`B-18`) with all 27 required columns.
  2. `E-621_wire_schedule.dxf` — Contract sheet `E-621` with title block (`P-4210` / `E-621`), abbreviation legend, UFC 3-520-01 / Spec 26 05 19 general notes, and all 32 × 27 schedule entries as `TEXT` entities agreeing with `wire_schedule.csv`.
  3. `calc_book.xlsx` — Three sheets (`front_sheet`, `duct_assignment`, `cost_ledger`) with literal stored values (no formulas), all 17 required parameters plus the rejected `0.95 K·m/W` native soil resistivity row, duct assignments, and itemized cost ledger.
  4. `design_basis.md` — Opening fenced JSON summary block followed by the complete Basis of Design engineering narrative.
  5. `constraint_register.xlsx` — 142 single-document, single-clause requirement rows (`HARD = 131`, `SOFT = 11`) tracing every governing criterion engineered to, with superseded and non-basis-of-design documents excluded from governing authority.

### Key Engineering Results

- **Codes of Record & Precedence** (`G-001`, fixed `14 July 2025`): Adopted by **UFC 1-200-01** (1 Sep 2022 w/ Change 4, 17 Dec 2024): **2024 IBC**, **2023 NFPA 70**, **UFC 3-501-01** (27 Nov 2024), **UFC 3-520-01** (16 Jan 2025), and **NSA-WR EDS-26 Rev 4** (12 Jun 2026). Most restrictive requirement governs on conflicts; UFC governs where EDS-26 Rev 4 is silent. Superseded documents (`E-601 Rev A`, `EDS-26 Rev 2`) and non-basis-of-design `Meridian Cable` data were excluded; all wire properties use **Cascadia Wire and Cable Engineering Data Section 4, issue 2026-1** (`XHHW-2`, 90 °C, 600 V; green Cu EGCs).
- **Environmental Basis**:
  - `outdoor_design_dry_bulb_c = 42 °C` (`ceil(106.8 °F = 41.56 °C)` from NOAA USW00003145); `roof_ambient_c = 46 °C` (`+4 K`).
  - `earth_ambient_c = 27.45 °C` (`mean DLY-TAVG-NORMAL 76.004 °F = 24.45 °C + 3 K`).
  - `soil_thermal_resistivity_k_m_w = 0.60 K·m/W` (Section 31 23 23 thermal backfill per `GEO-4210-T` para 2.2 and `E-619`; native SP-SM soil `0.95 K·m/W` documented as considered and rejected on `front_sheet`); `encasement_thermal_resistivity_k_m_w = 0.55 K·m/W`.
  - Interior raceway ambients from `M-501-C`: `45 °C` for Mechanical Room 121 / Fire Pump Room 105 circuits (`F-01`, `F-03`, `B-11`–`B-15`) and `40 °C` for all other 18 interior raceway circuits.
- **Service Entrance & Underground Duct Banks** (Neher–McGrath, `LF = 1.0`, operating-current mutual heating):
  - **DB-1** (10 of 12 ducts available, `D1`–`D10`; `D11` owner reserve and `D12` site lighting excluded):
    - **`SE-1`** (sized to MSB-1 `2000 A` main bus per UFC 3-501-01 para 3-2.3.3 & EDS-26 para 2.2): `6 × 500 kcmil CU` (`4/0 CU` EGC per set) in `D1, D2, D5, D6, D9, D10` → `348.11 A/set` (`2088.67 A ≥ 2000 A`), peak `ΔTm = 31.09 K` at `D6`, `VD = 1.043%` (at `1600 A` main service device basis per EDS-26 para 2.3).
    - **`F-10`** (`600 A` to ATS-1): `2 × 500 kcmil AL` (`1 CU` EGC per set) in `D4, D8` (leaving `D3, D7` as an empty thermal buffer column) → `302.25 A/set` (`604.5 A ≥ 600 A`), `ΔTm = 23.53 K`, cumulative `VD = 2.777% ≤ 3.0%`.
  - **DB-2** (3 of 4 ducts available, `E1`–`E3`; `E4` comms excluded):
    - **`F-05`** (`400 A` to DP-3): `3 × 600 kcmil AL` (`250 kcmil CU` EGC per set, upsized per 250.122(B)) in `E1, E2, E3` → `336.0 A/set` (75 °C cap), `ΔTm = 1.54 K`, cumulative `VD = 2.581% ≤ 3.0%`.
- **Roof Cable Tray `CT-R1`**: `F-04, F-12` (`2 × 4/0 AL`), `F-08, F-13` (`1 × 4/0 AL`); `N = 18` CCC (`k_t = 1.90`), `171.93 A/set`, single-layer `tray_sum_od_in = 12.206 in` including EGCs (`10.404 in` phases only) `≤ 16.20 in`.
- **Voltage Drop & LV Transformer Non-Reset**: Starts at **`T-1` secondary lugs** (nominal `480 V`, zero tap credit) with **no reset** at low-voltage transformers `K-13` or `DP-3` (0% internal loss drop; cumulative primary VD% carried to secondary lugs). All 7 feeder chains are `≤ 2.777%` (`≤ 3.0%`), all 24 branch-VD circuits are `≤ 2.347%` (`≤ 3.0%`), and all 31 non-fire-pump utilization loads are `≤ 4.928%` (`≤ 5.0%`; peak `B-17 = 4.928%`, `B-06 = 4.864%`, `B-09 = 4.856%`). Fire pump **`F-03`** (`#1 CU`) meets NFPA 70 Art. 695 with `1.339% ≤ 5%` at `96 A` FLA and `2.713% ≤ 15%` at `543 A` LRA cumulative from `T-1`.
- **Standardisation & Minimum Installed Cost**:
  - Distinct phase conductor sizes `> #1 AWG`: **5** (`4/0`, `300 kcmil`, `400 kcmil`, `500 kcmil`, `600 kcmil`), meeting the 5-size cap.
  - Total conductor length: **`40,888 ft`** (`≥ 38,000 ft`), earning the **-6% campus quantity break** (`-$5,965.25`).
  - **Total Installed Cost**: **`$150,646.84`** (Material **`$96,979.55`** + Labor **`$53,667.29`**):
    - Conductors (gross): `$99,420.79` (`$74,104.24` Mat / `$25,316.55` Lab)
    - Campus Quantity Break (-6%): `-$5,965.25` (`-$4,446.25` Mat / `-$1,518.99` Lab)
    - Terminations: `$9,601.70` (`$4,462.56` Mat / `$5,139.14` Lab)
    - Interior Rigid Steel Conduit: `$47,589.60` (`$22,859.00` Mat / `$24,730.60` Lab)
    - Existing Duct Banks (`DB-1`, `DB-2`) & Roof Tray (`CT-R1`): `$0.00`