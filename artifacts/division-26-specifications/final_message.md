The final (100%) Division 26 electrical project specifications and electrical design basis package for **Building 4410, Company Operations Facility, Fort Calder, Georgia** (Contract `W912XX-27-C-0418`, PN `90417`, Army design-bid-build) has been delivered to:

- `/filesystem/final_batch4__electrical_task8_electrical_specs__blind/output/submission.zip`

### Contents of `output/submission.zip`

1. **`specs/` — Six tailored UFGS Division 26 project specification `.docx` files** (edited directly from the August 2026 UFGS SpecsIntact masters with literal plain-paragraph numbering, zero automatic Word list numbering, zero unresolved brackets/blanks, inch-pound units, UFS 1-300-02 compliance, bidirectionally reconciled `1.1 REFERENCES`, exact SOW Table 2 Army reviewer codes `G, AE / G, DO / G, RO`, and SOW Appendix A + SOW 3.9 whitelisted cross-references only):
   - `specs/26 05 73 POWER SYSTEM STUDIES.docx`
   - `specs/26 20 00 INTERIOR DISTRIBUTION SYSTEM.docx`
   - `specs/26 24 13 SWITCHBOARDS.docx`
   - `specs/26 32 15 ENGINE-GENERATOR SET STATIONARY 15-2500 KW, WITH AUXILIARIES.docx`
   - `specs/26 36 23 AUTOMATIC TRANSFER SWITCHES AND BY-PASS-ISOLATION SWITCH.docx` (internal UFGS title `AUTOMATIC TRANSFER SWITCHES AND BY-PASS/ISOLATION SWITCH`)
   - `specs/26 51 00 INTERIOR LIGHTING.docx`
2. **`design_basis.xlsx`** — Electrical design basis workbook with all 7 required sheets:
   - `Sections` (6 delivered sections with basis)
   - `Feeders` (all 17 feeder and service runs sized per `FDB-01 Rev 1`, `CDS-7`, `RDS-1`, and `BLDG4410-E_RevC.ifc`)
   - `ShortCircuit` (all 11 distribution buses recomputed per `SCB-01 Rev 1` and `UP-4410 Rev 2`)
   - `Photometric` (all 36 interior IFC spaces evaluated per `PCB-01 Rev 1`, `A-601`, `E-501 Rev C`, and `L1..L5.ies`)
   - `StepLoad` (3-step generator loading sequence per `GSB-01 Rev 1`, `GEN-1`, `M-601`, and `GLC-01`)
   - `Register` (70 governing requirements mapped clause-by-clause across current criteria and owner/installation standards)
   - `Findings` (13 documented defects in furnished documents/model and their engineering corrections)

### Key Engineering Results & Resolutions

- **Short-Circuit Study (`UP-4410 Rev 2`: 1000 kVA, Z = 5.75%, X/R = 6.5; 250 MVA primary, X/R = 12; zero over-specification, no series ratings)**:
  - **18 kA minimum SCCR**: `MSB` (17.44 kA), `H1A` (15.55 kA), `ATS-E` (15.51 kA), `HE1` (14.58 kA).
  - **14 kA minimum SCCR**: `ATS-L` (13.73 kA), `HM1` (11.56 kA), `H2A` (10.65 kA).
  - **10 kA minimum SCCR**: `LP1A` (6.07 kA), `LP2A` (4.15 kA), `LE1` (2.87 kA), `LC1` (2.86 kA).
- **Feeders & Service Entrance (`FDB-01 Rev 1`, 75 °C copper, PF = 0.9 lagging, <= 40.0% fill, <= 2.0% emergency VD, <= 3.0% normal VD)**:
  - All 17 runs satisfy ampacity, voltage drop, and fill (`<= 40.0%`); cumulative feeder VD is `1.786%` normal / `1.805%` generator to `LE1` (`<= 2.0%`) and `2.397%` to `HM1` (`<= 3.0%`).
  - Service entrance `MSB`: 5 parallel sets `4-#400 kcmil + 1-#350 kcmil EGC` in five 4 in PVC Sch 40 concrete-encased ducts (plus 1 spare 4 in duct with pull wire), `1.158%` VD, `22.54%` fill.
  - Corrected IFC/E-601 feeder defects (`F-02`, `F-03`, `F-04`): upsized `LE1` from `#6` in `1.25 in` EMT (infeasible `51.27%` fill for `#1`) to `1` set `#1 AWG` in **`1.5 in` EMT** (`37.67%` fill, `0.166%` VD); upsized `GEN-ATSL` from `#6` (`2.22%` VD > `2.0%`) to `#4 AWG` in `1.25 in` PVC (`1.447%` VD, `26.67%` fill).
