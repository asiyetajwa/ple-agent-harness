The delegated lateral design package for **Building A2 at the Northern Divide Data Campus** (Lewis and Clark County, Montana) has been completed and delivered to:

- **`/filesystem/final_batch4__structural_task5_wind_diaphragm_shear__blind/output/submission.zip`**

### Deliverables Packaged Inside `output/submission.zip`

1. **`lateral_schedule.xlsx`** — Exact nine-worksheet schedule workbook matching `templates/lateral_schedule_template.xlsx` (`DeckZones`, `ChordSchedule`, `Piers`, `ShearWalls`, `Diaphragm`, `Chords`, `Drift`, `Convergence`, and `Cost`) with zero blank cells or placeholders. All reported loads, shears, forces, reactions, and deflections are magnitudes on the **ASD (`0.6W`)** basis at mesh level **L2 (5.0 ft)** across all 12 wind scenarios (`W01–W12`).
2. **`diaphragm_plan.dxf`** — Building-grid DXF plan drawing in feet (SW origin `(0, 0)`) containing all seven required Spec 01 33 00 §1.7 layers (`S-GRID`, `S-DIAP-ZONE`, `S-CHRD`, `S-COLL`, `S-DIAP-SHEAR`, `S-WALL-REAC`, `S-ANNO-TEXT`), presenting both **`TRANSVERSE`** (`W01`, 000° N wind) and **`LONGITUDINAL`** (`W07`, 270° W wind) plans with explicit **`ASD (0.6W)`** load basis on the face.
3. **`constraint_register.xlsx`** — `Register` sheet with 120 verified rows ($\le 150$) covering all 18 current governing documents and clauses (`NDDC-AHJ-014`, `OBD-NDDC-A2`, `TS-2026-02`, `ALTA-2025-77`, `SR-2026-118`, `WT-2026-07`, `EOR-NDDC-A2-S01 Rev 2`, `SJ-201`, `CDS-B36`, `KRS-CH`, `KRS-CN`, `S-201 Rev C`, `A-101 Rev C`, `A-301 Rev C`, `PC-S02 Rev 2`, `NDDC-A2_Federated_Model_2026.ifc`, `Spec 01 33 00`, and `UFC 3-301-01`), strictly one document and one verbatim clause per row, $\le 8$ numbers per row, and zero superseded or other-building citations.
4. **`calculations.pdf`** — 8-page portrait (`8.5 x 11 in`) structural calculation package stating **ASD (`0.6W`)** on the cover and every page header, covering all seven EOR-NDDC-A2-S01 Rev 2 §11.1 sections plus DIAPH-MT 1.0 Verification Example `VE-1`, L1/L2/L3 mesh convergence, L2 unit shear heatmaps, panel connection checks, and cost reconciliation, prepared for the Delegated Lateral Design Engineer for review by **Kestrel Ridge Structural Engineers, PLLC**.
5. **`design_basis.md`** — Design basis narrative carrying Spec 01 33 00 §1.6 **Table 1** (all 9 required items), **Table 2** (governing wind scenario for wall lines `S, E, N1, W, N2, E2`), and complete prose resolution of every inter-document conflict across Transmittal T-204.

---

### Key Engineering Results & Verification Summary

- **Governing Wind Pressures (2021 IBC / ASCE 7-16, Risk Category III, V = 115 mph, Exposure C, $K_d = 0.85$):**
  - $K_{zt} = 1.19$ uniform everywhere (`TS-2026-02 §4`), $z_g = 3940.0\text{ ft}$ (`ALTA-2025-77 §1`) $\Rightarrow K_e = 0.8671$.
  - $q_h(28\text{ ft}) = 28.75\text{ psf}$, $q_p(31\text{ ft}) = 29.37\text{ psf}$, $q_p(36\text{ ft, N108–N111 screen wall}) = 30.31\text{ psf}$; internal pressure ($GC_{pi} = \pm 0.18$) excluded from net MWFRS lateral loads.
