"""Coordinated IFC4 model generator for Data Hall 1 (hall_seed000_d000).

Project: Meridian Data Center Phase 1 (MDC-2026-014), Data Hall 1, Rev 2 (2026-07-27)
Rebuilds the full coordination background from drawing sheets A-101, A-301, A-601,
A-602, M-101, E-101, and F-101 (baked in as literals; zero external reads) and routes
three clash-free, code-compliant MEP service networks:
  - CT-1: Telecom Cable Tray (683 x 127 mm) — Overhead plenum (Z in [2700.0, 2827.0] mm)
  - BW-1: Power Busway (128 x 147 mm) — Under-floor plenum (Z in [-250.0, -103.0] mm)
  - CHW-1: Chilled-Water Pipe (DN100, bare OD 114.3 mm, coordinated jacketed OD 168.3 mm)
           — Under-floor plenum (Z in [-550.0, -381.7] mm)

Usage:
    python3 output/solution.py [output_ifc_path]
Default output path: output/model.ifc (relative to this script's directory).
"""

import math
import os
import sys
import uuid

import ifcopenshell
import ifcopenshell.api
import ifcopenshell.guid
import numpy as np

# ---------------------------------------------------------------------------
# Output path
# ---------------------------------------------------------------------------
_DEFAULT_OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "model.ifc")
OUT_PATH = sys.argv[1] if len(sys.argv) > 1 else _DEFAULT_OUT

# Deterministic UUID namespace for reproducible IFC GlobalIds
_GUID_NS = uuid.UUID("6ba7b810-9dad-11d1-80b4-00c04fd430c8")


def _det_guid(key: str) -> str:
    return ifcopenshell.guid.compress(uuid.uuid5(_GUID_NS, f"hall_seed000_d000:{key}").hex)


# ---------------------------------------------------------------------------
# Hall geometry & design literals reconciled from sheets A-101 .. F-101
# All coordinates in millimetres (project length unit = MILLI METRE).
# Placement translations are converted to metres (/ 1000.0) per ifcopenshell API.
# ---------------------------------------------------------------------------
HALL_X = 27000.0          # East-West internal span (45 tiles x 600 mm)
HALL_Y = 21000.0          # North-South internal span (35 tiles x 600 mm)
TILE_PITCH = 600.0

SLAB_TOP_Z = -900.0       # Structural slab top
FLOOR_PANEL_THK = 35.0    # Access-floor panel Z in [-35, 0] mm
FFL_Z = 0.0               # Finished floor datum
SOFFIT_Z = 3600.0         # Ceiling slab soffit

# Structural columns (A-101, A-301 Note 4, M-101 Note 7): 600x600 mm, Z in [0, 3600]
COL_SIZE = 600.0
COLUMNS = [
    ("COL-A1", "A1", 8400.0, 8400.0),
    ("COL-B1", "B1", 16800.0, 8400.0),
    ("COL-C1", "C1", 25200.0, 8400.0),
    ("COL-A2", "A2", 8400.0, 16800.0),
    ("COL-B2", "B2", 16800.0, 16800.0),
    ("COL-C2", "C2", 25200.0, 16800.0),
]

# Cabinet rows A-F (A-101, A-601):
# Common cross-aisle east edge = 11400 mm (tile column T); west service strip = 1800 mm (col D)
ROW_WEST_X = 1800.0
CROSS_AISLE_EAST_X = 11400.0
CAB_DEPTH = 1200.0
CAB_HEIGHT = 2000.0
C1_WIDTH = 600.0
N1_WIDTH = 800.0
CU_WIDTH = 600.0

ROW_SPECS = [
    # (row_id, center_y, facing, bay_sequence)
    ("A", 3000.0,  "SOUTH", "4C1.CU.3C1.N1.3C1.CU.CA.6C1.SP.CU.5C1"),
    ("B", 6000.0,  "NORTH", "4C1.CU.5C1.2N1.CU.CA.7C1.SP.CU.5C1"),
    ("C", 8400.0,  "SOUTH", "3C1.CU.6C1.2-600.CU.CA.N1.4C1.CU.SP.C1.2-600.3C1"),
    ("D", 11400.0, "NORTH", "4C1.CU.3C1.2N1.2C1.CU.CA.7C1.SP.CU.5C1"),
    ("E", 13800.0, "SOUTH", "4C1.CU.5C1.N1.C1.CU.CA.6C1.SP.CU.5C1"),
    ("F", 16800.0, "NORTH", "4C1.CU.5C1.2-600.CU.CA.2N1.5C1.SP.-600.CU.4C1"),
]

# Perimeter CRAH units along south wall (A-101, A-601, M-101):
# 1200 W x 900 D x 2000 H, facing NORTH (+Y), SW corners at tiles B01, P01, AC01, AQ01
PERIM_CRAH_W = 1200.0
PERIM_CRAH_D = 900.0
PERIM_CRAH_H = 2000.0
PERIMETER_CRAHS = [
    ("CRAH-01", "B01",  600.0,   0.0),
    ("CRAH-02", "P01",  9000.0,  0.0),
    ("CRAH-03", "AC01", 16800.0, 0.0),
    ("CRAH-04", "AQ01", 25200.0, 0.0),
]

# PDUs at east ends of rows A-F (A-101, A-601, E-101):
# 762 W x 813 D x 1959 H, 1800 mm east of each row's east end, front flush with row front
PDU_W = 762.0
PDU_D = 813.0
PDU_H = 1959.0
PDU_EAST_AISLE = 1800.0
PDU_TAGS = {
    "A": ("PDU-01", "AJ05"),
    "B": ("PDU-02", "AK10"),
    "C": ("PDU-03", "AJ14"),
    "D": ("PDU-04", "AK19"),
    "E": ("PDU-05", "AJ23"),
    "F": ("PDU-06", "AK28"),
}

