The final roof deck design deliverable for **DC-2 Helena Data Centre — Building A** has been packaged at:

- **`/filesystem/final_batch4__structural_task7_roof_deck_design__blind/output/submission.zip`**

containing at its root the four required files:
1. **`deck_design.xlsx`** — Complete design workbook matching the required template sheets (`Zones`, `DesignBasis`, `Drifts`, `CalcSummary`, `Diaphragm`, `BOM`).
2. **`roof_deck_plan.dxf`** — Roof framing and deck zoning drawing in feet (project grid coordinates `x ∈ [0, 240] ft`, `y ∈ [0, 180] ft`), with 14 closed `LWPOLYLINE` zone rectangles on `S-DECK-ZONE`, 3 `TEXT` zone labels placed inside zone rectangles on `S-DECK-TEXT`, roof framing on `S-FRAMING`, and framed openings (`RO-1`, `RO-2`, `RO-3`) on `S-OPENING`.
3. **`constraint_register.xlsx`** — Complete governing requirement register (`Register` sheet, 122 rows `≤ 150` limit) citing exclusively current governing documents (`≤ 1` document and `≤ 2` clauses per row, all numerical values verified verbatim against their cited clauses).
4. **`design_basis.md`** — Engineering narrative prepared for the Structural Engineer of Record (`J. R. Marlow, PE`, Sandalwood Marlow Structural Engineers, PLLC), detailing document precedence, snow and seismic bases, finite-stiffness diaphragm analysis and classification, and zoning/cost optimization.

---

### Key Engineering Results

#### 1. Governing Design Basis (`DesignBasis` & `Drifts`)
- **Geometry of Record:** 3D IFC model `DC2-A-STR Rev C` (with `A-201 Rev C`, `M-401 Rev C`, `S-101 Rev 3`, `S-501 Rev 2`); superseded revisions (`A-201 Rev B`, `EOR-DC-RD-01 Rev 1`, 2019 USGS ASCE 7-16 JSON, 2019 Hall A Butte archive) and adjacent DC-1 Building B equipment rows were excluded.
- **Gravity & Snow (`EOR-DC-RD-01 Rev 2`, `SNOW-2026-014 Rev 0`, `UFC 3-301-01`):** `LR_PSF = 20 psf` (unreduced; 300 lb maintenance load satisfied); `PG_PSF = 63 psf`, `CE = 0.90`, `CT = 1.0`, `IS = 1.10`, `PF_PSF = 43.66 psf`, `GAMMA_PCF = 22.19 pcf`, `hb = 1.968 ft`. Required drift rows:
  - `MEP-PH-1` face `W`: `104.28 psf`, `60.0 → 41.2 ft`
  - `SCR-N` face `S`: `89.46 psf`, `163.67 → 147.54 ft` (at relocated Rev C position `y = 164 ft`)
  - `PARAPET` face `N`: `34.01 psf`, `179.33 → 167.07 ft` (inside face of 8 in parapet)
  - `RTU-1` face `E`: `98.17 psf`, `36.0 → 53.7 ft`