- **As-Built Geometry & Piers (`NDDC-A2_Federated_Model_2026.ifc`, `SR-2026-118`, `Roof_Line_Scan_2026-08-14.ply`):**
  - Net roof deck area = **39,600 sf** (240 × 180 ft less 60 × 40 ft NE generator yard notch and 40 × 30 ft mechanical well opening).
  - North mechanical screen wall (`N108–N111`, $x = 96\text{–}168\text{ ft}$) verified as solid precast to **+36.00 ft** (8 ft cantilever, vertical lever factor $32/28 = 1.1429$).
  - Field-cut opening identified in south wall panel **`S14`** ($s = 194.5\text{–}202.5\text{ ft}$, omitted from `PC-S01`, `PC-S02 Rev 2`, and `A-301 Rev C`), yielding active 2.50 ft left pier `S14-P1` ($k = 5.703\text{ kip/in}$) and neglected 1.50 ft right leg ($< 2.0\text{ ft}$), for **73 active piers** across 63 panels.
- **DIAPH-MT 1.0 Verification & Convergence (`EOR-NDDC-A2-S01 Rev 2 §9.7–§9.8`):**
  - **VE-1** reproduced exactly: 240 elements / 273 nodes, Y resultant 20.00 kips, reactions 10.00 / 10.00 kips, max shear 185.23 plf (185.2), max chord 2.57 kips, max Y disp 0.1669 in.
  - **Mesh Convergence** on Wall W reaction in `W01`: L1 (10 ft, 396 elems) = 46.408 kips, L2 (5 ft, 1,584 elems) = 46.588 kips, L3 (2.5 ft, 6,336 elems) = 46.678 kips — relative change L2 to L3 = **`0.193% <= 5.0%`**.
  - Independent EOR re-analysis directly from `lateral_schedule.xlsx` agrees to `< 0.005 plf`, `< 0.005 kips`, and `< 0.00005 in` across all 12 scenarios.
- **Optimized Lateral Design & Acceptance Compliance (All 12 Scenarios, ASD `0.6W`):**
  - **Roof Deck (`CDS-B36`, $\Omega_d = 2.35$):** **4 distinct types** ($\le 4$ cap per `OBD-NDDC-A2 §4.6`): `D22-36/4-2` (`Z11, Z13, Z21, Z22 [1.15x G' = 20.47 kip/in, strength unadjusted], Z23`), `D22-36/4-4` (`Z31, Z42`), `D22-36/7-4` (`Z32, Z33, Z41, Z43`), and `D18-36/9-4` (`Z12`). Max element shear D/C = **`0.881 <= 1.000`**.
  - **Chords & Collectors (`KRS-CH` A572 Gr 50):** `PL12x1` along `C-E2` (40 ft) and `PL3x3/8` along the remaining 11 lines; max tension D/C = **`0.299`**, max compression D/C = **`0.560 <= 1.000`**.
  - **Deflection & Drift:** Max ASD relative diaphragm deflection = **`0.5300 in <= 0.5500 in`**; max ASD pier drift = **`0.0406 in <= 0.8400 in`** ($h/400$).
  - **Panel Connections (`KRS-CN`):** Max cast-in B1 shear D/C = **`0.972 <= 1.000`** (`E201`: 13.605 $\le$ 14.00 kips); **8 panels** (`N201, N202, N204, E201, E202, E203, E204, N112`) provided with Type T1 tie-downs (post-T1 max overturning D/C = **`0.993 <= 1.000`** under `0.6D + 0.6W` on gross area); **199 Type E1 embeds** across 63 panels.
  - **Total Installed Cost (`OBD-NDDC-A2 §4.7`):** Roof deck `$141,624.00` + Chords/collectors `$18,404.74` + E1 embeds `$36,815.00` + T1 tie-downs `$19,600.00` = **`$216,443.74 <= $310,000.00`** (`$93,556.26` under cap).