# Cold-aisle containment (A-101, A-301 Detail 3, A-602):
# Two contained cold aisles: CAC-BC (Y center 7200) and CAC-DE (Y center 12600).
# Each has 2 roof panels (west [1860, 10140], east [11460, 19740], width 1400 mm,
# Z in [2000.0, 2055.5] mm) and 4 end doors (60 mm thick x 1200 mm aisle width x 2055.5 mm H)
# recessed flush at the ends of the [1800, 10200] and [11400, 19800] containment sections
# so the full 1800 mm west service strip [0, 1800] and 1200 mm cross aisle [10200, 11400]
# remain completely unobstructed with 0.0 mm door-to-roof overlap.
CAC_AISLES = [
    ("CAC-BC", 7200.0),
    ("CAC-DE", 12600.0),
]
CAC_ROOF_SECTIONS_X = [
    ("W", 1860.0, 10140.0),
    ("E", 11460.0, 19740.0),
]
CAC_ROOF_WIDTH = 1400.0
CAC_ROOF_Z_BOT = 2000.0
CAC_ROOF_THK = 55.5
CAC_DOOR_THK = 60.0
CAC_DOOR_WIDTH = 1200.0
CAC_DOOR_H = 2055.5
CAC_DOOR_SPANS_X = [
    ("1", "West", 1800.0, 1860.0),
    ("2", "West", 10140.0, 10200.0),
    ("3", "East", 11400.0, 11460.0),
    ("4", "East", 19740.0, 19800.0),
]

# Sprinkler heads (F-101, A-301, A-602):
# 63 ceiling pendent heads on nominal 9x7 grid (1500 + 3000*i, 1500 + 3000*j),
# deflector at Z = 3574.6 mm (25.4 mm below +3600 mm soffit), solid Z in [3574.6, 3600.0].
# Heads falling inside any column's 1500x1500 mm keep-out (Detail 2 / Note 4) are
# relocated to the nearest clear 600 mm tile centre:
#   (16500, 16500) near Col B2 (16800, 16800) -> (15900, 16500)
#   (25500, 16500) near Col C2 (25200, 16800) -> (25500, 15900)
# Plus 16 in-aisle pendent heads beneath CAC-BC and CAC-DE roofs (4 per section),
# deflector 110 mm below containment soffit at Z = 1890.0 mm, solid Z in [1890.0, 2000.0].
SPK_RADIUS = 19.0
CEIL_SPK_DEFLECTOR_Z = 3574.6
INAISLE_SPK_DEFLECTOR_Z = 1890.0
INAISLE_SPK_XS_W = [2300.0, 4766.667, 7233.333, 9700.0]
INAISLE_SPK_XS_E = [11900.0, 14366.667, 16833.333, 19300.0]

# MEP Service section properties & tier elevations (A-602, M-101, E-101):
# Service entry on west wall at X = 0, Y = 9900 (Tile A17).
ENTRY_Y = 9900.0
TRUNK_X = 1400.0   # Inside 1800 mm west service strip, clear of racks & containment doors

# Hot-aisle shared header Y coordinates (serving rows A/B, C/D, E/F at 1500 mm <= 2500 mm):
Y_AISLE_AB = 4500.0
Y_AISLE_CD = 9900.0
Y_AISLE_EF = 15300.0
Y_SOUTH_PERIM = 1600.0   # South perimeter CHW header serving CRAH-01..04

# CT-1 Telecom Cable Tray: 683 W x 127 H mm, Overhead Z in [2700.0, 2827.0] mm
CT_W = 683.0
CT_H = 127.0
CT_Z_BOT = 2700.0

# BW-1 Power Busway: 128 W x 147 H mm, Under-floor plenum Z in [-250.0, -103.0] mm
BW_W = 128.0
BW_H = 147.0
BW_Z_BOT = -250.0

# CHW-1 Chilled-Water Pipe: DN100 (bare OD 114.3 mm, insulated >= 25.4 mm, jacketed OD 168.3 mm)
# Under-floor plenum Z centre = -465.85 mm -> Z in [-550.0, -381.7] mm
CHW_BARE_OD = 114.3
CHW_INSUL_THK = 25.4
CHW_JACKET_OD = 168.3
CHW_RADIUS = CHW_JACKET_OD / 2.0
CHW_Z_CTR = -465.85


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def _idx_to_col(i: int) -> str:
    s = ""
    i += 1
    while i > 0:
        i, r = divmod(i - 1, 26)
        s = chr(ord("A") + r) + s
    return s


