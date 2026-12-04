Delivered the coordinated IFC4 data hall model and generator for `dc_model` (`hall_seed000_d000`, Meridian Data Center Phase 1 — Data Hall 1, Rev 2 drawing set `A-101`, `A-301`, `A-601`, `A-602`, `M-101`, `E-101`, `F-101`).

### Delivered Files
- **`output/solution.py`** — Self-contained, deterministic Python 3 generator using only Python stdlib, `ifcopenshell==0.8.4`, and `numpy`, with all geometry extracted from the seven Rev 2 drawing sheets baked in as literals (no PNG reads, no network access). Writes one IFC4 file to `sys.argv[1]` (default `output/model.ifc`) in ~2.6 s.
- **`output/model.ifc`** — Default generated IFC4 STEP model (272 coordinated products in `MILLI METRE` project units with 2D profiles, full `IfcProject -> IfcSite -> IfcBuilding -> IfcBuildingStorey` hierarchy, and `Pset_DCM_*` property sets).
- **`output/reconciliation.json`** — Diagnostic drawing-note reconciliation log detailing numeric dimensions, datums, clearances, cross-sheet reconciliations, and verified metrics across all seven sheets.

### Rebuilt Hall Background (`output/model.ifc`)
- **Access floor**: 1 `IfcSlab`/`FLOOR`/`"AccessFloor"`, `27000 × 21000 × 35 mm` (`Z ∈ [-35, 0] mm`, no pedestals/plenum void).
- **Structural columns**: 6 `IfcColumn`/`COLUMN`/`"StructuralColumn"` (`COL-A1..COL-C2`, `600 × 600 mm`, full clear height `Z ∈ [0, 3600] mm` at `X ∈ {8400, 16800, 25200}`, `Y ∈ {8400, 16800}`).
- **Cabinets**: 128 `IfcFurniture`/`USERDEFINED`/`"Rack"` (`119 C1` at `600 × 1200 × 2000 mm` + `9 N1` at `800 × 1200 × 2000 mm`, Rows A=22, B=23, C=18, D=23, E=22, F=20), rotated about footprint centre (`0°` SOUTH for Rows A/C/E, `180°` NORTH for Rows B/D/F). Future expansion zone east of the PDU line is omitted per `A-101` Keyed Note 4.
- **CRAHs**: 22 `IfcUnitaryEquipment`/`AIRHANDLER`/`"CRAH"` — 4 perimeter units (`CRAH-01..04`, `1200 × 900 × 2000 mm` along the south wall facing NORTH at `B01`, `P01`, `AC01`, `AQ01`) and 18 in-row units (`CRAH-A01..F03`, `600 × 1200 × 2000 mm`, 3 per row).
- **PDUs**: 6 `IfcElectricDistributionBoard`/`DISTRIBUTIONBOARD`/`"PDU"` (`PDU-01..PDU-06`, `762 × 813 × 1959 mm`, 225 kVA, front flush with served row front face, unobstructed NFPA 70 110.26(A) working space).
- **Cold-aisle containment**: 4 `IfcCovering`/`CEILING`/`"ContainmentRoof"` panels (`8400 × 1400 × 55.5 mm`, `Z ∈ [2000.0, 2055.5] mm`) and 8 `IfcDoor`/`DOOR`/`"ContainmentDoor"` end doors (`60 × 1400 × 2055.5 mm`, `Z ∈ [0.0, 2055.5] mm`) for `CAC-BC` and `CAC-DE`.
- **Sprinkler heads**: 79 `IfcFireSuppressionTerminal`/`SPRINKLER` — 63 ceiling heads (`Z ∈ [3574.6, 3600.0] mm`, 3000 mm grid with B2/C2 column-corner heads offset clear of columns per `F-101`) and 16 in-aisle heads (`Z ∈ [1890.0, 2000.0] mm`, 8 per containment aisle).

### Coordinated MEP Routing & Verification Results
All three services enter at the verified west-wall entry `(X = 0, Y = 9900 mm, tile A17)` and follow a compact shared 3-hot-aisle header topology (`Y ∈ {4500, 9900, 15300}` fed from a west service-strip trunk at `X = 1350 mm`), with every segment straight, axis-aligned, and face-abutting (`0.0000 mm` overlap, `0.0000 mm` joint gap):

- **Power Busway (`BW-1`, `128 × 147 mm`, 5 segments)**: Overhead tier `Z ∈ [+2750.0, +2897.0] mm` — length **`61.972 m`** (`+150.0 mm` above `+2600 mm` headroom; `677.6 mm` clear below `+3574.6 mm` ceiling deflectors, satisfying both the 460 mm clearance and 450 mm NFPA 13 obstruction rule; width `128 mm <= 1200 mm`).
- **Telecom Cable Tray (`CT-1`, `683 × 127 mm`, 5 segments)**: Under-floor upper tier `Z ∈ [-300.0, -173.0] mm` — length **`61.417 m`** (`118.0 mm` below `-55.0 mm` max under-floor top; **`2923.0 mm`** vertical separation from `BW-1` `>= 300 mm` everywhere).
- **Chilled-Water Pipe (`CHW-1`, DN100 bare OD `114.3 mm`, `25.4 mm` insulation, ASTM C585 coordinated jacketed OD `168.3 mm`, 8 segments)**: Under-floor lower tier `Z_c = -550.0 mm` (`Z ∈ [-634.15, -465.85] mm`) — length **`77.679 m`** (`165.85 mm` clear below `CT-1`; `265.85 mm` above `-900 mm` slab; zero CHW in any PDU dedicated space; south header extended to `X = 24800 mm` with short south stubs to reach all 4 perimeter CRAHs).

| Gate / Check | Verified Result |
|---|---|
| Schema & `express_rules=True` (`IFC4`) | **0 errors** |
| All-pairs hard clash check (36,856 pairs, zero exemptions) | **0 clashes (> 2 mm)**; max overlap = **`0.0000 mm`** |
| Adversarial `+25.4 mm` extra CHW expansion check | **0 clashes** |
| Service connectivity & entry `(0, 9900)` | **3/3 connected** (`BW-1` 5/5, `CT-1` 5/5, `CHW-1` 8/8) |
| Total routed centreline length | **`201.068 m`** (`61.972` overhead / `139.096` under-floor) |
| Row coverage (all 6 rows × 3 services, within `1500 <= 2500 mm`) | Min span **`88.8%`**, min cabinet count **`83.3%`** (`>= 80%`) |
| CRAH coverage (all 22 CRAHs) | Max 2D **`2019.6 mm`**, max 3D **`2093.2 mm`** (`<= 2500 mm`) |
| Determinism & isolated headless run (`sys.argv[1]`) | **Bit-for-bit identical SHA-256** (`~2.6 s << 300 s`) |