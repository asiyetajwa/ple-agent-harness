"""Coordinated IFC4 3D model generator for Data Hall 1 (hall_seed000_d000).

Rebuilds the architectural/equipment background from sheets A-101, A-301, A-601,
A-602, M-101, E-101, and F-101 (Rev 2, 2026-07-27) and routes telecom cable
tray (CT-1), power busway (BW-1), and chilled-water piping (CHW-1) clash-free
and code-compliant.

Usage:
    python3 output/solution.py [out_path.ifc]
"""

import hashlib
import math
import os
import sys
import uuid

import ifcopenshell
import ifcopenshell.api
import ifcopenshell.guid
import numpy as np


# =============================================================================
# Baked-in hall geometry and schedules (all dimensions in millimetres)
# =============================================================================

HALL_LENGTH_X = 27000.0  # 45 tiles x 600 mm (A..Z, AA..AS)
HALL_WIDTH_Y = 21000.0   # 35 tiles x 600 mm (01..35)
TILE_SIZE = 600.0

# Vertical datums (A-301, A-602)
STRUCTURAL_SLAB_TOP_Z = -900.0
ACCESS_FLOOR_THICK = 35.0
ACCESS_FLOOR_BOT_Z = -35.0
FINISHED_FLOOR_Z = 0.0
CEILING_SOFFIT_Z = 3600.0

# Overhead and under-floor routing limits
MIN_HEADROOM_Z = 2600.0
CEILING_DEFLECTOR_Z = 3574.6        # 25.4 mm below +3600 soffit (A-301/F-101)
SPRINKLER_CLEAR_BELOW = 460.0       # NFPA 13 10.2.7.1 -> max top = 3114.6 mm
MAX_OVERHEAD_TOP_Z = CEILING_DEFLECTOR_Z - SPRINKLER_CLEAR_BELOW  # 3114.6 mm
UNDERFLOOR_PANEL_CLEAR = 20.0       # ANSI/TIA-942-B 8.6.2
MAX_UNDERFLOOR_TOP_Z = ACCESS_FLOOR_BOT_Z - UNDERFLOOR_PANEL_CLEAR  # -55.0 mm
INAISLE_DEFLECTOR_Z = 1890.0        # 110 mm below +2000 roof underside

# Structural columns: 600 x 600 mm, Z = 0..3600 mm (A-101, A-301)
COLUMNS = [
    ("COL-A1", "A1", 8400.0, 8400.0),
    ("COL-A2", "A2", 8400.0, 16800.0),
    ("COL-B1", "B1", 16800.0, 8400.0),
    ("COL-B2", "B2", 16800.0, 16800.0),
    ("COL-C1", "C1", 25200.0, 8400.0),
    ("COL-C2", "C2", 25200.0, 16800.0),
]
COLUMN_SIZE = 600.0

# Cabinet & in-row CRAH row definitions (A-101, A-601)
# West half starts at X = 1800 mm (tile D); east half starts at X = 11400 mm (tile T).
# Facing: SOUTH = 0 deg (local -Y front per A-602 Detail 5), NORTH = 180 deg.
ROW_WEST_START_X = 1800.0
ROW_EAST_START_X = 11400.0
ROW_DEPTH = 1200.0
CABINET_HEIGHT = 2000.0

BAY_WIDTHS = {
    "C1": 600.0,
    "N1": 800.0,
    "CU": 600.0,
    "SP": 600.0,
    "G600": 600.0,
}

ROWS_DEF = [
    (
        "A", 3000.0, "SOUTH",
        [("C1", 4), ("CU", 1), ("C1", 3), ("N1", 1), ("C1", 3), ("CU", 1)],
        [("C1", 6), ("SP", 1), ("CU", 1), ("C1", 5)],
    ),
    (
        "B", 6000.0, "NORTH",
        [("C1", 4), ("CU", 1), ("C1", 5), ("N1", 2), ("CU", 1)],
        [("C1", 7), ("SP", 1), ("CU", 1), ("C1", 5)],
    ),
    (
        "C", 8400.0, "SOUTH",
        [("C1", 3), ("CU", 1), ("C1", 6), ("G600", 2), ("CU", 1)],
        [("N1", 1), ("C1", 4), ("CU", 1), ("SP", 1), ("C1", 1), ("G600", 2), ("C1", 3)],
    ),
    (
        "D", 11400.0, "NORTH",
        [("C1", 4), ("CU", 1), ("C1", 3), ("N1", 2), ("C1", 2), ("CU", 1)],
        [("C1", 7), ("SP", 1), ("CU", 1), ("C1", 5)],
    ),
    (
        "E", 13800.0, "SOUTH",
        [("C1", 4), ("CU", 1), ("C1", 5), ("N1", 1), ("C1", 1), ("CU", 1)],
        [("C1", 6), ("SP", 1), ("CU", 1), ("C1", 5)],
    ),
    (
        "F", 16800.0, "NORTH",
        [("C1", 4), ("CU", 1), ("C1", 5), ("G600", 2), ("CU", 1)],
        [("N1", 2), ("C1", 5), ("SP", 1), ("G600", 1), ("CU", 1), ("C1", 4)],
    ),
]