- **Wind (`EOR-DC-RD-01 Rev 2`, `LAT-2026-003 Rev 1`):** `QH_PSF = 29.93 psf`, `A_ZONE_FT = 12.8 ft`, C&C net uplift `-101.2 / -74.2 / -47.3 / -32.3 psf` (Zones 3 / 2 / 1 / 1'); MWFRS `WIND_X_KIP = 118.0 kip`, `WIND_Y_KIP = 152.0 kip`.
- **Seismic (`USGS ASCE 7-22 RC-III Site Class D`, `EOR-DC-RD-01 Rev 2`, `LAT-2026-003 Rev 1`):** `SDS = 0.44`, `SD1 = 0.24`, `IE = 1.25`, `R = 3.25` (OCBF, `Ω₀ = 2.0`, `Cd = 3.25`, `ρ = 1.0`, `Cs = 0.1692`); `W_SEISMIC_PSF = 26.73 psf` (`18.0 + 0.20 × 43.66` since `pf > 30 psf`); `FPX_KIP = 195.43 kip` (gross roof area; net-area sensitivity `190.87 kip` also verified).

#### 2. Optimal Roof Deck Zoning & Installed Cost (`Zones`, `CalcSummary`, `BOM`)
- **Constructability & Coverage:** **2 gages** (`18 ga`, `22 ga` — zero prohibited 16 ga), **3 attachment patterns** (zero button punch on 18 ga; all zones satisfy `≥ 36/7` and `ns ≥ 3`), **3 zones**, **14 non-overlapping rectangles** on exact 6 ft boundaries covering all **1,172 decked cells (`42,192 sf`)** (including continuously beneath open-top `MEP-PH-1`) and excluding all **28 cells (`1,008 sf`)** touched by `RO-1`, `RO-2`, and `RO-3` (`y` up to `84 ft`).

| Zone | Deck Spec | Net Area (sf) | Rects | `φ·Sn` (plf) | `G'` (kip/in) | Max Shear / Cap (plf) | Max Grav / Cap (psf) | Max Uplift / Cap (psf) | Gov. Scenario |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`Z1`** | `18 ga, 36/9, SCREW-10, ns=5` | 8,640 | 2 | 1,225.7 | 45.6 | 992.2 / 1,225.7 | 160.9 / 177.0 | 94.90 / 119.75 | **`S04`** |
| **`Z2`** | `22 ga, 36/9, BP, ns=4` | 15,768 | 4 | 521.5 | 17.6 | 475.0 / 521.5 | 103.5 / 106.0 | 68.71 / 74.50 | **`S04`** |
| **`Z3`** | `18 ga, 36/7, SCREW-10, ns=3` | 17,784 | 8 | 742.7 | 26.8 | 626.3 / 742.7 | 160.9 / 177.0 | 67.90 / 93.14 | **`S02`** |

- **BOM:** `deck area 18 gage = 26,424 sf`, `deck area 22 gage = 15,768 sf`, `support fasteners = 19,120 ea`, `sidelap connectors = 8,868 ea` (`5,364 SCREW-10` + `3,504 BP`).
- **Total Installed Cost (`CP-RD-2026`):** **`$218,128.36`** (`$197,988.36` direct + `$20,140.00` indirects).

#### 3. In-Plane Diaphragm Performance & Classification (`Diaphragm`)
Evaluated at the actual selected `G'` values via the finite-stiffness 41×7 framing + series shear-panel FE model (regularisation spring force `< 0.036% ≪ 2.0%` in every scenario):

| Scenario | Dir | Max Shear (plf) | Max Defl. (in) `[≤ 1.60]` | Max Chord (kip) `[≤ 38.0]` | Max Collector (kip) `[≤ 58.0]` | Classification |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `S05` | X | 396.3 | 0.515 | 11.74 | 15.68 | `semi-rigid` |
| `S06` | Y | 733.3 | 1.066 | 23.49 | 16.39 | `semi-rigid` |
| `S07` | X | 658.4 | 0.817 | 18.84 | 28.11 | `semi-rigid` |
| `S08` | Y | 992.2 | 1.363 | 30.79 | 21.46 *(42.92 amp)* | `semi-rigid` |
| `S10` | X | 658.4 | 0.817 | 18.84 | **56.22** *(Ω₀=2.0)* | `semi-rigid` |

- **`DIAPHRAGM_CLASS`:** **`semi-rigid`** (computed diaphragm-to-average-frame-drift ratio ranges from `0.60` to `1.49 ≤ 2.0` across all lateral scenarios).
- Placing softer `Z2` (`22 ga, G' = 17.6 kip/in`) along the south perimeter (`y = 0..24 ft`) deliberately moderates shear concentration into the stiff south frames (`BF-X1/BF-X2`), keeping the `Ω₀`-amplified collector force (`56.22 kip`) safely within the governing `58.0 kip` `W12×26` bolted splice limit while simultaneously minimizing installed cost.