- **Generator Step-Load Sequence (`GEN-1`: 150 kW / 187.5 kVA, 0.8 PF, Xd'' = 0.12 pu)**:
  - Corrected `GLC-01`'s 2-step `23.49%` dip violation (`F-06`) to the minimum feasible **3-step sequence**: Step 1 (`ATS-L`: `EGRESS-LTG, FIRE-ALARM, COMM-MNS, ELEV-CTRL`; `33.0 kVA` start, **`2.07%` dip**, `0.77 s` recovery); Step 2 (`AHU-1, CHWP-1, RECEPT-HE1`; `237.0 kVA` start, **`12.93%` dip**, `1.63 s` recovery); Step 3 (`AHU-2, CHWP-2, EF-1-4`; `253.0 kVA` start, **`13.26%` dip**, `1.66 s` recovery). Total running load = `112.8 kW <= 150 kW`.
- **Interior Photometrics & LPD (`PCB-01 Rev 1`, `IES-26 11.6 & 11.7`)**:
  - Corrected 5 defective spaces in `BLDG4410-E_RevC.ifc` via `PCB-01 par. 8` uniform-grid re-layout (`F-08`–`F-10`: Room `102`: `18 -> 24` L1; Room `116`: `4 -> 6` L5; Room `140`: `30 -> 16` L1; Rooms `198` & `280`: `16 -> 6` L5 each). All 36 spaces pass `IES-26 11.6` within the 10% margin, reducing whole-building interior LPD from `0.2940 W/ft2` (non-compliant) to **`0.2690 W/ft2 <= 0.285 W/ft2`** (`10,330 W / 38,400 ft2`).
- **Dry-Type Transformer Efficiency & Acquisition Compliance (`F-01`)**:
  - Because `DOE_CCMS_Distribution_Transformers_Low-Voltage_Dry-Type.csv` confirms only one brand meets `10 CFR 431.196(a)(3)` April 23, 2029 levels at 45/75/112.5 kVA for June 2028 delivery (`SOW 1.4`) without a Contracting Officer J&A, higher-precedence `FAR 11.002(a)(1)(i)–(ii)` and `FAR 36.202` govern (`SOW 1.5`). Section `26 20 00` therefore specifies competitive `10 CFR 431.196(a)(2)` efficiencies (`98.40%` / `98.60%` / `98.74%`), 115 °C rise for `T-1A`/`T-2A`/`T-E1`, and 80 °C rise + K-13 + `>= 3 dB` below NEMA ST 20 sound level for `T-C1` only.
- **Other Key Tailored Requirements**: `10 ohms` max fall-of-potential grounding resistance across `26 20 00`, `26 24 13`, and `26 32 15` (nonmetallic HDPE water service); cascaded external UL 1449/1283 SPDs at `MSB` (`40/80 kA`, `<= 1200/2000 V` VPR) and `LC1` (`20/40 kA`, `<= 700/1200 V` VPR) with 5-year unlimited replacement warranty; `MSB` Form 9S ANSI C12.20 Class 0.2 Modbus TCP meter + ERMS with local status indicator; `GEN-1` NFPA 110 Class 96 / Type 10 / Level 1, 96-hr UL 142 double-wall sub-base tank, ULSD (no biodiesel), aluminum enclosure `<= 72 dBA` at 23 ft, EPA 40 CFR 60 Subpart IIII certificate, Room 101 remote annunciator, 4-hr 100% kW resistive load bank test, 5-yr warranty, 8-hr training; `ATS-L` (100 A bypass-isolation, Art. 700, `Ip = 1.5`) and `ATS-E` (260 A, Art. 702, 30 s delay, `Ip = 1.0`); `26 51 00` 3500 K, CRI `>= 80`, FEMP efficacy (`120/120/90 lm/W`), 0–10 V dimming to 10%, stand-alone room controls (no networked/wireless/UMCS controls, no Contractor photometric plans, no samples), 10-yr LED warranty, and 4-hr training; SDC D (`Ip = 1.5` designated seismic / `Ip = 1.0` normal) PE-sealed delegated seismic design and independent NETA-accredited (Level III lead) acceptance testing.

Corrections made after the independent check:
- Updated `/filesystem/final_batch4__electrical_task8_electrical_specs__blind/output/submission.zip` (`design_basis.xlsx` and all six Division 26 `.docx` sections under `specs/`) and `/tmp/.harness/claims.json` to resolve every failed requirement while preserving all previously passing sheets and specification sections:

### Summary of Changes

1. **`design_basis.xlsx` (`StepLoad`, `Register`, `Find
- Updated `/filesystem/final_batch4__electrical_task8_electrical_specs__blind/output/submission.zip` and `/tmp/.harness/claims.json` to resolve all ten failed requirements (`R7`, `R17`, `R40`, `R48`, `R51`, `S8`, `S9`, `S10`, `S11`, `S12`) without modifying any previously passing calculation sheets (`Sections`, `Feeders`, `ShortCircuit`, `Photometric`, `StepLoad`, and `Findings` remain identical to