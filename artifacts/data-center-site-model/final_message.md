Delivered the 3D IFC4 BIM site model for the phased two-hall data-center campus (`p6_002`):

- **Deliverable**: `submission/model.ifc` (ISO-10303-21 STEP Physical File, `FILE_SCHEMA(('IFC4'))`, 166 entities, SI `METRE` length units, `IfcProject` -> `IfcSite` -> 7 `IfcBuilding` entities with `Body`/`SweptSolid` `IfcExtrudedAreaSolid` geometry, `IfcBuildingStorey` entities, `DCD_Layout` property sets, and `DCD_Networks` JSON property set on `IfcSite`).

### Building Program & 3D Massing (`submission/model.ifc`)

| LayoutId | LayoutType | Phase | Footprint Polygon (m) | Area (m²) | Aspect | z-Range (m) | Storeys (Elevations m) | GFA (m²) |
|---|---|---:|---|---:|---:|---|---|---:|
| `DH_P1` | `data_hall` | 1 | `[162,188]–[248,241]` | 4,558 | 1.62 | `[0.0, 9.0]` | 2 (`0.0, 4.5`; f2f `4.5 m`) | 9,116 |
| `DH_P2` | `data_hall` | 2 | `[82,192]–[154,256]` | 4,608 | 1.13 | `[0.0, 9.0]` | 2 (`0.0, 4.5`; f2f `4.5 m`) | 9,216 |
| `SUB` | `substation` | 1 | `[266,168]–[302,200]` | 1,152 | 1.13 | `[0.0, 10.0]` | 1 (`0.0`) | 1,152 |
| `GEN` | `generator_yard` | 1 | `[278,238]–[302,262]` | 576 | 1.00 | `[0.0, 3.0]` | 1 (`0.0`) | 576 |
| `CTP` | `cooling_plant` | 1 | `[200,243]–[244,262]` | 836 | 2.32 | `[0.0, 4.0]` | 1 (`0.0`) | 836 |
| `BRM` | `berm` | 1 | `[[295,209],[299,213],[253,259],[249,255]]` | 368 | — | `[0.0, 12.0]` | 1 (`0.0`) | 368 |
| `RET` | `stormwater_retention` | 1 | `[20,18]–[120,40]` | 2,200 | — | `[-0.3, 0.0]` | 1 (`0.0`) | 2,200 |

### Verification & Key Performance Metrics (Independent Round-Trip STEP Extraction)

- **IFC / STEP / Semantic Gates**: Passed (1 `IfcProject`, SI `METRE`, 1 `IfcSite`, 7 extruded convex-polygon `IfcBuilding` solids, zero `BoundingBox` representations, unique valid 22-char IFC GlobalIds, exact 0% `GrossFloorAreaM2` match, valid `DCD_Networks` JSON schema).
- **Design-to-Cost Objective** (`1.0 × MV + 0.3 × Road`):
  - **Phase 1 standalone**: `93.46 m` MV + `319.80 m` road → **`189.40`** (cap `314.0`, margin `124.6`).
  - **Full build-out**: `220.46 m` MV + `336.91 m` road → **`321.54`** (cap `473.0`, margin `151.5`; `133.2` below reference cost `454.7`).
- **Setbacks, Coverage & Wetlands**:
  - All 7 structures sit ≥ `18.0 m` from all lot lines and ≥ `13.25 m` from `WET1`/`WET2` (limit `8.0 m`); all 6 m wide roadways traverse the central upland corridor from the single south entrance at `(178, 0)` with paved road edges ≥ `10.60 m` from `WET1`/`WET2` and clear of all building footprints.
  - Non-exempt building coverage: `7,122 m²` (`7.95%`) in Phase 1 and `11,730 m²` (`13.09%`) at full build-out (cap `15.1% = 13,529.6 m²`).
- **Life Safety & Stormwater**:
  - `GEN` separation to occupied structures: `30.0 m` (`DH_P1`), `34.0 m` (`CTP`), `38.0 m` (`SUB`), `124.0 m` (`DH_P2`) — all ≥ `28.0 m`.
  - Apparatus access from continuous connected roads: `5.0–15.0 m` across all occupied/hazardous structures (limit ≤ `18.0 m`) in both phases.
  - `RET` area `2,200 m²` exceeds `11.8%` of total impervious area in both Phase 1 (`1,110.2 m²` incl. `BRM`) and full build-out (`1,666.1 m²` incl. `BRM`).
- **Acoustics & Visual Screening**:
  - Cumulative 3D noise (cap `42.35 dB(A)`): Phase 1 `R1 = 36.26 dB(A)`, `R2 = 36.59 dB(A)`; Full build-out `R1 = 36.62 dB(A)`, `R2 = 36.83 dB(A)` (`GEN` blocked by `BRM`/`DH_P1`/`SUB`, `CTP` blocked by `DH_P1`).
  - Visual screening of `GEN` from `R1` and `R2` (`z = 1.7 m` eye height): 100% of `GEN` centroid, corners, and edge midpoints (`z = 0.5–3.0 m`) intercepted by Phase 1 `BRM` (`H = 12.0 m`) with > `9.0 m` vertical margin.
- **MV Distribution & Phasing**:
  - Continuous MV network (`MV_UTIL_SUB`, `MV_SUB_DH1`, `MV_SUB_DH2`) from `[320, 195]` through shared junction `(264, 195)` (`2.0 m` from `SUB`) to `DH_P1` (`2.0 m`) and `DH_P2` (`2.0 m`), backed by typed `utility_feed` and `power_feed` edges with `via`, lengths exceeding both edge-to-edge and centroid-to-centroid straight-line distances, and zero cross-phase building-footprint intersections.