def _tile_address(x_mm: float, y_mm: float) -> str:
    ci = int(x_mm // TILE_PITCH)
    ri = int(y_mm // TILE_PITCH) + 1
    return f"{_idx_to_col(ci)}{ri:02d}"


def _parse_bay_sequence(seq: str):
    items = []
    for tok in seq.split("."):
        if tok == "CA":
            items.append(("CA", 1200.0))
        elif tok == "CU":
            items.append(("CU", CU_WIDTH))
        elif tok == "SP":
            items.append(("SP", C1_WIDTH))
        elif tok == "-600":
            items.append(("OMIT", C1_WIDTH))
        elif tok == "2-600":
            items.append(("OMIT", C1_WIDTH))
            items.append(("OMIT", C1_WIDTH))
        elif tok.endswith("C1"):
            n = int(tok[:-2]) if tok[:-2] else 1
            items.extend([("C1", C1_WIDTH)] * n)
        elif tok.endswith("N1"):
            n = int(tok[:-2]) if tok[:-2] else 1
            items.extend([("N1", N1_WIDTH)] * n)
        else:
            raise ValueError(f"Unknown bay token: {tok}")
    return items


def _make_placement_matrix(x_mm: float, y_mm: float, z_mm: float, yaw_deg: float = 0.0) -> np.ndarray:
    """Return 4x4 placement matrix with translation in METRES and Z-rotation."""
    rad = math.radians(yaw_deg)
    c, s = math.cos(rad), math.sin(rad)
    m = np.eye(4, dtype=float)
    m[0, 0], m[0, 1] = c, -s
    m[1, 0], m[1, 1] = s, c
    m[0, 3] = x_mm / 1000.0
    m[1, 3] = y_mm / 1000.0
    m[2, 3] = z_mm / 1000.0
    return m


def _make_axis_extrusion_matrix(axis: str, x_mm: float, y_mm: float, z_mm: float) -> np.ndarray:
    """Return 4x4 right-handed placement matrix orienting local +Z along world axis."""
    m = np.eye(4, dtype=float)
    if axis == "X":
        # local_x -> +Y, local_y -> +Z, local_z -> +X  (det = +1)
        m[:3, 0] = [0.0, 1.0, 0.0]
        m[:3, 1] = [0.0, 0.0, 1.0]
        m[:3, 2] = [1.0, 0.0, 0.0]
    elif axis == "Y":
        # local_x -> +Z, local_y -> +X, local_z -> +Y  (det = +1)
        m[:3, 0] = [0.0, 0.0, 1.0]
        m[:3, 1] = [1.0, 0.0, 0.0]
        m[:3, 2] = [0.0, 1.0, 0.0]
    elif axis == "Z":
        pass
    else:
        raise ValueError(f"Invalid axis: {axis}")
    m[0, 3] = x_mm / 1000.0
    m[1, 3] = y_mm / 1000.0
    m[2, 3] = z_mm / 1000.0
    return m


def _create_box_rep(model, body_ctx, x_dim: float, y_dim: float, z_dim: float):
    """Create a SweptSolid box centred on local XY = (0,0), spanning local Z in [0, z_dim]."""
    profile = model.create_entity(
        "IfcRectangleProfileDef",
        ProfileType="AREA",
        XDim=float(x_dim),
        YDim=float(y_dim),
    )
    pos = model.create_entity(
        "IfcAxis2Placement3D",
        Location=model.create_entity("IfcCartesianPoint", Coordinates=(0.0, 0.0, 0.0)),
    )
    direction = model.create_entity("IfcDirection", DirectionRatios=(0.0, 0.0, 1.0))
    solid = model.create_entity(
        "IfcExtrudedAreaSolid",
        SweptArea=profile,
        Position=pos,
        ExtrudedDirection=direction,
        Depth=float(z_dim),
    )
    rep = model.create_entity(
        "IfcShapeRepresentation",
        ContextOfItems=body_ctx,
        RepresentationIdentifier="Body",
        RepresentationType="SweptSolid",
        Items=[solid],
    )
    return model.create_entity("IfcProductDefinitionShape", Representations=[rep])


def _create_cylinder_rep(model, body_ctx, radius: float, length: float):
    """Create a SweptSolid cylinder centred on local XY = (0,0), spanning local Z in [0, length]."""
    profile = model.create_entity(
        "IfcCircleProfileDef",
        ProfileType="AREA",
        Radius=float(radius),
    )
    pos = model.create_entity(
        "IfcAxis2Placement3D",
        Location=model.create_entity("IfcCartesianPoint", Coordinates=(0.0, 0.0, 0.0)),
    )
    direction = model.create_entity("IfcDirection", DirectionRatios=(0.0, 0.0, 1.0))
    solid = model.create_entity(
        "IfcExtrudedAreaSolid",
        SweptArea=profile,
        Position=pos,
        ExtrudedDirection=direction,
        Depth=float(length),
    )
    rep = model.create_entity(
        "IfcShapeRepresentation",
        ContextOfItems=body_ctx,
        RepresentationIdentifier="Body",
        RepresentationType="SweptSolid",
        Items=[solid],
    )
    return model.create_entity("IfcProductDefinitionShape", Representations=[rep])


def _add_element(
    model,
    storey,
    ifc_class: str,
    name: str,
    predefined_type: str,
    object_type: str,
    representation,
    matrix: np.ndarray,
    pset_name: str,
    pset_props: dict,
    guid_key: str,
):
    el = ifcopenshell.api.run(
        "root.create_entity",
        model,
        ifc_class=ifc_class,
        name=name,
        predefined_type=predefined_type,
    )
    el.GlobalId = _det_guid(guid_key)
    el.ObjectType = object_type
    el.Representation = representation
    ifcopenshell.api.run("spatial.assign_container", model, relating_structure=storey, products=[el])
    ifcopenshell.api.run("geometry.edit_object_placement", model, product=el, matrix=matrix)
    pset = ifcopenshell.api.run("pset.add_pset", model, product=el, name=pset_name)
    pset.GlobalId = _det_guid(f"pset:{guid_key}:{pset_name}")
    ifcopenshell.api.run("pset.edit_pset", model, pset=pset, properties=pset_props)
    return el


def _connect_segments(model, seg_a, seg_b, key: str):
    model.create_entity(
        "IfcRelConnectsElements",
        GlobalId=_det_guid(f"conn:{key}"),
        RelatingElement=seg_a,
        RelatedElement=seg_b,
    )


def _build_ceiling_sprinkler_coords():
    """Return all 63 ceiling sprinkler (x, y) coords per F-101 with 1500 mm column keep-out."""
    keepout_half = 750.0  # 1500 mm square keep-out centred on each column (F-101 Detail 2)
    coords = []
    for j in range(7):
        ny = 1500.0 + 3000.0 * j
        for i in range(9):
            nx = 1500.0 + 3000.0 * i
            hx, hy = nx, ny
            for _, _, cx, cy in COLUMNS:
                if abs(hx - cx) < keepout_half and abs(hy - cy) < keepout_half:
                    # Relocate to nearest clear 600 mm tile centre outside keep-out
                    # keeping max wall distance <= 1500 mm (F-101 Note 4 & Coverage Check)
                    if abs(cx - 16800.0) < 1.0 and abs(cy - 16800.0) < 1.0:
                        hx, hy = 15900.0, 16500.0
                    elif abs(cx - 25200.0) < 1.0 and abs(cy - 16800.0) < 1.0:
                        hx, hy = 25500.0, 15900.0
                    else:
                        hx = cx - 900.0
            coords.append((hx, hy))
    return coords


def build_model() -> ifcopenshell.file:
    model = ifcopenshell.api.run("project.create_file", version="IFC4")

    # Spatial structure: IfcProject -> IfcSite -> IfcBuilding -> IfcBuildingStorey
    project = ifcopenshell.api.run(
        "root.create_entity", model, ifc_class="IfcProject", name="Meridian Data Center Phase 1"
    )
    project.GlobalId = _det_guid("project")
    project.LongName = "MDC-2026-014 Data Hall 1 (hall_seed000_d000)"

    ifcopenshell.api.run("unit.assign_unit", model, length={"is_metric": True, "raw": "MILLIMETRES"})

    ctx_model = ifcopenshell.api.run("context.add_context", model, context_type="Model")
    body_ctx = ifcopenshell.api.run(
        "context.add_context",
        model,
        context_type="Model",
        context_identifier="Body",
        target_view="MODEL_VIEW",
        parent=ctx_model,
    )

    site = ifcopenshell.api.run("root.create_entity", model, ifc_class="IfcSite", name="Meridian Campus")
    site.GlobalId = _det_guid("site")
    building = ifcopenshell.api.run(
        "root.create_entity", model, ifc_class="IfcBuilding", name="Meridian Data Center Phase 1"
    )
    building.GlobalId = _det_guid("building")
    storey = ifcopenshell.api.run(
        "root.create_entity", model, ifc_class="IfcBuildingStorey", name="Data Hall 1"
    )
    storey.GlobalId = _det_guid("storey")
    storey.Elevation = 0.0

    ifcopenshell.api.run("aggregate.assign_object", model, relating_object=project, products=[site])
    ifcopenshell.api.run("aggregate.assign_object", model, relating_object=site, products=[building])
    ifcopenshell.api.run("aggregate.assign_object", model, relating_object=building, products=[storey])

    # Set deterministic GlobalIds on spatial relations
    for idx, rel in enumerate(model.by_type("IfcRelAggregates")):
        rel.GlobalId = _det_guid(f"rel_agg:{idx}")

    # -----------------------------------------------------------------------
    # 1. Access Floor Panel (27000 x 21000 x 35 mm, Z in [-35, 0] mm)
    # -----------------------------------------------------------------------
    _add_element(
        model,
        storey,
        ifc_class="IfcSlab",
        name="ACCESS-FLOOR",
        predefined_type="FLOOR",
        object_type="AccessFloor",
        representation=_create_box_rep(model, body_ctx, HALL_X, HALL_Y, FLOOR_PANEL_THK),
        matrix=_make_placement_matrix(HALL_X / 2.0, HALL_Y / 2.0, -FLOOR_PANEL_THK, 0.0),
        pset_name="Pset_DCM_AccessFloor",
        pset_props={
            "PanelThicknessMM": FLOOR_PANEL_THK,
            "TilePitchMM": TILE_PITCH,
            "PlenumDepthMM": abs(SLAB_TOP_Z),
            "MinUnderPanelClearanceMM": 20.0,
            "RoomLengthXMM": HALL_X,
            "RoomWidthYMM": HALL_Y,
            "ClearHeightMM": SOFFIT_Z,
        },
        guid_key="access_floor",
    )

    # -----------------------------------------------------------------------
    # 2. Structural Columns (6 x 600x600x3600 mm, Z in [0, 3600] mm)
    # -----------------------------------------------------------------------
    for tag, grid, cx, cy in COLUMNS:
        _add_element(
            model,
            storey,
            ifc_class="IfcColumn",
            name=tag,
            predefined_type="COLUMN",
            object_type="Column",
            representation=_create_box_rep(model, body_ctx, COL_SIZE, COL_SIZE, SOFFIT_Z),
            matrix=_make_placement_matrix(cx, cy, FFL_Z, 0.0),
            pset_name="Pset_DCM_Column",
            pset_props={
                "GridLocation": grid,
                "WidthMM": COL_SIZE,
                "DepthMM": COL_SIZE,
                "HeightMM": SOFFIT_Z,
                "CenterXMM": cx,
                "CenterYMM": cy,
            },
            guid_key=f"col:{tag}",
        )

    # -----------------------------------------------------------------------
    # 3. IT Cabinets (128: 119 C1 + 9 N1), In-Row CRAHs (18), and PDUs (6)
    # Facing convention: local +Y = front face -> NORTH = 0 deg, SOUTH = 180 deg,
    # rotated about the footprint centre (cx, cy).
    # -----------------------------------------------------------------------
    for row_id, cy, facing, seq in ROW_SPECS:
        yaw = 0.0 if facing == "NORTH" else 180.0
        y_south = cy - CAB_DEPTH / 2.0
        x = ROW_WEST_X
        rack_num = 0
        crah_num = 0

        for kind, w in _parse_bay_sequence(seq):
            if kind == "CA":
                x = CROSS_AISLE_EAST_X
                continue

            cx = x + w / 2.0
            tile = _tile_address(x, y_south)

            if kind in ("C1", "N1"):
                rack_num += 1
                tag = f"RACK-{row_id}{rack_num:02d}"
                _add_element(
                    model,
                    storey,
                    ifc_class="IfcFurniture",
                    name=tag,
                    predefined_type="USERDEFINED",
                    object_type="Rack",
                    representation=_create_box_rep(model, body_ctx, w, CAB_DEPTH, CAB_HEIGHT),
                    matrix=_make_placement_matrix(cx, cy, FFL_Z, yaw),
                    pset_name="Pset_DCM_Rack",
                    pset_props={
                        "Tag": tag,
                        "Row": row_id,
                        "CabinetType": kind,
                        "TileAddress": tile,
                        "WidthMM": w,
                        "DepthMM": CAB_DEPTH,
                        "HeightMM": CAB_HEIGHT,
                        "RackUnits": 42,
                        "Facing": facing,
                        "FacingAngleDeg": yaw,
                        "DesignPowerKW": 8.0,
                        "MaxLoadKG": 1363.0,
                    },
                    guid_key=f"rack:{tag}",
                )
            elif kind == "CU":
                crah_num += 1
                tag = f"CRAH-{row_id}{crah_num:02d}"
                _add_element(
                    model,
                    storey,
                    ifc_class="IfcUnitaryEquipment",
                    name=tag,
                    predefined_type="AIRHANDLER",
                    object_type="CRAH",
                    representation=_create_box_rep(model, body_ctx, w, CAB_DEPTH, CAB_HEIGHT),
                    matrix=_make_placement_matrix(cx, cy, FFL_Z, yaw),
                    pset_name="Pset_DCM_Cooling",
                    pset_props={
                        "Tag": tag,
                        "UnitType": "InRow",
                        "Row": row_id,
                        "TileAddress": tile,
                        "WidthMM": w,
                        "DepthMM": CAB_DEPTH,
                        "HeightMM": CAB_HEIGHT,
                        "Facing": facing,
                        "FacingAngleDeg": yaw,
                        "CoolingCapacityKW": 50.0,
                        "AirflowM3H": 9000.0,
                        "CHWBranchSize": "DN50",
                        "FrontServiceClearanceMM": 914.0,
                    },
                    guid_key=f"crah:{tag}",
                )
            # SP (spare) and OMIT (column bay) are intentionally unmodelled per A-101/A-601
            x += w

        row_end_x = x

        # PDU serving this row: 1800 mm east of row end, front face flush with row front
        pdu_tag, pdu_sched_tile = PDU_TAGS[row_id]
        pdu_x_west = row_end_x + PDU_EAST_AISLE
        pdu_cx = pdu_x_west + PDU_W / 2.0
        if facing == "SOUTH":
            # Front flush with row south face (y_south)
            pdu_y_south = y_south
        else:
            # Front flush with row north face (cy + CAB_DEPTH / 2.0)
            pdu_y_south = (cy + CAB_DEPTH / 2.0) - PDU_D
        pdu_cy = pdu_y_south + PDU_D / 2.0
        pdu_tile = _tile_address(pdu_x_west, pdu_y_south)
        assert pdu_tile == pdu_sched_tile, f"{pdu_tag} tile {pdu_tile} != {pdu_sched_tile}"

        _add_element(
            model,
            storey,
            ifc_class="IfcElectricDistributionBoard",
            name=pdu_tag,
            predefined_type="DISTRIBUTIONBOARD",
            object_type="PDU",
            representation=_create_box_rep(model, body_ctx, PDU_W, PDU_D, PDU_H),
            matrix=_make_placement_matrix(pdu_cx, pdu_cy, FFL_Z, yaw),
            pset_name="Pset_DCM_Power",
            pset_props={
                "Tag": pdu_tag,
                "ServedRow": row_id,
                "TileAddress": pdu_tile,
                "WidthMM": PDU_W,
                "DepthMM": PDU_D,
                "HeightMM": PDU_H,
                "Facing": facing,
                "FacingAngleDeg": yaw,
                "RatingKVA": 225.0,
                "DedicatedSpaceHeightMM": 1800.0,
                "FrontWorkingClearanceMM": 900.0,
            },
            guid_key=f"pdu:{pdu_tag}",
        )

    # -----------------------------------------------------------------------
    # 4. Perimeter CRAH Units (4 units along south wall, facing NORTH)
    # -----------------------------------------------------------------------
    for tag, sched_tile, x_west, y_south in PERIMETER_CRAHS:
        cx = x_west + PERIM_CRAH_W / 2.0
        cy = y_south + PERIM_CRAH_D / 2.0
        tile = _tile_address(x_west, y_south)
        assert tile == sched_tile, f"{tag} tile {tile} != {sched_tile}"
        _add_element(
            model,
            storey,
            ifc_class="IfcUnitaryEquipment",
            name=tag,
            predefined_type="AIRHANDLER",
            object_type="CRAH",
            representation=_create_box_rep(model, body_ctx, PERIM_CRAH_W, PERIM_CRAH_D, PERIM_CRAH_H),
            matrix=_make_placement_matrix(cx, cy, FFL_Z, 0.0),
            pset_name="Pset_DCM_Cooling",
            pset_props={
                "Tag": tag,
                "UnitType": "Perimeter",
                "Row": "Perimeter",
                "TileAddress": tile,
                "WidthMM": PERIM_CRAH_W,
                "DepthMM": PERIM_CRAH_D,
                "HeightMM": PERIM_CRAH_H,
                "Facing": "NORTH",
                "FacingAngleDeg": 0.0,
                "CoolingCapacityKW": 100.0,
                "AirflowM3H": 20000.0,
                "CHWBranchSize": "DN100",
                "FrontServiceClearanceMM": 1200.0,
            },
            guid_key=f"crah:{tag}",
        )

    # -----------------------------------------------------------------------
    # 5. Cold-Aisle Containment (4 Roof Panels + 8 End Doors)
    # -----------------------------------------------------------------------
    for aisle_id, aisle_cy in CAC_AISLES:
        for sec_code, x0, x1 in CAC_ROOF_SECTIONS_X:
            tag = f"{aisle_id}-ROOF-{sec_code}"
            length = x1 - x0
            _add_element(
                model,
                storey,
                ifc_class="IfcCovering",
                name=tag,
                predefined_type="CEILING",
                object_type="ContainmentRoof",
                representation=_create_box_rep(model, body_ctx, length, CAC_ROOF_WIDTH, CAC_ROOF_THK),
                matrix=_make_placement_matrix((x0 + x1) / 2.0, aisle_cy, CAC_ROOF_Z_BOT, 0.0),
                pset_name="Pset_DCM_Containment",
                pset_props={
                    "AisleID": aisle_id,
                    "ComponentType": "RoofPanel",
                    "Section": "West" if sec_code == "W" else "East",
                    "LengthMM": length,
                    "WidthMM": CAC_ROOF_WIDTH,
                    "ThicknessMM": CAC_ROOF_THK,
                    "SoffitElevationMM": CAC_ROOF_Z_BOT,
                    "TopElevationMM": CAC_ROOF_Z_BOT + CAC_ROOF_THK,
                },
                guid_key=f"cac_roof:{tag}",
            )

        for door_idx, sec_name, dx0, dx1 in CAC_DOOR_SPANS_X:
            tag = f"{aisle_id}-DOOR-{door_idx}"
            _add_element(
                model,
                storey,
                ifc_class="IfcDoor",
                name=tag,
                predefined_type="DOOR",
                object_type="ContainmentDoor",
                representation=_create_box_rep(model, body_ctx, CAC_DOOR_THK, CAC_DOOR_WIDTH, CAC_DOOR_H),
                matrix=_make_placement_matrix((dx0 + dx1) / 2.0, aisle_cy, FFL_Z, 0.0),
                pset_name="Pset_DCM_Containment",
                pset_props={
                    "AisleID": aisle_id,
                    "ComponentType": "EndDoor",
                    "Section": sec_name,
                    "ThicknessMM": CAC_DOOR_THK,
                    "WidthMM": CAC_DOOR_WIDTH,
                    "HeightMM": CAC_DOOR_H,
                    "TopElevationMM": CAC_DOOR_H,
                },
                guid_key=f"cac_door:{tag}",
            )

    # -----------------------------------------------------------------------
    # 6. Sprinkler Heads (63 Ceiling + 16 In-Aisle = 79 Heads)
    # -----------------------------------------------------------------------
    ceil_h = SOFFIT_Z - CEIL_SPK_DEFLECTOR_Z  # 25.4 mm
    for idx, (hx, hy) in enumerate(_build_ceiling_sprinkler_coords(), start=1):
        tag = f"SPK-C{idx:02d}"
        _add_element(
            model,
            storey,
            ifc_class="IfcFireSuppressionTerminal",
            name=tag,
            predefined_type="SPRINKLER",
            object_type="Sprinkler",
            representation=_create_cylinder_rep(model, body_ctx, SPK_RADIUS, ceil_h),
            matrix=_make_placement_matrix(hx, hy, CEIL_SPK_DEFLECTOR_Z, 0.0),
            pset_name="Pset_DCM_FireProtection",
            pset_props={
                "Tag": tag,
                "MountType": "Ceiling",
                "DeflectorElevationMM": CEIL_SPK_DEFLECTOR_Z,
                "StandoffBelowDeflectorMM": 460.0,
                "NFPA13ObstructionZoneMM": 450.0,
                "NominalSpacingMM": 3000.0,
                "CenterXMM": hx,
                "CenterYMM": hy,
            },
            guid_key=f"spk_c:{tag}",
        )

    inaisle_h = CAC_ROOF_Z_BOT - INAISLE_SPK_DEFLECTOR_Z  # 110.0 mm
    inaisle_idx = 0
    for aisle_id, aisle_cy in CAC_AISLES:
        for sec_name, xs in (("West", INAISLE_SPK_XS_W), ("East", INAISLE_SPK_XS_E)):
            for hx in xs:
                inaisle_idx += 1
                tag = f"SPK-A{inaisle_idx:02d}"
                _add_element(
                    model,
                    storey,
                    ifc_class="IfcFireSuppressionTerminal",
                    name=tag,
                    predefined_type="SPRINKLER",
                    object_type="Sprinkler",
                    representation=_create_cylinder_rep(model, body_ctx, SPK_RADIUS, inaisle_h),
                    matrix=_make_placement_matrix(hx, aisle_cy, INAISLE_SPK_DEFLECTOR_Z, 0.0),
                    pset_name="Pset_DCM_FireProtection",
                    pset_props={
                        "Tag": tag,
                        "MountType": "InAisle",
                        "AisleID": aisle_id,
                        "Section": sec_name,
                        "DeflectorElevationMM": INAISLE_SPK_DEFLECTOR_Z,
                        "StandoffBelowDeflectorMM": 460.0,
                        "NFPA13ObstructionZoneMM": 450.0,
                        "CenterXMM": hx,
                        "CenterYMM": aisle_cy,
                    },
                    guid_key=f"spk_a:{tag}",
                )

    # -----------------------------------------------------------------------
    # 7. Distribution Systems & Routed MEP Services
    # All segments are straight, axis-aligned, and flush-touching (0.0 mm overlap,
    # 0.0 mm gap) at every bend/tee so zero hard clashes exist anywhere.
    # -----------------------------------------------------------------------
    sys_ct = ifcopenshell.api.run(
        "system.add_system", model, ifc_class="IfcDistributionSystem"
    )
    sys_ct.GlobalId = _det_guid("sys:CT-1")
    sys_ct.Name = "CT-1 Telecom Cable Tray"
    sys_ct.PredefinedType = "DATA"

    sys_bw = ifcopenshell.api.run(
        "system.add_system", model, ifc_class="IfcDistributionSystem"
    )
    sys_bw.GlobalId = _det_guid("sys:BW-1")
    sys_bw.Name = "BW-1 Power Busway"
    sys_bw.PredefinedType = "ELECTRICAL"

    sys_chw = ifcopenshell.api.run(
        "system.add_system", model, ifc_class="IfcDistributionSystem"
    )
    sys_chw.GlobalId = _det_guid("sys:CHW-1")
    sys_chw.Name = "CHW-1 Chilled Water"
    sys_chw.PredefinedType = "CHILLEDWATER"

    # --- 7A. CT-1 Telecom Cable Tray (Overhead: Z in [2700.0, 2827.0] mm) ---
    ct_hw = CT_W / 2.0  # 341.5 mm
    ct_specs = [
        # (tag, axis, x0, x1, y0, y1)
        ("CT-ENTRY", "X", 0.0, TRUNK_X - ct_hw, ENTRY_Y - ct_hw, ENTRY_Y + ct_hw),
        ("CT-TRUNK", "Y", TRUNK_X - ct_hw, TRUNK_X + ct_hw, Y_AISLE_AB - ct_hw, Y_AISLE_EF + ct_hw),
        ("CT-AB",    "X", TRUNK_X + ct_hw, 17100.0, Y_AISLE_AB - ct_hw, Y_AISLE_AB + ct_hw),
        ("CT-CD",    "X", TRUNK_X + ct_hw, 17100.0, Y_AISLE_CD - ct_hw, Y_AISLE_CD + ct_hw),
        ("CT-EF",    "X", TRUNK_X + ct_hw, 16800.0, Y_AISLE_EF - ct_hw, Y_AISLE_EF + ct_hw),
    ]
    ct_els = {}
    for tag, axis, x0, x1, y0, y1 in ct_specs:
        lx, ly = x1 - x0, y1 - y0
        seg_len = lx if axis == "X" else ly
        el = _add_element(
            model,
            storey,
            ifc_class="IfcCableCarrierSegment",
            name=tag,
            predefined_type="CABLETRAYSEGMENT",
            object_type="CableTray",
            representation=_create_box_rep(model, body_ctx, lx, ly, CT_H),
            matrix=_make_placement_matrix((x0 + x1) / 2.0, (y0 + y1) / 2.0, CT_Z_BOT, 0.0),
            pset_name="Pset_DCM_Service",
            pset_props={
                "ServiceCode": "CT-1",
                "Discipline": "Telecom",
                "RoutingZone": "Overhead",
                "WidthMM": CT_W,
                "HeightMM": CT_H,
                "NominalTrayWidthMM": 610.0,
                "BottomElevationMM": CT_Z_BOT,
                "TopElevationMM": CT_Z_BOT + CT_H,
                "MinPowerSeparationMM": 300.0,
                "SegmentAxis": axis,
                "LengthMM": seg_len,
            },
            guid_key=f"ct:{tag}",
        )
        ct_els[tag] = el
    ifcopenshell.api.run("system.assign_system", model, products=list(ct_els.values()), system=sys_ct)
    for b_tag in ("CT-ENTRY", "CT-AB", "CT-CD", "CT-EF"):
        _connect_segments(model, ct_els["CT-TRUNK"], ct_els[b_tag], f"CT-TRUNK-{b_tag}")

    # --- 7B. BW-1 Power Busway (Under-floor plenum: Z in [-250.0, -103.0] mm) ---
    bw_hw = BW_W / 2.0  # 64.0 mm
    bw_specs = [
        ("BW-ENTRY", "X", 0.0, TRUNK_X - bw_hw, ENTRY_Y - bw_hw, ENTRY_Y + bw_hw),
        ("BW-TRUNK", "Y", TRUNK_X - bw_hw, TRUNK_X + bw_hw, Y_AISLE_AB - bw_hw, Y_AISLE_EF + bw_hw),
        ("BW-AB",    "X", TRUNK_X + bw_hw, 17100.0, Y_AISLE_AB - bw_hw, Y_AISLE_AB + bw_hw),
        ("BW-CD",    "X", TRUNK_X + bw_hw, 17100.0, Y_AISLE_CD - bw_hw, Y_AISLE_CD + bw_hw),
        ("BW-EF",    "X", TRUNK_X + bw_hw, 16800.0, Y_AISLE_EF - bw_hw, Y_AISLE_EF + bw_hw),
    ]
    bw_els = {}
    for tag, axis, x0, x1, y0, y1 in bw_specs:
        lx, ly = x1 - x0, y1 - y0
        seg_len = lx if axis == "X" else ly
        el = _add_element(
            model,
            storey,
            ifc_class="IfcCableSegment",
            name=tag,
            predefined_type="BUSBARSEGMENT",
            object_type="Busway",
            representation=_create_box_rep(model, body_ctx, lx, ly, BW_H),
            matrix=_make_placement_matrix((x0 + x1) / 2.0, (y0 + y1) / 2.0, BW_Z_BOT, 0.0),
            pset_name="Pset_DCM_Service",
            pset_props={
                "ServiceCode": "BW-1",
                "Discipline": "Power",
                "RoutingZone": "UnderFloorPlenum",
                "WidthMM": BW_W,
                "HeightMM": BW_H,
                "BottomElevationMM": BW_Z_BOT,
                "TopElevationMM": BW_Z_BOT + BW_H,
                "MaxSupportSpacingMM": 1500.0,
                "MinTelecomSeparationMM": 300.0,
                "SegmentAxis": axis,
                "LengthMM": seg_len,
            },
            guid_key=f"bw:{tag}",
        )
        bw_els[tag] = el
    ifcopenshell.api.run("system.assign_system", model, products=list(bw_els.values()), system=sys_bw)
    for b_tag in ("BW-ENTRY", "BW-AB", "BW-CD", "BW-EF"):
        _connect_segments(model, bw_els["BW-TRUNK"], bw_els[b_tag], f"BW-TRUNK-{b_tag}")

    # --- 7C. CHW-1 Chilled-Water Pipe (Under-floor plenum: Z in [-550.0, -381.7] mm) ---
    r = CHW_RADIUS  # 84.15 mm (coordinated jacketed OD = 168.3 mm)
    chw_specs = [
        # (tag, axis, start_x, start_y, length)
        ("CHW-ENTRY", "X", 0.0,         ENTRY_Y,                TRUNK_X - r),
        ("CHW-TRUNK", "Y", TRUNK_X,     Y_SOUTH_PERIM - r,      (Y_AISLE_EF + r) - (Y_SOUTH_PERIM - r)),
        ("CHW-PERIM", "X", TRUNK_X + r, Y_SOUTH_PERIM,          25200.0 - (TRUNK_X + r)),
        ("CHW-AB",    "X", TRUNK_X + r, Y_AISLE_AB,             17100.0 - (TRUNK_X + r)),
        ("CHW-CD",    "X", TRUNK_X + r, Y_AISLE_CD,             17100.0 - (TRUNK_X + r)),
        ("CHW-EF",    "X", TRUNK_X + r, Y_AISLE_EF,             17500.0 - (TRUNK_X + r)),
    ]
    chw_els = {}
    for tag, axis, sx, sy, seg_len in chw_specs:
        el = _add_element(
            model,
            storey,
            ifc_class="IfcPipeSegment",
            name=tag,
            predefined_type="RIGIDSEGMENT",
            object_type="ChilledWaterPipe",
            representation=_create_cylinder_rep(model, body_ctx, CHW_RADIUS, seg_len),
            matrix=_make_axis_extrusion_matrix(axis, sx, sy, CHW_Z_CTR),
            pset_name="Pset_DCM_Service",
            pset_props={
                "ServiceCode": "CHW-1",
                "Discipline": "ChilledWater",
                "RoutingZone": "UnderFloorPlenum",
                "NominalDiameter": "DN100",
                "BareODMM": CHW_BARE_OD,
                "InsulationThicknessMM": CHW_INSUL_THK,
                "CoordinatedJacketODMM": CHW_JACKET_OD,
                "CenterElevationMM": CHW_Z_CTR,
                "BottomElevationMM": CHW_Z_CTR - CHW_RADIUS,
                "TopElevationMM": CHW_Z_CTR + CHW_RADIUS,
                "InRowBranchSize": "DN50",
                "PerimeterBranchSize": "DN100",
                "SegmentAxis": axis,
                "LengthMM": seg_len,
            },
            guid_key=f"chw:{tag}",
        )
        chw_els[tag] = el
    ifcopenshell.api.run("system.assign_system", model, products=list(chw_els.values()), system=sys_chw)
    for b_tag in ("CHW-ENTRY", "CHW-PERIM", "CHW-AB", "CHW-CD", "CHW-EF"):
        _connect_segments(model, chw_els["CHW-TRUNK"], chw_els[b_tag], f"CHW-TRUNK-{b_tag}")

    # Deterministic GlobalIds & sorted member tuples for byte-for-byte reproducibility
    for rel_type in (
        "IfcRelContainedInSpatialStructure",
        "IfcRelDefinesByProperties",
        "IfcRelAssignsToGroup",
    ):
        for idx, rel in enumerate(model.by_type(rel_type)):
            rel.GlobalId = _det_guid(f"rel:{rel_type}:{idx}")
            if hasattr(rel, "RelatedElements") and rel.RelatedElements:
                rel.RelatedElements = tuple(sorted(rel.RelatedElements, key=lambda e: e.id()))
            if hasattr(rel, "RelatedObjects") and rel.RelatedObjects:
                rel.RelatedObjects = tuple(sorted(rel.RelatedObjects, key=lambda e: e.id()))

    for ua in model.by_type("IfcUnitAssignment"):
        ua.Units = tuple(sorted(ua.Units, key=lambda u: u.id()))

    model.header.file_name.name = "model.ifc"
    model.header.file_name.time_stamp = "2026-07-27T00:00:00+00:00"
    return model


def main():
    out_dir = os.path.dirname(os.path.abspath(OUT_PATH))
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    model = build_model()
    model.write(OUT_PATH)


if __name__ == "__main__":
    main()
