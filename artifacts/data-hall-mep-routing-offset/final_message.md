### Deliverables

1. **`output/solution.py`** — Self-contained, deterministic Python 3 builder (`ifcopenshell==0.8.4`, `numpy`, and stdlib only; no runtime reads of `input/` or network access) that writes the coordinated IFC4 model to `sys.argv[1]` (default `output/model.ifc`) and writes `reconciliation.json` alongside it. Runs headless in ~2.3 s with identical SHA-256 across runs.
2. **`output/model.ifc`** — Validated IFC4 model containing the rebuilt coordination background (328 physical solids total) and clash-free MEP routing.
3. **`output/reconciliation.json`** — Drawing-note reconciliation log (25 entries covering every numeric clearance, size, elevation, and spacing note across all seven Rev 2 sheets: A-101, A-301, A-601, A-602, M-101, E-101, F-101).

---

### Key Engineering & Verification Results

- **Coordination Background Rebuilt from Rev 2 Drawings**:
  - **Access Floor (`IfcSlab`)**: L-shaped 27000 × 24000 mm room minus 8400 × 8400 mm NE cutout, 35 mm panel only (`Z = [-35, 0] mm`).
  - **Columns (`IfcColumn`, 8)**: 450 × 450 mm RC on the 7200 mm structural grid from `A-1 = (7050, 7050)` (excluding `C-3` in the cutout), `Z = [0, 3050] mm`.
  - **Cabinets (`IfcFurniture/USERDEFINED/"Rack"`, 94)**: Row A (26), Row B (21), Row C (20), Row D (27) — 44 C1, 44 C2, 2 N1, 4 N2 (all 42U, H = 2000 mm) set out by west-to-east bay accumulation with omitted column bays (`-600`) and spare bays (`SP`) unmodelled, common cross-aisle east edge at `X = 12600 mm`, and facing rotations about footprint centres (`S, N, S, N`).
  - **CRAHs (`IfcUnitaryEquipment`, 16)**: 4 perimeter CRAHs (`CRAH-01..04`, 1200 × 900 × 2000 mm, facing N) + 12 in-row CRAHs (`CRAH-A01..D03`).
  - **PDUs (`IfcElectricDistributionBoard`, 4)**: `PDU-01..04` (762 × 813 × 1959 mm) flush with served row fronts, preserving 900 mm clear front working spaces.
  - **Containment `CAC-BC`**: 4 roof panels (`IfcCovering`, 1530 × 55.5 mm, `Z = [2000, 2055.5]`, split cleanly at Columns A-1/B-1 and the cross-aisle) + 4 end doors (`IfcDoor`, 60 × 1330 × 2055.5 mm).
  - **Sprinkler Heads (`IfcFireSuppressionTerminal`, 104)**: 94 ceiling heads on the 2500 × 2500 mm grid (shifted clear of cutout walls and Column C-2 per F-101) at deflector `Z = +3025 mm` + 10 in-aisle heads beneath `CAC-BC` at `Z = +1890 mm`.

- **Clash-Free Under-Floor MEP Routing**:
  - Per **A-602 Detail 4**, the 460 mm ceiling sprinkler standoff (`+3025 - 460 = +2565 mm`) falls below the `+2600 mm` minimum clear height, leaving zero overhead pathway zone; all three services are scheduled `OVERHEAD OR PLENUM` and routed in three non-overlapping under-floor tiers strictly within `Z ∈ [-600, -55] mm` (respecting the stricter 20 mm panel-underside clearance across all services):
    - **CT-1 (Telecom Cable Tray, 683 × 127 mm)**: `Z = [-200.0, -73.0] mm`, 5 segments, **47.020 m**.
    - **BW-1 (Power Busway, 128 × 147 mm)**: `Z = [-360.0, -213.0] mm`, 4 segments, **46.926 m**.
    - **CHW-1 (Chilled-Water DN100 Pipe, modelled at stricter 168.3 mm ASTM C585 jacketed OD)**: `Z = [-564.15, -395.85] mm`, 7 segments, **62.036 m**.
  - **Total centreline length**: **155.982 m** (100% under-floor, 0 m overhead).

- **Gate & Compliance Verification (directly on parsed `output/model.ifc`)**:
  - **Schema Gate**: `ifcopenshell.validate(..., express_rules=True)` -> **0 issues**; `MILLIMETRE` length units, metre placements, 2D profile points only (`0` violations), full `IfcProject -> IfcSite -> IfcBuilding -> IfcBuildingStorey` containment (`328/328`), all `Pset_DCM_*` property sets attached.
  - **Clash Gate**: Exhaustive all-pairs 3D solid overlap check across all 53,628 pairs of extracted `ifcopenshell.geom` solids (including same-service joints) -> **0.000000 mm** maximum overlap (`<= 2 mm`).
  - **Connectivity Gate**: 1 connected component per service reaching the West entry `(0, 12470)` within `<= 166.0 mm` (`CHW-1`: 0.0 mm, `CT-1`: 148.5 mm, `BW-1`: 166.0 mm); every cabinet row (A–D) covered `>= 87.3%` by all three services within 2500 mm; all 16 CRAHs within `<= 1383.5 mm` 2D of `CHW-1` (`<= 2500 mm`).
  - **Code Compliance & Diagnostics**: 100% compliant on headroom (`+2600`), sprinkler 460 mm standoff & NFPA 13 obstruction rules across all 104 heads, wide-run rule, PDU 1800 mm overhead dedicated space (`>= 653.85 mm` clear even in plan), and tray–busway 300 mm separation (planar zero-crossing minimum **314.50 mm**). Includes **41** clash-free `BuswaySupport` pedestals (max unsupported span **1316.67 mm <= 1500 mm**) and **36** explicit service terminations (`16 CHWTermination`, `8 TelecomDrop`, `12 BuswayTap`).

Corrections made after the independent check:
- Fixed the two failed requirements (**R7** and **R46**) in `output/solution.py`, regenerated `output/model.ifc` and `output/reconciliation.json`, verified all checks, and updated `/tmp/.harness/claims.json`.

### Changes Made

1. **R7 — IFC4 Spatial Structure & STEP Header Project Identifiers (`output/solution.py` → `output/model.ifc`)**
   - Replaced all fabricated `Northgate` / `Block D` / `Hall