Delivered the coordinated IFC4 model generator, generated IFC4 model, and drawing-note reconciliation log for **Meridian Data Center Phase 1 — Data Hall 1 (`hall_seed000_d000`, Rev 2, 2026-07-27)**:

### Deliverables
- **`output/solution.py`** — Self-contained Python script (`ifcopenshell==0.8.4` + `numpy` + stdlib only; zero PNG reads or network calls) accepting `sys.argv[1]` (default `output/model.ifc`), running headless in **~1.7 s** with byte-for-byte deterministic SHA-256 output across repeated runs.
- **`output/model.ifc`** — Valid IFC4 model (270 geometric elements, `MILLI METRE` length unit, placement translations in metres, 2D profiles only, `IfcProject -> IfcSite -> IfcBuilding -> IfcBuildingStorey`, required `Pset_DCM_*` property sets, and exact facing rotations about footprint centres).
- **`output/reconciliation.json`** — Drawing-note reconciliation log documenting all numeric clearances, sizes, counts, ratings, and spacing rules extracted from `A-101`, `A-301`, `A-601`, `A-602`, `M-101`, `E-101`, and `F-101` and how each was applied.

### Rebuilt Coordination Background (254 Elements)
- **Access floor**: 1 `IfcSlab` (`FLOOR` / `"AccessFloor"`), `27000 × 21000 × 35 mm`, `Z ∈ [-35, 0] mm` (pedestals/void excluded; slab at `-900 mm`, soffit at `+3600 mm`).
- **Structural columns**: 6 `IfcColumn` (`COL-A1..C2`), `600 × 600 × 3600 mm` centred at `X ∈ {8400, 16800, 25200} × Y ∈ {8400, 16800} mm`.
- **IT cabinets**: 128 `IfcFurniture` (`USERDEFINED` / `"Rack"`) — 119 `C1` (`600 × 1200 × 2000 mm`) + 9 `N1` (`800 × 1200 × 2000 mm`) across rows A–F (`22/23/18/23/22/20`), common cross-aisle east edge `X = 11400 mm`, clear west service strip `X < 1800 mm`, Pitch Class C facings, with spare (`SP`) slots and north future-row zone (`Y > 17400 mm`) omitted.
- **CRAH units**: 22 `IfcUnitaryEquipment` (`AIRHANDLER` / `"CRAH"`) — 4 perimeter units (`CRAH-01..04`, `1200 × 900 × 2000 mm`, NORTH, `B01/P01/AC01/AQ01`, `100 kW / DN100`) + 18 in-row units (`CRAH-A01..F03`, `600 × 1200 × 2000 mm`, `50 kW / DN50`, `914 mm` clear front service zone verified).
- **PDUs**: 6 `IfcElectricDistributionBoard` (`DISTRIBUTIONBOARD` / `"PDU"`, `PDU-01..06`, `762 × 813 × 1959 mm`, `225 kVA`) at tiles `AJ05, AK10, AJ14, AK19, AJ23, AK28` with front faces flush with served rows, `4238 mm` east-wall clearance at PDU-06, and `900 mm` clear front working space verified.
- **Cold-aisle containment (`CAC-BC`, `CAC-DE`)**: 4 `IfcCovering` roof panels (`1400 mm` wide, `Z ∈ [2000.0, 2055.5] mm`, split at the cross aisle) + 8 `IfcDoor` end doors (`60 × 1200 × 2055.5 mm`, flush outside roof ends with `0.0 mm` overlap).
- **Sprinkler heads**: 79 `IfcFireSuppressionTerminal` (`SPRINKLER`) — 63 ceiling heads (`Z_deflector = 3574.6 mm`, relocating the nominal Col B2 and C2 heads to `(15900, 16500)` and `(25500, 15900)` outside the `1500 mm` column keep-out; max spacing `3600 ≤ 4600 mm`, max wall offset `1500 ≤ 2300 mm`, max coverage area `12.96 ≤ 20.9 m²`) + 16 in-aisle heads (`Z_deflector = 1890.0 mm`, 4 per containment section); 0 under-floor heads.

### Coordinated MEP Routing & Verification Results (16 Axis-Aligned Flush Segments)
- **Routing architecture**: All three networks connect to the west-wall service entry at `(X = 0, Y = 9900) mm`, run N–S trunks inside the west service strip (`X = 1400 mm`), and share the three hot-aisle headers (`Y = 4500, 9900, 15300 mm`), plus a south perimeter CHW header at `Y = 1600 mm`:
  - **`CT-1` Telecom Cable Tray (`683 × 127 mm`)**: Overhead (`Z ∈ [2700.0, 2827.0] mm`), 5 segments, **58.32 m**.
  - **`BW-1` Power Busway (`128 × 147 mm`)**: Under-floor plenum (`Z ∈ [-250.0, -103.0] mm`), 5 segments, **58.87 m**.
  - **`CHW-1` Chilled-Water Pipe (`DN100`, bare `114.3 mm` OD, coordinated ASTM C585 jacketed OD `168.3 mm`)**: Under-floor plenum (`Z ∈ [-550.0, -381.7] mm`), 6 segments, **86.15 m**.
  - **Total routed length**: **203.34 m** (overhead: `58.32 m`, under-floor: `145.02 m`, clear-height band `[0, 2600] mm`: `0.00 m`).
- **Schema gate**: `ifcopenshell.validate.validate(..., express_rules=True)` → **0 issues**.
- **Clash gate**: **0 hard clashes** across all 36,315 element pairs (max pairwise AABB overlap = **0.000000 mm**, including all flush same-service joints and an additional `+25.4 mm` inflation check on top of the `168.3 mm` CHW jacket OD).
- **Connectivity & coverage gates**: Single connected component per service reaching `(0, 9900)`; row coverage **≥ 81.5%** (`CT-1`, `BW-1`) and **≥ 85.0%** (`CHW-1`) on every row A–F within `1500 mm ≤ 2500 mm`; all 22 CRAHs reached by `CHW-1` (max 2D distance `1416 mm`, max 3D centroid distance `2038 mm ≤ 2500 mm`).
- **Code compliance**: Overhead headroom `2700.0 mm ≥ 2600 mm`; under-floor clearance below panel underside `68.0 mm ≥ 20 mm` and above slab `350.0 mm`; ceiling sprinkler clearance `747.6 mm ≥ 460 mm` (outside `450 mm` NFPA 13 obstruction zone); max overhead service width `683 mm ≤ 1200 mm`; tray–busway separation `2803.0 mm ≥ 300 mm`; **0 mm** CHW intrusion into the `1800 mm` dedicated electrical space above any PDU (and zero XY overlap at any elevation).

Corrections made after the independent check:
- Fixed the cold-aisle containment end-door and roof-panel X-coordinates to resolve requirements **R12**, **R15**, and **S1** without altering any other background or MEP elements.

### Changes Made
- **`output/solution.py`**:
  - Recessed the ends of the four containment roof panels (`CAC_ROOF_SECTIONS_X`) by 60 mm to `X = [1860.0, 10140.0]` mm (West, 8280.0 mm long) and `X = [11460.0, 19740.0]` mm