# Perimeter CRAHs against south wall facing NORTH (A-101, A-601, M-101)
# Plan 1200 x 900 mm, Height 2000 mm, SW corners at B01, P01, AC01, AQ01
PERIMETER_CRAHS = [
    ("CRAH-01", "B01", 600.0, 0.0),
    ("CRAH-02", "P01", 9000.0, 0.0),
    ("CRAH-03", "AC01", 16800.0, 0.0),
    ("CRAH-04", "AQ01", 25200.0, 0.0),
]
PERIMETER_CRAH_W = 1200.0
PERIMETER_CRAH_D = 900.0
PERIMETER_CRAH_H = 2000.0

# Power Distribution Units (A-101, A-601, E-101)
# Plan 762 x 813 mm, Height 1959 mm; west face = row_end_x + 1800 mm;
# front face flush with served row's front face.
PDU_W = 762.0
PDU_D = 813.0
PDU_H = 1959.0
PDUS = [
    # (name, row, tile, x_sw, y_sw, facing)
    ("PDU-01", "A", "AJ05", 21000.0, 2400.0, "SOUTH"),
    ("PDU-02", "B", "AK10", 21600.0, 6600.0 - PDU_D, "NORTH"),
    ("PDU-03", "C", "AJ14", 21200.0, 7800.0, "SOUTH"),
    ("PDU-04", "D", "AK19", 21600.0, 12000.0 - PDU_D, "NORTH"),
    ("PDU-05", "E", "AJ23", 21000.0, 13200.0, "SOUTH"),
    ("PDU-06", "F", "AK28", 22000.0, 17400.0 - PDU_D, "NORTH"),
]

# Cold-Aisle Containment (A-101, A-301 Detail 3, A-602)
# 2 roof panels per aisle (W: 1800..10200, E: 11400..19800), width 1400 mm,
# Z = 2000.0..2055.5 mm; 4 end doors per aisle (60 mm thick x 1400 mm wide x 2055.5 mm high)
# positioned immediately outside panel ends so zero overlap with roofs or cabinets.
CAC_AISLES = [
    ("CAC-BC", 7200.0),
    ("CAC-DE", 12600.0),
]
CAC_SECTIONS = [
    ("W", 1800.0, 10200.0),
    ("E", 11400.0, 19800.0),
]
CAC_ROOF_W = 1400.0
CAC_ROOF_Z0 = 2000.0
CAC_ROOF_THICK = 55.5
CAC_DOOR_THICK = 60.0
CAC_DOOR_W = 1400.0
CAC_DOOR_H = 2055.5

# Sprinkler heads (F-101, A-301 Detail 1 & Detail 3)
SPRINKLER_RADIUS = 25.0  # 50 mm diameter head envelope
# Ceiling grid: 9 x 7 at 3000 mm centres, 1500 mm from walls;
# grid points colliding with column corners (B2 at 16500,16500 and C2 at 25500,16500)
# are offset clear of column faces per F-101 Plan & Note 6.
CEILING_SPRINKLER_XS = [1500.0 + 3000.0 * i for i in range(9)]
CEILING_SPRINKLER_YS = [1500.0 + 3000.0 * j for j in range(7)]
CEILING_SPRINKLER_OFFSETS = {
    (16500.0, 16500.0): (16440.0, 16500.0),  # clear west of COL-B2 (X>=16500)
    (25500.0, 16500.0): (25500.0, 16425.0),  # clear south of COL-C2 (Y>=16500)
}
# In-aisle sprinklers: 4 per 8400 mm roof panel (inset 500 mm from ends, spacing 2466.67 mm)
INAISLE_SPRINKLER_XS = [
    2300.0, 4766.7, 7233.3, 9700.0,
    11900.0, 14366.7, 16833.3, 19300.0,
]

# MEP Service section sizes (A-602, M-101 Note 4, E-101)
BW_W = 128.0
BW_H = 147.0
CT_W = 683.0
CT_H = 127.0
CHW_BARE_OD = 114.3
CHW_INSUL_THICK = 25.4
CHW_COORD_OD = 168.3          # ASTM C585 jacketed OD per M-101 Note 4
CHW_RADIUS = CHW_COORD_OD / 2.0  # 84.15 mm

# MEP Routing tiers & axes (zero clash, 0 mm joint overlap, face-to-face contact)
# Entry for all three services: West wall X = 0, Y = 9900 (Tile A17, M-101/E-101)
ENTRY_Y = 9900.0
TRUNK_X = 1350.0              # Inside West Service Strip [0, 1800]
HEADER_Y_SOUTH = 4500.0       # Center of Hot Aisle A-B (1500 mm to A & B centrelines)
HEADER_Y_MID = 9900.0         # Center of Hot Aisle C-D (1500 mm to C & D centrelines)
HEADER_Y_NORTH = 15300.0      # Center of Hot Aisle E-F (1500 mm to E & F centrelines)

BW_Z0 = 2750.0                # Overhead zone: Z in [2750.0, 2897.0]
CT_Z0 = -300.0                # Under-floor plenum: Z in [-300.0, -173.0]
CHW_ZC = -550.0               # Under-floor plenum: Z in [-634.15, -465.85]


