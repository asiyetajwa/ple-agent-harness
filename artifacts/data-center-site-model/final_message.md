### Deliverable

- **`submission/model.ifc`** — ISO-10303-21 STEP Physical File (`IFC4` schema, 166 entities, SI `METRE` units), containing one `IfcProject` (`dcbim_p6_002`), one `IfcSite` (`SITE_p6_002`) with the `DCD_Networks` JSON property set, and all 7 program buildings as extruded-solid `IfcBuilding` entities (`Body`/`SweptSolid`/`IfcExtrudedAreaSolid`) with `IfcBuildingStorey` entities and `DCD_Layout` property sets.

### Key Design & Verification Results

| Program Building | Phase | Footprint `[x0, x1] × [y0, y1]` (m) | Area (m²) | Aspect | Z-Range (m) | Storeys (Elevations m) | GFA (m²) |
|---|---:|---|---:|---:|---|---:|---:|
| `DH_P1` (`data_hall`) | 1 | `[169.0, 248.0] × [203.0, 261.0]` | 4,582.0 | 1.36 | `[0.0, 10.0]` | 2 (`0.0`, `5.0`) | 9,164.0 |
| `DH_P2` (`data_hall`) | 2 | `[82.0, 160.0] × [192.0, 252.0]` | 4,680.0 | 1.30 | `[0.0, 10.0]` | 2 (`0.0`, `5.0`) | 9,360.0 |
| `SUB` (`substation`) | 1 | `[184.0, 232.0] × [170.0, 192.0]` | 1,056.0 | 2.18 | `[0.0, 5.2]` | 1 (`0.0`) | 1,056.0 |
| `CTP` (`cooling_plant`) | 1 | `[254.0, 298.0] × [175.5, 194.0]` | 814.0 | 2.38 | `[0.0, 3.5]` | 1 (`0.0`) | 814.0 |
| `GEN` (`generator_yard`) | 1 | `[278.0, 300.0] × [234.0, 260.0]` | 572.0 | 1.18 | `[0.0, 3.5]` | 1 (`0.0`) | 572.0 |
| `BRM` (`berm`) | 1 | `[238.0, 286.0] × [167.0, 174.0]` | 336.0 | — | `[0.0, 5.4]` | 1 (`0.0`) | 336.0 |
| `RET` (`stormwater_retention`) | 1 | `[210.0, 310.0] × [4.0, 30.0]` | 2,600.0 | — | `[-0.3, 0.0]` | 1 (`0.0`) | 2,600.0 |

- **Objective & Cost Caps** (`1.0 × MV + 0.3 × Road`):
  - **Phase 1**: **245.88 m** (`MV = 148.08 m`, `Road = 326.00 m`) ≤ **314.0 m** cap (68.12 m margin).
  - **Full Build-Out**: **272.16 m** (`MV = 173.16 m`, `Road = 330.00 m`) ≤ **473.0 m** cap (200.84 m margin; 182.54 m below the 454.7 m reference cost).
- **Zoning, Setbacks & Coverage**: All non-exempt buildings maintain ≥ 19.0 m lot-line setback (≥ 18.0 m required); aggregate building coverage is **13.06%** excluding `BRM`/`RET` (13.44% even including `BRM`) ≤ **15.1%**. All structure heights are ≤ 10.0 m (≤ 13.8 m cap), and multi-storey floor-to-floor height is **5.0 m** (within `[3.2, 5.5]` m).
- **Access, Wetlands & Hazard Separation**: Single continuous 6.0 m-wide road network (`RD_P1` + `RD_P2`) enters solely from the south frontage at `(174.0, 0.0)`, threads the central upland corridor outside both wetlands and their 8 m buffers (14.0 m centerline / 11.0 m paved-edge clearance to `WET1`; 26.0 m / 23.0 m to `WET2`), and reaches every occupied/hazardous structure within 4.5–14.0 m (≤ 18.0 m). All 7 buildings maintain ≥ 9.8 m clearance from `WET1` and `WET2`. `GEN` maintains ≥ 30.0 m separation from every occupied structure (`DH_P1` 30.0 m, `CTP` 40.0 m, `SUB` 65.3 m, `DH_P2` 118.0 m; ≥ 28.0 m required).
- **Stormwater Retention**: `RET` provides **2,600.0 m²** vs. 1,614.7 m² required (11.8% of full build-out roofs + paved roads; 1,654.4 m² even if `BRM` is included).
- **3D Acoustics & Visual Screening**: Cumulative receptor noise is **36.03 / 36.96 dB(A)** at `R1` / `R2` in Phase 1 and **36.43 / 37.20 dB(A)** at full build-out (≤ **42.35 dB(A)** with > 5.15 dB margin). `GEN`'s full 3D silhouette (centroid, corners, and edges) is 100% screened from viewer eye height 1.7 m at `R1` (by `DH_P1`, ≥ 6.68 m vertical clearance) and `R2` (by `BRM`, ≥ 2.31 m vertical clearance) using Phase 1 barriers only.
- **MV Network, Phasing & IFC Verification**: Continuous MV distribution (`MV_UTIL`, `MV_P1`, `MV_P2`) connects POI `[320, 195]` through shared bus node `(184, 193)` (1.0 m from `SUB`) to `DH_P1` and `DH_P2` with zero crossings of any building footprint, matching typed `utility_feed` and `power_feed` graph edges. Independent from-scratch STEP/IFC4 parsing and extraction (`validate_ifc.py`) confirmed **0 failures and 0 warnings** across all IFC gates and all 17 binding requirements.