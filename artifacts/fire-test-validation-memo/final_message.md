### Deliverable Produced

- **`output/CFDME-2025-041_E119_validation_memo_revA.docx`** — Formal ASTM E119 Companion Simulation Validation Memorandum from **Gordon Selby, PE (AZ PE #48213)** to **Marguerite Falk, PE (AZ PE #42798)**, dated **10/10/2025**, for Project **CFDME-2025-041** (Ocotillo WUI Wildfire, Phase 1). No existing files on the file server outside `output/` were modified.

---

### Summary of Key Results

1. **Assembly Identity & Certification Coverage:**
   - **Confirmed (`YES`):** The wall assembly run in `Validation/E119_companion_sim_results.csv` (`OAS-WUI-01_revC`, reconciled with drawing `OAS-WA-305mm-DW` Rev A, `09/15/2025`) matches every through-thickness construction parameter strictly bounded by **Red Butte Report No. `RBFMT-25-0918` §2** (`09/24/2025`) and **Ironwood Certification Memo `IWFPE-CERT-25-0374` §1.2** (`09/29/2025`, Marla Kettering, PE, AZ PE #45106): two `50 mm` siliceous-aggregate printed concrete leaves, a `205 mm` open uninsulated air cavity (`305 mm` overall thickness), and continuous `9-gauge` (`3.8 mm`) galvanized steel triangular-zigzag truss ties at `600 mm` o.c. vertical spacing with `25 mm` embedment into each leaf.
   - Panel footprint difference (`1830 mm × 2745 mm` WUI panel in `OAS-WUI-01_revC.FCStd` vs `3.05 m × 3.05 m` / `10 ft × 10 ft` furnace specimen) is noted transparently. Out-of-scope **`OAS-WUI-01_revD.FCStd`** (`10/09/2025` `16:12 MST`, adding a `610 mm` hollow parapet, `50 mm` coping cap, and `25 mm` drip overhang) was **not** run, lacks a written Change Order under SOW §§2 & 8, and falls strictly outside Ironwood `IWFPE-CERT-25-0374` §1.2.

2. **Governing Criterion, Interpolated Crossing Time, and Section 7 Stub Disposition:**
   - Above initial temperature `T(0 min) = 21.0 °C`, linear crossing-time interpolation on `E119_companion_sim_results.csv` yields:
     - **Single-point unexposed-face criterion (`+181 °C` rise / `202.0 °C` absolute on `T_unexposed_max_C`):** **`131 min`** (nearest minute; bracketed between `130 min` at `200.5 °C` and `131 min` at `202.1 °C`) — **GOVERNS**.
     - **Average unexposed-face criterion (`+139 °C` rise / `160.0 °C` absolute on `T_unexposed_avg_C`):** **`176 min`** (nearest minute; bracketed between `176 min` at `159.9 °C` and `177 min` at `160.9 °C`, rather than the `177 min` discrete tripping sample).
     - Interior embedded tie monitor `T_tie_C` (`101 min` at `202.0 °C`) is excluded from ASTM E119 §8 unexposed-face criteria.
   - **Section 7 stub disposition:** The prediction **`S = 131 min`** in Phase 1 Report rev B §7 **stands**, while the incomplete stub must be replaced by the full ASME V&V 20 rollup, Ironwood citation, diagnostics, and scope boundary.

3. **Adopted Experimental Value (`D`) & Disposition of Bianca Rennert's Amended Figure:**
   - **Adopted datum:** **`D = 118 min`** from Red Butte Report No. `RBFMT-25-0918` §5.3 (`TC-6` over the `3.8 mm` steel tie course, backed by five current NIST-traceable calibration certificates).
   - **Bianca Rennert's `129 min` figure:** **Rejected as `D`** under `CFDME-QA-VAL-002` rev 2 §6 because all three mandatory laboratory prerequisites are absent on `10/10/2025` (no signed reissued Red Butte report with amendment sequence, no traceable calibration certificate supporting the revision, and no explicit superseding statement). The client transmittal is retained in Correspondence for the record.

4. **ASME V&V 20 Validation Rollup, Acceptance Evaluation & Maximum Passing Prediction:**
   - **Rollup (`CFDME-QA-VAL-002` rev 2 §3, exact order `S → D → E → u_val`):**
     `S = 131 min` (`E119_companion_sim_results.csv`, `OAS-WUI-01_revC`) | `D = 118 min` (`RBFMT-25-0918`) | `E = +13 min` | `u_val = ±9 min`.
   - **Uncertainty buildup (§4):** Independent firm defaults `u_num = ±4 min` (noting fluid-only wildfire `three_grid_study_outputs.txt` carries no solid wall regions and does not supply `u_num` for E119 CHT), `u_inp = ±6 min`, `u_exp = ±5 min` → RSS `sqrt(77 min²) = ±8.77 min`, reported to whole minutes as **`u_val = ±9 min`**.
   - **Ordered §5 comparisons (`E → u_val → acceptance criterion → outcome`):**
     - `E = +13 min`, `u_val = ±9 min`, primary acceptance criterion **`|E| ≤ 11.8 min`** (`10%` of `D`, exact as it falls).
     - `|E| = 13 min > 11.8 min` (exceeds primary criterion by `1.2 min`) **and** `|E| = 13 min > 9 min` (exceeds `u_val` by `4 min`), in the **non-conservative** direction (`+13 min` over-prediction of endurance) → **resolved model error; no unqualified validation claim may be released** under `CFDME-QA-VAL-002` rev 2 §5.
   - **Largest passing prediction (`S_max`, exact as it falls):** **`129.8 min`** (`118 min + 11.8 min`).

5. **Diagnostic Comparisons, Model Diagnosis, Rework Allocation & Status:**
   - **Criterion separation (`t_avg − t_single`):** Test `163 min − 118 min = 45 min` vs Companion Run `176 min − 131 min = 45 min` (`0 min` difference; both criteria delayed uniformly by `+13 min`).
   - **Governing point above nine-point mean at governance (`ΔT_single − ΔT_avg`):** Test `181 °C − 96 °C = 85 °C` (at `118 min`) vs Companion Run `181.0 °C − 89.8 °C = 91.2 °C` (at crossing `131 min`; `+6.2 °C` wider in simulation).
   - **Diagnosis & rework:** Rules out a tie-only mesh under-resolution failure and diagnoses a **uniform `+13 min` bulk through-wall thermal-transport lag**. Rework belongs primarily in §3.5 temperature-dependent concrete/steel properties (`k(T)`, `ρ(T)`, `c_p(T)` vs constant Appendix A values), `205 mm` cavity `fvDOM`/convection, furnace/ambient boundary conditions, discrete 9-TC probe extraction, and a conjugate grid study (with secondary §6 tie-interface audit). **Zero E119 companion rework has been started** as of `10/10/2025` (`CO-001` is marketing animation, `CO-002` is SOW §3.1 wildfire mesh refinement at `240°/8 m/s` and `270°/8 m/s`, and `log.snappyHexMesh_20251009.txt` is the initial Phase 1 wildfire mesh).

6. **Phase 1 Implications, Wildfire-Claim Scope Gap, Rating Authority, Stamp & Checklist Disposition:**
   - **Phase 1:** Shared through-wall CHT lag plus Mulshi's non-compliant wildfire solver setups (`rhoSimpleFoam` copy and steady `k-epsilon` SIMPLE stalling on `0.87 Hz` / `1.15 s` puffing) pressure the `10/20/2025` Sprint 2 and `11/07/2025` delivery milestones and the `$15,395 USD` (`18.2%`) projected margin; SOW §3.2 wind load remains strictly separate (`+594 Pa` vs `12.4 Pa` psf-to-Pa error).
   - **Wildfire claim gap:** Explicitly addresses Ocotillo's launch claim (*"more fire-resistant than wood-frame construction in a Sonoran WUI wildfire"*), separating what E119 establishes, what it does **not** establish (no WUI exposure, no wildfire survival time, no wood-frame comparison), required physical gap-closure evidence, and mandatory ASME V&V 20 `E ± u_val` reporting format for any future comparison.
   - **Rating impact & authority:** A formally substantiated `129 min` endurance would clear the `120 min` (2-hour) rung by `9 min` (vs current `118 min` / 1-hour / `60 min` rating missing `120 min` by `2 min`), but **only Red Butte** can reissue `RBFMT-25-0918` and **only Ironwood Fire Protection Engineering (Marla Kettering, PE, AZ PE #45106)** can amend or restate the rating.
   - **Verbatim stamp language:** `CFD thermal analysis only. Fire-resistance rating certified separately by others.`
   - **Peer-review checklist (`CFDME-2025-041_peer_review_checklist.docx`):** Enables closure of **Item 6** upon §7 incorporation as a documented non-validating finding and your §5 disposition (noting Verification **Item 4** — where fine-grid wildfire LES already passes `D*/dx = 7.52` [`7.5` dimensionless] and Pope TKE `84%` in `three_grid_study_outputs.txt`, but stays open due to Appendix C placement and no-GCI rules — remains prerequisite to final sign-off per `CFDME-QA-VS-MR` rev 3 §3). **Items 2, 3, 4, 5, 7, 9, and 10 stay open**; **Items 1 and 8 remain closed** (with Item 8's pending Ironwood citation now supplied).
   - **Client-ready response paragraph for Bianca Rennert:** Included in Section 10 (Page 12), ready to send today (`10/10/2025`).

Corrections made after the independent check:
- Updated `output/CFDME-2025-041_E119_validation_memo_revA.docx` to fix **R6** (assembly-identifier reconciliation in Section 1 and Table 1), without modifying any existing file-server records outside `output/`.

### What Changed
1. **Table 1, Row 1 (`Assembly / Drawing ID`) — `output/CFDME-2025-041_E119_validation_memo_revA.docx` (Page 2):**
   - Removed the erroneous entries stating `OAS-WA-305mm-