# =============================================================================
# Helper functions
# =============================================================================

def det_guid(key: str) -> str:
    """Deterministic IFC4 GlobalId derived from a unique string key."""
    digest = hashlib.md5(f"dc_model:hall_seed000_d000:{key}".encode("utf-8")).digest()
    return ifcopenshell.guid.compress(uuid.UUID(bytes=digest).hex)


def tile_address(x_mm: float, y_mm: float) -> str:
    """Return 600 mm floor tile address (A..Z, AA..AS; 01..35) for SW corner."""
    col_idx = int(math.floor(x_mm / TILE_SIZE))
    row_idx = int(math.floor(y_mm / TILE_SIZE)) + 1
    if col_idx < 26:
        col_str = chr(ord("A") + col_idx)
    else:
        rem = col_idx - 26
        col_str = chr(ord("A") + rem // 26) + chr(ord("A") + rem % 26)
    return f"{col_str}{row_idx:02d}"


def make_placement_matrix(x_mm: float, y_mm: float, z_mm: float, rot_z_deg: float = 0.0) -> np.ndarray:
    """Build 4x4 placement matrix with translation in METRES (ifcopenshell API convention)."""
    rad = math.radians(rot_z_deg)
    c, s = math.cos(rad), math.sin(rad)
    mat = np.array(
        [
            [c, -s, 0.0, x_mm / 1000.0],
            [s, c, 0.0, y_mm / 1000.0],
            [0.0, 0.0, 1.0, z_mm / 1000.0],
            [0.0, 0.0, 0.0, 1.0],
        ],
        dtype=float,
    )
    return mat


def make_rect_solid(f, body_ctx, w_mm: float, d_mm: float, h_mm: float):
    """Create a centered rectangular IfcExtrudedAreaSolid using 2D profile points only."""
    p2d = f.createIfcAxis2Placement2D(f.createIfcCartesianPoint((0.0, 0.0)))
    prof = f.createIfcRectangleProfileDef("AREA", None, p2d, float(w_mm), float(d_mm))
    pos = f.createIfcAxis2Placement3D(f.createIfcCartesianPoint((0.0, 0.0, 0.0)))
    extr_dir = f.createIfcDirection((0.0, 0.0, 1.0))
    solid = f.createIfcExtrudedAreaSolid(prof, pos, extr_dir, float(h_mm))
    rep = f.createIfcShapeRepresentation(body_ctx, "Body", "SweptSolid", [solid])
    return f.createIfcProductDefinitionShape(None, None, [rep])


def make_cyl_solid(f, body_ctx, radius_mm: float, length_mm: float):
    """Create a circular cylinder IfcExtrudedAreaSolid along local +Z using 2D profile only."""
    p2d = f.createIfcAxis2Placement2D(f.createIfcCartesianPoint((0.0, 0.0)))
    prof = f.createIfcCircleProfileDef("AREA", None, p2d, float(radius_mm))
    pos = f.createIfcAxis2Placement3D(f.createIfcCartesianPoint((0.0, 0.0, 0.0)))
    extr_dir = f.createIfcDirection((0.0, 0.0, 1.0))
    solid = f.createIfcExtrudedAreaSolid(prof, pos, extr_dir, float(length_mm))
    rep = f.createIfcShapeRepresentation(body_ctx, "Body", "SweptSolid", [solid])
    return f.createIfcProductDefinitionShape(None, None, [rep])


def set_pset(f, element, pset_name: str, props: dict):
    """Attach a deterministic Pset_DCM_* property set to an element."""
    pset = ifcopenshell.api.run("pset.add_pset", f, product=element, name=pset_name)
    pset.GlobalId = det_guid(f"pset:{element.Name}:{pset_name}")
    ifcopenshell.api.run("pset.edit_pset", f, pset=pset, properties=props)
    for rel in element.IsDefinedBy:
        if rel.is_a("IfcRelDefinesByProperties") and rel.RelatingPropertyDefinition == pset:
            rel.GlobalId = det_guid(f"relpset:{element.Name}:{pset_name}")


def add_element(
    f,
    storey,
    body_ctx,
    ifc_class: str,
    predefined_type: str,
    object_type: str,
    name: str,
    shape_rep,
    matrix: np.ndarray,
    pset_name: str = None,
    pset_props: dict = None,
    extra_attrs: dict = None,
):
    """Create, place, contain, and annotate one IFC4 product."""
    el = ifcopenshell.api.run(
        "root.create_entity",
        f,
        ifc_class=ifc_class,
        name=name,
        predefined_type=predefined_type,
    )
    el.GlobalId = det_guid(f"el:{ifc_class}:{name}")
    el.ObjectType = object_type
    el.Representation = shape_rep
    if extra_attrs:
        for k, v in extra_attrs.items():
            setattr(el, k, v)
    ifcopenshell.api.run("spatial.assign_container", f, products=[el], relating_structure=storey)
    ifcopenshell.api.run("geometry.edit_object_placement", f, product=el, matrix=matrix)
    if pset_name and pset_props:
        set_pset(f, el, pset_name, pset_props)
    return el


def add_rect_segment(
    f,
    storey,
    body_ctx,
    ifc_class: str,
    predefined_type: str,
    object_type: str,
    name: str,
    x0: float,
    x1: float,
    y0: float,
    y1: float,
    z0: float,
    z1: float,
    pset_props: dict,
):
    """Create an axis-aligned rectangular MEP segment from exact world bounds [x0,x1]x[y0,y1]x[z0,z1]."""
    wx = x1 - x0
    dy = y1 - y0
    hz = z1 - z0
    cx = 0.5 * (x0 + x1)
    cy = 0.5 * (y0 + y1)
    shape = make_rect_solid(f, body_ctx, wx, dy, hz)
    mat = make_placement_matrix(cx, cy, z0, 0.0)
    return add_element(
        f,
        storey,
        body_ctx,
        ifc_class,
        predefined_type,
        object_type,
        name,
        shape,
        mat,
        "Pset_DCM_Service",
        pset_props,
    )


def add_pipe_segment(
    f,
    storey,
    body_ctx,
    name: str,
    axis: str,
    start_xyz: tuple,
    length_mm: float,
    radius_mm: float,
    pset_props: dict,
):
    """Create an axis-aligned circular IfcPipeSegment along global +X, +Y, or +Z."""
    x0, y0, z0 = start_xyz
    shape = make_cyl_solid(f, body_ctx, radius_mm, length_mm)
    if axis == "X":
        # Local +Z -> World +X, Local +X -> World -Z, Local +Y -> World +Y (det = +1)
        mat = np.array(
            [
                [0.0, 0.0, 1.0, x0 / 1000.0],
                [0.0, 1.0, 0.0, y0 / 1000.0],
                [-1.0, 0.0, 0.0, z0 / 1000.0],
                [0.0, 0.0, 0.0, 1.0],
            ],
            dtype=float,
        )
    elif axis == "Y":
        # Local +Z -> World +Y, Local +X -> World +X, Local +Y -> World -Z (det = +1)
        mat = np.array(
            [
                [1.0, 0.0, 0.0, x0 / 1000.0],
                [0.0, 0.0, 1.0, y0 / 1000.0],
                [0.0, -1.0, 0.0, z0 / 1000.0],
                [0.0, 0.0, 0.0, 1.0],
            ],
            dtype=float,
        )
    elif axis == "Z":
        mat = make_placement_matrix(x0, y0, z0, 0.0)
    else:
        raise ValueError(f"Unsupported pipe axis: {axis}")

    return add_element(
        f,
        storey,
        body_ctx,
        "IfcPipeSegment",
        "RIGIDSEGMENT",
        "CHWPipe",
        name,
        shape,
        mat,
        "Pset_DCM_Service",
        pset_props,
    )


# =============================================================================
# Model construction
# =============================================================================

def build_model() -> ifcopenshell.file:
    f = ifcopenshell.api.run("project.create_file", version="IFC4")

    # Deterministic STEP header metadata
    f.header.file_name.name = "model.ifc"
    f.header.file_name.time_stamp = "2026-07-27T00:00:00"
    f.header.file_name.author = ("MEP Coordinator",)
    f.header.file_name.organization = ("Meridian Data Center Phase 1",)
    f.header.file_description.description = ("Data Hall 1 Coordinated IFC4 MEP Model",)

    # Spatial structure: IfcProject -> IfcSite -> IfcBuilding -> IfcBuildingStorey
    project = ifcopenshell.api.run(
        "root.create_entity", f, ifc_class="IfcProject", name="MDC-2026-014 Data Hall 1"
    )
    project.GlobalId = det_guid("project")

    ifcopenshell.api.run("unit.assign_unit", f, length={"is_metric": True, "raw": "MILLIMETRE"})

    model_ctx = ifcopenshell.api.run("context.add_context", f, context_type="Model")
    body_ctx = ifcopenshell.api.run(
        "context.add_context",
        f,
        context_type="Model",
        context_identifier="Body",
        target_view="MODEL_VIEW",
        parent=model_ctx,
    )

    site = ifcopenshell.api.run("root.create_entity", f, ifc_class="IfcSite", name="Meridian Campus")
    site.GlobalId = det_guid("site")
    building = ifcopenshell.api.run(
        "root.create_entity", f, ifc_class="IfcBuilding", name="Phase 1 Building"
    )
    building.GlobalId = det_guid("building")
    storey = ifcopenshell.api.run(
        "root.create_entity", f, ifc_class="IfcBuildingStorey", name="Data Hall 1"
    )
    storey.GlobalId = det_guid("storey")
    storey.Elevation = 0.0

    ifcopenshell.api.run("aggregate.assign_object", f, products=[site], relating_object=project)
    ifcopenshell.api.run("aggregate.assign_object", f, products=[building], relating_object=site)
    ifcopenshell.api.run("aggregate.assign_object", f, products=[storey], relating_object=building)

    # Explicit identity spatial placements (Site -> Building -> Storey)
    ident = np.eye(4, dtype=float)
    ifcopenshell.api.run("geometry.edit_object_placement", f, product=site, matrix=ident)
    ifcopenshell.api.run("geometry.edit_object_placement", f, product=building, matrix=ident)
    ifcopenshell.api.run("geometry.edit_object_placement", f, product=storey, matrix=ident)

    # Set deterministic GlobalIds on spatial relationships and owner history
    for i, rel in enumerate(f.by_type("IfcRelAggregates")):
        rel.GlobalId = det_guid(f"relagg:{i}")
    for oh in f.by_type("IfcOwnerHistory"):
        oh.CreationDate = 1785110400  # 2026-07-27T00:00:00Z

    # -------------------------------------------------------------------------
    # 1. Access Floor (35 mm panel, Z = -35..0 mm, 27000 x 21000 mm)
    # -------------------------------------------------------------------------
    add_element(
        f,
        storey,
        body_ctx,
        "IfcSlab",
        "FLOOR",
        "AccessFloor",
        "AccessFloor",
        make_rect_solid(f, body_ctx, HALL_LENGTH_X, HALL_WIDTH_Y, ACCESS_FLOOR_THICK),
        make_placement_matrix(HALL_LENGTH_X / 2.0, HALL_WIDTH_Y / 2.0, ACCESS_FLOOR_BOT_Z, 0.0),
        "Pset_DCM_AccessFloor",
        {
            "Length_mm": HALL_LENGTH_X,
            "Width_mm": HALL_WIDTH_Y,
            "PanelThickness_mm": ACCESS_FLOOR_THICK,
            "FinishedFloorElevation_mm": FINISHED_FLOOR_Z,
            "PlenumDepth_mm": abs(STRUCTURAL_SLAB_TOP_Z),
            "TileModule_mm": TILE_SIZE,
        },
    )

    # -------------------------------------------------------------------------
    # 2. Structural Columns (6 x 600x600 mm, full clear height Z = 0..3600 mm)
    # -------------------------------------------------------------------------
    for col_name, grid_ref, cx, cy in COLUMNS:
        add_element(
            f,
            storey,
            body_ctx,
            "IfcColumn",
            "COLUMN",
            "StructuralColumn",
            col_name,
            make_rect_solid(f, body_ctx, COLUMN_SIZE, COLUMN_SIZE, CEILING_SOFFIT_Z),
            make_placement_matrix(cx, cy, FINISHED_FLOOR_Z, 0.0),
            "Pset_DCM_Column",
            {
                "GridLocation": grid_ref,
                "Width_mm": COLUMN_SIZE,
                "Depth_mm": COLUMN_SIZE,
                "Height_mm": CEILING_SOFFIT_Z,
            },
        )

    # -------------------------------------------------------------------------
    # 3. Cabinets (128: 119 C1 + 9 N1) & In-Row CRAHs (18) across Rows A-F
    # -------------------------------------------------------------------------
    for row_id, yc, facing, west_seq, east_seq in ROWS_DEF:
        rot_deg = 0.0 if facing == "SOUTH" else 180.0
        y_sw = yc - ROW_DEPTH / 2.0
        rack_idx = 0
        cu_idx = 0

        for start_x, seq in ((ROW_WEST_START_X, west_seq), (ROW_EAST_START_X, east_seq)):
            x = start_x
            for code, count in seq:
                w = BAY_WIDTHS[code]
                for _ in range(count):
                    cx = x + w / 2.0
                    taddr = tile_address(x, y_sw)
                    if code in ("C1", "N1"):
                        rack_idx += 1
                        rname = f"RACK-{row_id}{rack_idx:02d}"
                        add_element(
                            f,
                            storey,
                            body_ctx,
                            "IfcFurniture",
                            "USERDEFINED",
                            "Rack",
                            rname,
                            make_rect_solid(f, body_ctx, w, ROW_DEPTH, CABINET_HEIGHT),
                            make_placement_matrix(cx, yc, FINISHED_FLOOR_Z, rot_deg),
                            "Pset_DCM_Rack",
                            {
                                "Row": row_id,
                                "TypeCode": code,
                                "Width_mm": w,
                                "Depth_mm": ROW_DEPTH,
                                "Height_mm": CABINET_HEIGHT,
                                "Power_kW": 8.0,
                                "Weight_kg": 1363.0,
                                "Facing": facing,
                                "TileAddress": taddr,
                            },
                        )
                    elif code == "CU":
                        cu_idx += 1
                        cname = f"CRAH-{row_id}{cu_idx:02d}"
                        add_element(
                            f,
                            storey,
                            body_ctx,
                            "IfcUnitaryEquipment",
                            "AIRHANDLER",
                            "CRAH",
                            cname,
                            make_rect_solid(f, body_ctx, w, ROW_DEPTH, CABINET_HEIGHT),
                            make_placement_matrix(cx, yc, FINISHED_FLOOR_Z, rot_deg),
                            "Pset_DCM_CRAH",
                            {
                                "Subtype": "InRow",
                                "Row": row_id,
                                "Width_mm": w,
                                "Depth_mm": ROW_DEPTH,
                                "Height_mm": CABINET_HEIGHT,
                                "Capacity_kW": 50.0,
                                "Airflow_m3h": 9000.0,
                                "Facing": facing,
                                "TileAddress": taddr,
                                "ConnectionSize": "DN50",
                            },
                        )
                    x += w

    # -------------------------------------------------------------------------
    # 4. Perimeter CRAHs (4 units along south wall facing NORTH)
    # -------------------------------------------------------------------------
    for cname, taddr, x_sw, y_sw in PERIMETER_CRAHS:
        cx = x_sw + PERIMETER_CRAH_W / 2.0
        cy = y_sw + PERIMETER_CRAH_D / 2.0
        add_element(
            f,
            storey,
            body_ctx,
            "IfcUnitaryEquipment",
            "AIRHANDLER",
            "CRAH",
            cname,
            make_rect_solid(f, body_ctx, PERIMETER_CRAH_W, PERIMETER_CRAH_D, PERIMETER_CRAH_H),
            make_placement_matrix(cx, cy, FINISHED_FLOOR_Z, 180.0),
            "Pset_DCM_CRAH",
            {
                "Subtype": "Perimeter",
                "Width_mm": PERIMETER_CRAH_W,
                "Depth_mm": PERIMETER_CRAH_D,
                "Height_mm": PERIMETER_CRAH_H,
                "Capacity_kW": 100.0,
                "Airflow_m3h": 20000.0,
                "Facing": "NORTH",
                "TileAddress": taddr,
                "ConnectionSize": "DN100",
            },
        )

    # -------------------------------------------------------------------------
    # 5. Power Distribution Units (6 units, front flush with served row)
    # -------------------------------------------------------------------------
    for pname, row_id, taddr, x_sw, y_sw, facing in PDUS:
        rot_deg = 0.0 if facing == "SOUTH" else 180.0
        cx = x_sw + PDU_W / 2.0
        cy = y_sw + PDU_D / 2.0
        add_element(
            f,
            storey,
            body_ctx,
            "IfcElectricDistributionBoard",
            "DISTRIBUTIONBOARD",
            "PDU",
            pname,
            make_rect_solid(f, body_ctx, PDU_W, PDU_D, PDU_H),
            make_placement_matrix(cx, cy, FINISHED_FLOOR_Z, rot_deg),
            "Pset_DCM_PDU",
            {
                "ServesRow": row_id,
                "Width_mm": PDU_W,
                "Depth_mm": PDU_D,
                "Height_mm": PDU_H,
                "Rating_kVA": 225.0,
                "Facing": facing,
                "WorkingSpaceFront_mm": 900.0,
                "DedicatedSpaceAbove_mm": 1800.0,
                "TileAddress": taddr,
            },
        )

    # -------------------------------------------------------------------------
    # 6. Cold-Aisle Containment (4 roof panels + 8 end doors)
    # -------------------------------------------------------------------------
    for aisle_name, ay in CAC_AISLES:
        for sec_id, x0, x1 in CAC_SECTIONS:
            length = x1 - x0
            cx = 0.5 * (x0 + x1)
            add_element(
                f,
                storey,
                body_ctx,
                "IfcCovering",
                "CEILING",
                "ContainmentRoof",
                f"{aisle_name}-{sec_id}-Roof",
                make_rect_solid(f, body_ctx, length, CAC_ROOF_W, CAC_ROOF_THICK),
                make_placement_matrix(cx, ay, CAC_ROOF_Z0, 0.0),
                "Pset_DCM_Containment",
                {
                    "Aisle": aisle_name,
                    "Section": sec_id,
                    "Component": "RoofPanel",
                    "Length_mm": length,
                    "Width_mm": CAC_ROOF_W,
                    "Thickness_mm": CAC_ROOF_THICK,
                    "UndersideElevation_mm": CAC_ROOF_Z0,
                    "TopElevation_mm": CAC_ROOF_Z0 + CAC_ROOF_THICK,
                },
            )
            # West and East end doors positioned immediately outside roof panel ends
            for end_id, door_cx in (("W", x0 - CAC_DOOR_THICK / 2.0), ("E", x1 + CAC_DOOR_THICK / 2.0)):
                add_element(
                    f,
                    storey,
                    body_ctx,
                    "IfcDoor",
                    "DOOR",
                    "ContainmentDoor",
                    f"{aisle_name}-{sec_id}-Door-{end_id}",
                    make_rect_solid(f, body_ctx, CAC_DOOR_THICK, CAC_DOOR_W, CAC_DOOR_H),
                    make_placement_matrix(door_cx, ay, FINISHED_FLOOR_Z, 0.0),
                    "Pset_DCM_Containment",
                    {
                        "Aisle": aisle_name,
                        "Section": sec_id,
                        "End": end_id,
                        "Component": "EndDoor",
                        "Width_mm": CAC_DOOR_W,
                        "Thickness_mm": CAC_DOOR_THICK,
                        "Height_mm": CAC_DOOR_H,
                    },
                    extra_attrs={
                        "OverallHeight": CAC_DOOR_H,
                        "OverallWidth": CAC_DOOR_W,
                    },
                )

    # -------------------------------------------------------------------------
    # 7. Sprinkler Heads (63 ceiling + 16 in-aisle = 79 heads)
    # -------------------------------------------------------------------------
    ceil_h = CEILING_SOFFIT_Z - CEILING_DEFLECTOR_Z  # 25.4 mm
    spr_idx = 0
    for gy in CEILING_SPRINKLER_YS:
        for gx in CEILING_SPRINKLER_XS:
            spr_idx += 1
            sx, sy = CEILING_SPRINKLER_OFFSETS.get((gx, gy), (gx, gy))
            add_element(
                f,
                storey,
                body_ctx,
                "IfcFireSuppressionTerminal",
                "SPRINKLER",
                "CeilingSprinkler",
                f"SPR-C{spr_idx:02d}",
                make_cyl_solid(f, body_ctx, SPRINKLER_RADIUS, ceil_h),
                make_placement_matrix(sx, sy, CEILING_DEFLECTOR_Z, 0.0),
                "Pset_DCM_Sprinkler",
                {
                    "LocationType": "Ceiling",
                    "DeflectorElevation_mm": CEILING_DEFLECTOR_Z,
                    "ClearanceBelow_mm": SPRINKLER_CLEAR_BELOW,
                    "ObstructionZone_mm": 450.0,
                },
            )

    inaisle_h = CAC_ROOF_Z0 - INAISLE_DEFLECTOR_Z  # 110.0 mm
    in_idx = 0
    for aisle_name, ay in CAC_AISLES:
        for sx in INAISLE_SPRINKLER_XS:
            in_idx += 1
            add_element(
                f,
                storey,
                body_ctx,
                "IfcFireSuppressionTerminal",
                "SPRINKLER",
                "InAisleSprinkler",
                f"SPR-IA{in_idx:02d}",
                make_cyl_solid(f, body_ctx, SPRINKLER_RADIUS, inaisle_h),
                make_placement_matrix(sx, ay, INAISLE_DEFLECTOR_Z, 0.0),
                "Pset_DCM_Sprinkler",
                {
                    "LocationType": "InAisle",
                    "Aisle": aisle_name,
                    "DeflectorElevation_mm": INAISLE_DEFLECTOR_Z,
                    "ClearanceBelow_mm": SPRINKLER_CLEAR_BELOW,
                    "ObstructionZone_mm": 450.0,
                },
            )

    # -------------------------------------------------------------------------
    # 8. MEP Service 1: Power Busway (BW-1), Overhead Z = [2750.0, 2897.0]
    #    Section: 128 W x 147 H; 5 straight axis-aligned segments, 0 mm overlap
    # -------------------------------------------------------------------------
    bw_hw = BW_W / 2.0  # 64.0 mm
    bw_z1 = BW_Z0 + BW_H  # 2897.0 mm
    bw_zc = BW_Z0 + BW_H / 2.0
    bw_segments = [
        ("BW-1-01", "Entry",  0.0,            TRUNK_X - bw_hw, ENTRY_Y - bw_hw,        ENTRY_Y + bw_hw),
        ("BW-1-02", "Trunk",  TRUNK_X - bw_hw, TRUNK_X + bw_hw, HEADER_Y_SOUTH - bw_hw, HEADER_Y_NORTH + bw_hw),
        ("BW-1-03", "Branch", TRUNK_X + bw_hw, 17800.0,         HEADER_Y_SOUTH - bw_hw, HEADER_Y_SOUTH + bw_hw),
        ("BW-1-04", "Branch", TRUNK_X + bw_hw, 17800.0,         HEADER_Y_MID - bw_hw,   HEADER_Y_MID + bw_hw),
        ("BW-1-05", "Branch", TRUNK_X + bw_hw, 18400.0,         HEADER_Y_NORTH - bw_hw, HEADER_Y_NORTH + bw_hw),
    ]
    for sname, stype, x0, x1, y0, y1 in bw_segments:
        add_rect_segment(
            f,
            storey,
            body_ctx,
            "IfcCableSegment",
            "BUSBARSEGMENT",
            "Busway",
            sname,
            x0, x1, y0, y1, BW_Z0, bw_z1,
            {
                "Service": "BW-1",
                "Discipline": "Power",
                "SegmentType": stype,
                "Zone": "Overhead",
                "Width_mm": BW_W,
                "Height_mm": BW_H,
                "BottomElevation_mm": BW_Z0,
                "CenterElevation_mm": bw_zc,
                "TopElevation_mm": bw_z1,
                "Rating_A": 400.0,
                "Voltage_V": "415/240",
                "MaxSupportSpacing_mm": 1500.0,
            },
        )

    # -------------------------------------------------------------------------
    # 9. MEP Service 2: Telecom Cable Tray (CT-1), Under-Floor Z = [-300.0, -173.0]
    #    Section: 683 W x 127 H; 5 straight axis-aligned segments, 0 mm overlap
    #    Vertical separation from BW-1 = 2750 - (-173) = 2923 mm >> 300 mm
    # -------------------------------------------------------------------------
    ct_hw = CT_W / 2.0  # 341.5 mm
    ct_z1 = CT_Z0 + CT_H  # -173.0 mm
    ct_zc = CT_Z0 + CT_H / 2.0
    ct_segments = [
        ("CT-1-01", "Entry",  0.0,            TRUNK_X - ct_hw, ENTRY_Y - ct_hw,        ENTRY_Y + ct_hw),
        ("CT-1-02", "Trunk",  TRUNK_X - ct_hw, TRUNK_X + ct_hw, HEADER_Y_SOUTH - ct_hw, HEADER_Y_NORTH + ct_hw),
        ("CT-1-03", "Branch", TRUNK_X + ct_hw, 17800.0,         HEADER_Y_SOUTH - ct_hw, HEADER_Y_SOUTH + ct_hw),
        ("CT-1-04", "Branch", TRUNK_X + ct_hw, 17800.0,         HEADER_Y_MID - ct_hw,   HEADER_Y_MID + ct_hw),
        ("CT-1-05", "Branch", TRUNK_X + ct_hw, 18400.0,         HEADER_Y_NORTH - ct_hw, HEADER_Y_NORTH + ct_hw),
    ]
    for sname, stype, x0, x1, y0, y1 in ct_segments:
        add_rect_segment(
            f,
            storey,
            body_ctx,
            "IfcCableCarrierSegment",
            "CABLELADDERSEGMENT",
            "CableTray",
            sname,
            x0, x1, y0, y1, CT_Z0, ct_z1,
            {
                "Service": "CT-1",
                "Discipline": "Telecom",
                "SegmentType": stype,
                "Zone": "UnderFloor",
                "Width_mm": CT_W,
                "Height_mm": CT_H,
                "BottomElevation_mm": CT_Z0,
                "CenterElevation_mm": ct_zc,
                "TopElevation_mm": ct_z1,
                "MinPowerSeparation_mm": 300.0,
            },
        )

    # -------------------------------------------------------------------------
    # 10. MEP Service 3: Chilled-Water Pipe (CHW-1), Under-Floor Zc = -550.0
    #     DN100 bare OD 114.3 mm, 25.4 mm insulation, ASTM C585 jacket OD 168.3 mm
    #     Z in [-634.15, -465.85]; 165.85 mm clear below CT-1 (-300.0)
    #     8 straight axis-aligned segments, 0 mm overlap, serving all 6 rows & 22 CRAHs
    # -------------------------------------------------------------------------
    r = CHW_RADIUS  # 84.15 mm
    chw_z0 = CHW_ZC - r
    chw_z1 = CHW_ZC + r
    chw_segments = [
        # (name, stype, axis, start_xyz, length_mm)
        ("CHW-1-01", "Entry",  "X", (0.0,           ENTRY_Y,        CHW_ZC), TRUNK_X - r),
        ("CHW-1-02", "Trunk",  "Y", (TRUNK_X,       2250.0,         CHW_ZC), (HEADER_Y_NORTH + r) - 2250.0),
        ("CHW-1-03", "Branch", "X", (TRUNK_X + r,   HEADER_Y_SOUTH, CHW_ZC), (24800.0 + r) - (TRUNK_X + r)),
        ("CHW-1-04", "Branch", "Y", (9600.0,        2250.0,         CHW_ZC), (HEADER_Y_SOUTH - r) - 2250.0),
        ("CHW-1-05", "Branch", "Y", (17400.0,       2250.0,         CHW_ZC), (HEADER_Y_SOUTH - r) - 2250.0),
        ("CHW-1-06", "Branch", "Y", (24800.0,       2250.0,         CHW_ZC), (HEADER_Y_SOUTH - r) - 2250.0),
        ("CHW-1-07", "Branch", "X", (TRUNK_X + r,   HEADER_Y_MID,   CHW_ZC), 17800.0 - (TRUNK_X + r)),
        ("CHW-1-08", "Branch", "X", (TRUNK_X + r,   HEADER_Y_NORTH, CHW_ZC), 18400.0 - (TRUNK_X + r)),
    ]
    for sname, stype, axis, start_xyz, length_mm in chw_segments:
        add_pipe_segment(
            f,
            storey,
            body_ctx,
            sname,
            axis,
            start_xyz,
            length_mm,
            r,
            {
                "Service": "CHW-1",
                "Discipline": "Mechanical",
                "SegmentType": stype,
                "Zone": "UnderFloor",
                "NominalDiameter_mm": 100.0,
                "BareOD_mm": CHW_BARE_OD,
                "InsulationThickness_mm": CHW_INSUL_THICK,
                "InsulatedOD_mm": CHW_COORD_OD,
                "BottomElevation_mm": chw_z0,
                "CenterElevation_mm": CHW_ZC,
                "TopElevation_mm": chw_z1,
            },
        )

    # Deterministic ordering of set-backed attributes and GlobalIds
    for ua in f.by_type("IfcUnitAssignment"):
        ua.Units = tuple(sorted(ua.Units, key=lambda u: u.id()))
    for i, rel in enumerate(f.by_type("IfcRelContainedInSpatialStructure")):
        rel.GlobalId = det_guid(f"relcont:{i}")
        rel.RelatedElements = tuple(sorted(rel.RelatedElements, key=lambda e: e.id()))

    return f


def main():
    default_out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "model.ifc")
    out_path = sys.argv[1] if len(sys.argv) > 1 else default_out
    out_dir = os.path.dirname(os.path.abspath(out_path))
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    model = build_model()
    model.write(out_path)


if __name__ == "__main__":
    main()
