#!/usr/bin/env python3
"""
Coordinated IFC4 Data Hall Model & Under-Floor MEP Routing
Project: MDC-2026-014 — Data Hall 1 (hall_seed005_d100), Rev 2 (2026-07-27)

Self-contained generator using only Python stdlib, numpy, and ifcopenshell==0.8.4.
All dimensions, schedules, elevations, sprinkler coordinates, and service entries
from sheets A-101, A-301, A-601, A-602, E-101, F-101, and M-101 are baked in as
literals (no PNG reads, no network).

Usage:
    python3 output/solution.py [output_ifc_path]
Default output path: output/model.ifc
"""

import json
import math
import os
import sys
import uuid
import numpy as np
import ifcopenshell
import ifcopenshell.api
import ifcopenshell.guid


# =============================================================================
# 1. PROJECT METADATA & BUILDING DATUMS (A-602 GOVERNS VERTICAL DATUMS)
# =============================================================================

PROJECT_ID = "MDC-2026-014"
PROJECT_NAME = "Data Hall 1 (hall_seed005_d100)"
PROJECT_REV = "Rev 2"
ISSUE_DATE = "2026-07-27"
FIXED_TIMESTAMP = "2026-07-27T00:00:00"
GUID_NAMESPACE = uuid.UUID("7f3c9b12-4c8d-5a19-8e20-005d10000014")

# Vertical datums in mm (A-602 General Construction Data & A-301 Section 1)
FFL_Z = 0.0
ACCESS_FLOOR_THICK = 35.0          # Z = -35..0 (A-301 Detail 2 & Note 6)
ACCESS_FLOOR_BOT_Z = -35.0
TRAY_PANEL_CLEAR = 20.0            # ANSI/TIA-942-B 8.6.2 -> Z <= -55
PLENUM_PATHWAY_TOP_Z = -55.0
STRUCT_SLAB_TOP_Z = -600.0         # Top of structural slab (600 mm raised floor)
STRUCT_SLAB_THICK = 200.0          # Subfloor structural slab Z = -800..-600
CEILING_SOFFIT_Z = 3050.0          # Ceiling slab soffit
CEILING_SLAB_THICK = 200.0         # Ceiling slab Z = 3050..3250
MIN_CLEAR_HEIGHT_Z = 2600.0        # Minimum clear headroom (ANSI/TIA-942)
CEIL_SPRINKLER_DEFLECTOR_Z = 3025.0  # 25 mm below +3050 soffit (F-101 Note 2)
AISLE_SPRINKLER_DEFLECTOR_Z = 1890.0 # 110 mm below +2000 CAC-BC soffit (3/A-301 & F-101 Note 2)
SPRINKLER_STANDOFF = 460.0         # NFPA 13 10.2.7.1
WALL_THICK = 200.0

# L-shaped interior room boundary polygon (CCW, mm) — 27,000 x 24,000 minus 8,400 x 8,400 NE cutout
ROOM_POLYGON = [
    (0.0, 0.0),
    (27000.0, 0.0),
    (27000.0, 15600.0),
    (18600.0, 15600.0),
    (18600.0, 24000.0),
    (0.0, 24000.0),
]

# Non-overlapping perimeter wall solids strictly outside ROOM_POLYGON (Z = -600..+3050)
PERIMETER_WALLS = [
    # (name, x0, x1, y0, y1)
    ("WALL-SOUTH", -WALL_THICK, 27000.0 + WALL_THICK, -WALL_THICK, 0.0),
    ("WALL-EAST", 27000.0, 27000.0 + WALL_THICK, 0.0, 15600.0 + WALL_THICK),
    ("WALL-NE-H", 18600.0, 27000.0, 15600.0, 15600.0 + WALL_THICK),
    ("WALL-NE-V", 18600.0, 18600.0 + WALL_THICK, 15600.0 + WALL_THICK, 24000.0 + WALL_THICK),
    ("WALL-NORTH", -WALL_THICK, 18600.0, 24000.0, 24000.0 + WALL_THICK),
    ("WALL-WEST", -WALL_THICK, 0.0, 0.0, 24000.0),
]


# =============================================================================
# 2. ARCHITECTURAL & EQUIPMENT SCHEDULES (A-101, A-601, A-602, F-101)
# =============================================================================

# 8 Structural Concrete Columns (600 x 600 mm, Z = 0..3050, 7200 mm grid offset 150 mm from 600 mm tile grid)
COLUMNS = [
    ("COL-A1", "A-1", 7050.0, 7050.0),
    ("COL-B1", "B-1", 14250.0, 7050.0),
    ("COL-C1", "C-1", 21450.0, 7050.0),
    ("COL-A2", "A-2", 7050.0, 14250.0),
    ("COL-B2", "B-2", 14250.0, 14250.0),
    ("COL-C2", "C-2", 21450.0, 14250.0),
    ("COL-A3", "A-3", 7050.0, 21450.0),
    ("COL-B3", "B-3", 14250.0, 21450.0),
]

# Cabinet & In-Row CRAH Bay Sequences (A-601 Cabinet Schedule & A-101 Note 5)
# West half starts at X = 1800 mm (tile col D); East half re-registers at X = 12600 mm (tile col V)
BAY_WIDTHS = {
    "C1": 600.0,
    "C2": 600.0,
    "N1": 800.0,
    "N2": 800.0,
    "CU": 600.0,
    "SP": 600.0,
    "O600": 600.0,  # Omitted structural clearance bay (2-600)
}

ROW_SPECS = [
    (
        "A", 3000.0, 1200.0, "SOUTH",
        [("C1", 4), ("CU", 1), ("C1", 4), ("N1", 1), ("C1", 4), ("CU", 1)],
        [("C1", 7), ("SP", 1), ("CU", 1), ("C1", 6)],
    ),
    (
        "B", 5935.0, 1070.0, "NORTH",
        [("C2", 4), ("CU", 1), ("C2", 3), ("O600", 2), ("C2", 2), ("N2", 2), ("CU", 1)],
        [("C2", 2), ("O600", 2), ("C2", 3), ("CU", 1), ("SP", 1), ("C2", 5), ("O600", 2)],
    ),
    (
        "C", 8400.0, 1200.0, "SOUTH",
        [("C1", 4), ("CU", 1), ("C1", 3), ("O600", 2), ("C1", 2), ("CU", 1), ("C1", 2)],
        [("N1", 1), ("O600", 2), ("C1", 4), ("SP", 1), ("CU", 1), ("C1", 4), ("O600", 2)],
    ),
    (
        "D", 11335.0, 1070.0, "NORTH",
        [("C2", 5), ("CU", 1), ("C2", 3), ("N2", 2), ("C2", 3), ("CU", 1)],
        [("C2", 8), ("SP", 1), ("CU", 1), ("C2", 6)],
    ),
]

# 4 Perimeter CRAHs along South Gallery (A-601 CRAH Schedule, 1200 x 900 x 2000, NORTH)
PERIMETER_CRAHS = [
    ("CRAH-01", "B01", 600.0, 1800.0, 0.0, 900.0, "NORTH"),
    ("CRAH-02", "P01", 9000.0, 10200.0, 0.0, 900.0, "NORTH"),
    ("CRAH-03", "AC01", 16800.0, 18000.0, 0.0, 900.0, "NORTH"),
    ("CRAH-04", "AQ01", 25200.0, 26400.0, 0.0, 900.0, "NORTH"),
]

# 4 PDUs (A-601 PDU Schedule & A-101 Note 8, 762 x 813 x 1959, front flush with served row front)
PDUS = [
    ("PDU-01", "A", "AN05", 23400.0, 23400.0 + 762.0, 2400.0, 2400.0 + 813.0, "SOUTH"),
    ("PDU-02", "B", "AM10", 22800.0, 22800.0 + 762.0, 6470.0 - 813.0, 6470.0, "NORTH"),
    ("PDU-03", "C", "AL14", 22400.0, 22400.0 + 762.0, 7800.0, 7800.0 + 813.0, "SOUTH"),
    ("PDU-04", "D", "AO19", 24000.0, 24000.0 + 762.0, 11870.0 - 813.0, 11870.0, "NORTH"),
]

# Cold-Aisle Containment CAC-BC (A-602 Containment Schedule & 3/A-301)
# 4 roof panels (width 1530, Y = 6370..7900, Z = 2000..2055.5) split at COL-A1, CA, COL-B1
CAC_ROOF_PANELS = [
    ("CAC-BC-ROOF-01", 1800.0, 6750.0, 6370.0, 7900.0, 2000.0, 2055.5),
    ("CAC-BC-ROOF-02", 7350.0, 11400.0, 6370.0, 7900.0, 2000.0, 2055.5),
    ("CAC-BC-ROOF-03", 12600.0, 13950.0, 6370.0, 7900.0, 2000.0, 2055.5),
    ("CAC-BC-ROOF-04", 14550.0, 21000.0, 6370.0, 7900.0, 2000.0, 2055.5),
]

# 4 end doors (thickness 60, width 1330 across aisle Y = 6470..7800, height 2055.5, Z = 0..2055.5)
CAC_END_DOORS = [
    ("CAC-BC-DOOR-01", 1740.0, 1800.0, 6470.0, 7800.0, 0.0, 2055.5),
    ("CAC-BC-DOOR-02", 11400.0, 11460.0, 6470.0, 7800.0, 0.0, 2055.5),
    ("CAC-BC-DOOR-03", 12540.0, 12600.0, 6470.0, 7800.0, 0.0, 2055.5),
    ("CAC-BC-DOOR-04", 21000.0, 21060.0, 6470.0, 7800.0, 0.0, 2055.5),
]

# 10 In-Aisle Sprinkler Heads under CAC-BC (F-101 & 3/A-301, deflector +1890, roof soffit +2000)
IN_AISLE_SPRINKLERS = [
    (2300.0, 7135.0),
    (4275.0, 7135.0),
    (6250.0, 7135.0),
    (7850.0, 7135.0),
    (10900.0, 7135.0),
    (13275.0, 7135.0),
    (15050.0, 7135.0),
    (16866.67, 7135.0),
    (18683.33, 7135.0),
    (20500.0, 7135.0),
]


def build_ceiling_sprinklers():
    """Return the 94 ceiling sprinkler (x, y) positions per F-101 (2500x2500 grid, 1250 wall inset)."""
    heads = []
    for j in range(10):
        y = 1250.0 + 2500.0 * j
        for i in range(11):
            x = 1250.0 + 2500.0 * i
            if x > 18600.0 and y > 15600.0:
                continue
            sx, sy = x, y
            # Inner NE cutout vertical wall at X = 18600 -> 1250 inset = 17350
            if y > 15600.0 and sx == 16250.0:
                sx = 17350.0
            # Inner NE cutout horizontal wall at Y = 15600 -> 1250 inset = 14350
            # Head at X = 21250 remains at Y = 13750 to clear COL-C2 (21150..21750, 13950..14550)
            if x > 18600.0 and sy == 13750.0 and not (21150.0 <= sx <= 21750.0):
                sy = 14350.0
            heads.append((sx, sy))
    return heads


def tile_address(x_mm, y_mm):
    """Return 600x600 mm floor-tile address (e.g. 'D05', 'AJ05') for SW corner (x_mm, y_mm)."""
    col = int(x_mm // 600.0)
    row = int(y_mm // 600.0) + 1
    if col < 26:
        letters = chr(ord("A") + col)
    else:
        letters = chr(ord("A") + (col // 26) - 1) + chr(ord("A") + (col % 26))
    return f"{letters}{row:02d}"


def expand_rows():
    """Expand A-601 row bay sequences into exact 94 racks and 12 in-row CRAHs."""
    racks = []
    inrow_crahs = []
    for row_id, yc, depth, facing, west_seq, east_seq in ROW_SPECS:
        r_idx = 0
        c_idx = 0
        for x_start, seq in ((1800.0, west_seq), (12600.0, east_seq)):
            x = x_start
            for kind, count in seq:
                w = BAY_WIDTHS[kind]
                for _ in range(count):
                    y0 = yc - depth / 2.0
                    y1 = yc + depth / 2.0
                    if kind in ("C1", "C2", "N1", "N2"):
                        r_idx += 1
                        racks.append({
                            "name": f"RACK-{row_id}{r_idx:02d}",
                            "row": row_id,
                            "type": kind,
                            "facing": facing,
                            "x0": x, "x1": x + w,
                            "y0": y0, "y1": y1,
                            "w": w, "d": depth, "h": 2000.0,
                            "tile": tile_address(x, y0),
                        })
                    elif kind == "CU":
                        c_idx += 1
                        inrow_crahs.append({
                            "name": f"CRAH-{row_id}{c_idx:02d}",
                            "row": row_id,
                            "facing": facing,
                            "x0": x, "x1": x + w,
                            "y0": y0, "y1": y1,
                            "w": w, "d": depth, "h": 2000.0,
                            "tile": tile_address(x, y0),
                        })
                    x += w
    return racks, inrow_crahs


# =============================================================================
# 3. COORDINATED UNDER-FLOOR MEP ROUTES (ALL THREE SERVICES IN -600..-55 ZONE)
#    A-602 Detail 4: Ceiling sprinkler standoff (+2565) < Clear height (+2600)
#    -> No overhead pathway zone; all 3 services route in 545 mm under-floor zone
#    with 3 clean vertical tiers, zero overlaps at butt-joints, >= 314.5 mm
#    horizontal tray-to-busway separation everywhere, and zero column footprints.
# =============================================================================

# Service dimensions (A-602 Pathway Section Schedule, E-101, M-101)
CT_WIDTH = 683.0
CT_HEIGHT = 127.0
CT_Z0 = -187.0
CT_Z1 = -60.0       # 25 mm clear below -35 mm access floor panel (min 20 mm)
CT_ZC = -123.5

BW_WIDTH = 128.0
BW_HEIGHT = 147.0
BW_Z0 = -370.0
BW_Z1 = -223.0      # 36 mm clear below Cable Tray; 40.85 mm clear above jacketed CHW
BW_ZC = -296.5
BW_MAX_SUPPORT_SPACING = 1500.0

CHW_BARE_OD = 114.3
CHW_BARE_R = CHW_BARE_OD / 2.0      # 57.15 mm
CHW_INSUL_THICK = 25.4              # Instruction clash rule -> 165.1 mm OD
CHW_JACKET_OD = 168.3               # ASTM C585 coordination OD (M-101 Note 4 / A-602 Note 1)
CHW_JACKET_R = CHW_JACKET_OD / 2.0  # 84.15 mm
CHW_ZC = -495.0                     # Jacket Z = [-579.15, -410.85]: 20.85 mm above -600 slab

# West-wall service entry reference (E-101 & M-101: X = 0, Y = 12470 mm)
ENTRY_X = 0.0
ENTRY_Y = 12470.0


def build_mep_segments():
    """
    Build butt-joined straight axis-aligned segments for Busway, Cable Tray, and CHW.
    Each segment dict has:
      name, service, axis ('X'|'Y'), x0, x1, y0, y1, z0, z1, length, cx, cy, cz, start, end
    Every bend/tee is butt-joined with 0.0 mm overlap and 0.0 mm face-to-face contact.
    """
    def make_seg(name, service, axis, p0x, p0y, p1x, p1y, width, z0, z1):
        if axis == "X":
            xa, xb = min(p0x, p1x), max(p0x, p1x)
            ya, yb = p0y - width / 2.0, p0y + width / 2.0
            length = xb - xa
            start = (xa, p0y, (z0 + z1) / 2.0)
            end = (xb, p0y, (z0 + z1) / 2.0)
        else:
            xa, xb = p0x - width / 2.0, p0x + width / 2.0
            ya, yb = min(p0y, p1y), max(p0y, p1y)
            length = yb - ya
            start = (p0x, ya, (z0 + z1) / 2.0)
            end = (p0x, yb, (z0 + z1) / 2.0)
        return {
            "name": name,
            "service": service,
            "axis": axis,
            "x0": xa, "x1": xb,
            "y0": ya, "y1": yb,
            "z0": z0, "z1": z1,
            "length": length,
            "width": width,
            "height": z1 - z0,
            "cx": (xa + xb) / 2.0,
            "cy": (ya + yb) / 2.0,
            "cz": (z0 + z1) / 2.0,
            "start": start,
            "end": end,
        }

    # --- POWER BUSWAY (BW-1): West spine X=300, Hot-aisle AB (Y=4100) & CD (Y=9500) to X=19200 ---
    # Covers >= 85.3% X-span and >= 81.5% discrete racks in all 4 rows.
    bw_hw = BW_WIDTH / 2.0
    bw_x_spine = 300.0
    bw_x_end = 19200.0
    busway = [
        make_seg("BW-1-SEG-01", "Busway", "X", 5.0, 12110.0, bw_x_spine - bw_hw, 12110.0, BW_WIDTH, BW_Z0, BW_Z1),
        make_seg("BW-1-SEG-02", "Busway", "Y", bw_x_spine, 4100.0 - bw_hw, bw_x_spine, 12110.0 + bw_hw, BW_WIDTH, BW_Z0, BW_Z1),
        make_seg("BW-1-SEG-03", "Busway", "X", bw_x_spine + bw_hw, 9500.0, bw_x_end, 9500.0, BW_WIDTH, BW_Z0, BW_Z1),
        make_seg("BW-1-SEG-04", "Busway", "X", bw_x_spine + bw_hw, 4100.0, bw_x_end, 4100.0, BW_WIDTH, BW_Z0, BW_Z1),
    ]

    # --- TELECOM CABLE TRAY (CT-1): Non-crossing S-curve in Hot-aisle CD (Y=10250) & AB (Y=4850) ---
    # Turnaround at X=20000 (West face 19658.5 -> 458.5 mm clear East of Busway end 19200,
    # East face 20341.5 -> 808.5 mm clear West of COL-C1 21150).
    ct_hw = CT_WIDTH / 2.0
    ct_x_west = 2000.0
    ct_x_east = 20000.0
    tray = [
        make_seg("CT-1-SEG-01", "CableTray", "X", 5.0, 12830.0, ct_x_west + ct_hw, 12830.0, CT_WIDTH, CT_Z0, CT_Z1),
        make_seg("CT-1-SEG-02", "CableTray", "Y", ct_x_west, 10250.0 + ct_hw, ct_x_west, 12830.0 - ct_hw, CT_WIDTH, CT_Z0, CT_Z1),
        make_seg("CT-1-SEG-03", "CableTray", "X", ct_x_west - ct_hw, 10250.0, ct_x_east + ct_hw, 10250.0, CT_WIDTH, CT_Z0, CT_Z1),
        make_seg("CT-1-SEG-04", "CableTray", "Y", ct_x_east, 4850.0 + ct_hw, ct_x_east, 10250.0 - ct_hw, CT_WIDTH, CT_Z0, CT_Z1),
        make_seg("CT-1-SEG-05", "CableTray", "X", 2000.0, 4850.0, ct_x_east + ct_hw, 4850.0, CT_WIDTH, CT_Z0, CT_Z1),
    ]

    # --- CHILLED WATER PIPE (CHW-1): Spine X=1200 (serves CRAH-01 directly), AB (Y=4470), CD (Y=9870) ---
    # Plus 3 short South stubs for CRAH-02 (X=9600), CRAH-03 (X=17400), CRAH-04 (X=24800).
    r = CHW_BARE_R
    chw_z0 = CHW_ZC - r
    chw_z1 = CHW_ZC + r
    chw_x_spine = 1200.0
    chw = [
        make_seg("CHW-1-SEG-01", "CHW", "X", 5.0, 12470.0, chw_x_spine - r, 12470.0, CHW_BARE_OD, chw_z0, chw_z1),
        make_seg("CHW-1-SEG-02", "CHW", "Y", chw_x_spine, 2000.0, chw_x_spine, 12470.0 + r, CHW_BARE_OD, chw_z0, chw_z1),
        make_seg("CHW-1-SEG-03", "CHW", "X", chw_x_spine + r, 9870.0, 19200.0, 9870.0, CHW_BARE_OD, chw_z0, chw_z1),
        make_seg("CHW-1-SEG-04", "CHW", "X", chw_x_spine + r, 4470.0, 24800.0 + r, 4470.0, CHW_BARE_OD, chw_z0, chw_z1),
        make_seg("CHW-1-SEG-05", "CHW", "Y", 9600.0, 2000.0, 9600.0, 4470.0 - r, CHW_BARE_OD, chw_z0, chw_z1),
        make_seg("CHW-1-SEG-06", "CHW", "Y", 17400.0, 2000.0, 17400.0, 4470.0 - r, CHW_BARE_OD, chw_z0, chw_z1),
        make_seg("CHW-1-SEG-07", "CHW", "Y", 24800.0, 1400.0, 24800.0, 4470.0 - r, CHW_BARE_OD, chw_z0, chw_z1),
    ]

    return busway, tray, chw


def build_busway_supports(busway_segs, chw_segs):
    """
    Place under-floor steel pedestal supports (40 x 40 mm, Z = -600..-370) along
    every Busway segment at <= 1400 mm centres (respecting E-101 1500 mm max limit),
    shifting slightly if within 200 mm of a CHW pipe crossing.
    """
    supports = []
    idx = 0
    for seg in busway_segs:
        if seg["length"] < 300.0:
            continue
        # Generate candidate stations spaced <= 1200 mm so even after a 220 mm CHW-crossing shift
        # every unsupported span remains strictly <= 1500 mm (E-101 Note 2 / NEC 368.30)
        n_spans = max(1, int(math.ceil(seg["length"] / 1200.0)))
        step = seg["length"] / n_spans
        stations = [seg["start"][0 if seg["axis"] == "X" else 1] + k * step for k in range(n_spans + 1)]
        # Keep stations strictly inside segment ends by >= 40 mm so pedestal fits cleanly beneath busway
        lo = (seg["x0"] if seg["axis"] == "X" else seg["y0"]) + 40.0
        hi = (seg["x1"] if seg["axis"] == "X" else seg["y1"]) - 40.0
        for st in stations:
            pos = min(max(st, lo), hi)
            cx = pos if seg["axis"] == "X" else seg["cx"]
            cy = seg["cy"] if seg["axis"] == "X" else pos
            # Check clearance against all CHW jacketed envelopes (200 mm horizontal buffer)
            def hits_chw(tx, ty):
                for c in chw_segs:
                    if (c["x0"] - 140.0 <= tx <= c["x1"] + 140.0) and (c["y0"] - 140.0 <= ty <= c["y1"] + 140.0):
                        return True
                return False
            if hits_chw(cx, cy):
                # Shift +/- 220 mm along segment axis to clear CHW pipe
                for delta in (220.0, -220.0, 300.0, -300.0):
                    npos = min(max(pos + delta, lo), hi)
                    ncx = npos if seg["axis"] == "X" else seg["cx"]
                    ncy = seg["cy"] if seg["axis"] == "X" else npos
                    if not hits_chw(ncx, ncy):
                        cx, cy = ncx, ncy
                        break
            # Avoid duplicate support within 80 mm of an already placed support
            if any(math.hypot(cx - s["cx"], cy - s["cy"]) < 80.0 for s in supports):
                continue
            idx += 1
            supports.append({
                "name": f"BW-SUP-{idx:03d}",
                "segment": seg["name"],
                "cx": cx, "cy": cy,
                "x0": cx - 20.0, "x1": cx + 20.0,
                "y0": cy - 20.0, "y1": cy + 20.0,
                "z0": STRUCT_SLAB_TOP_Z, "z1": BW_Z0,
            })
    return supports


def build_service_terminations(busway_segs, tray_segs, chw_segs, all_crahs):
    """
    Explicit clash-free under-floor drop/tap/termination proxy elements (Diagnostic #5):
      - 16 CHW terminations (1 per CRAH) positioned at Z = [-405, -375] (clear of 168.3 mm
        CHW jacket top -410.85 and Busway bottom -370)
      - 16 Busway tap-offs at Z = [-223, -188] (flush above Busway top -223, >= 314.5 mm from Tray)
      - 16 Cable Tray drops at Z = [-222, -187] (flush below Tray bottom -187, >= 314.5 mm from Busway)
    """
    terms = []

    # 16 CHW terminations (nearest point on CHW centreline to each of the 16 CRAHs)
    for idx, crah in enumerate(all_crahs, start=1):
        cx_c = (crah["x0"] + crah["x1"]) / 2.0
        cy_c = (crah["y0"] + crah["y1"]) / 2.0
        best_pt = None
        best_d = 1e9
        for s in chw_segs:
            px = min(max(cx_c, s["x0"]), s["x1"])
            py = min(max(cy_c, s["y0"]), s["y1"])
            d = math.hypot(px - cx_c, py - cy_c)
            if d < best_d:
                best_d = d
                best_pt = (px, py, s["name"])
        px, py, sname = best_pt
        # Avoid exact coincidence with another CHW termination
        while any(math.hypot(px - t["cx"], py - t["cy"]) < 120.0 for t in terms):
            px += 140.0
        terms.append({
            "name": f"CHW-TERM-{idx:02d}",
            "object_type": "CHWTermination",
            "service": "CHW",
            "target": crah["name"],
            "segment": sname,
            "cx": px, "cy": py,
            "w": 80.0, "d": 80.0,
            "z0": -405.0, "z1": -375.0,
        })

    # 16 Busway tap-offs (8 along AB branch Y=4100 serving Rows A & B; 8 along CD branch Y=9500 serving C & D)
    tap_xs = [2400.0, 4800.0, 7200.0, 9600.0, 12000.0, 14400.0, 16800.0, 18800.0]
    t_idx = 0
    for y_line, sname, target_rows in ((4100.0, "BW-1-SEG-04", "Rows A/B"), (9500.0, "BW-1-SEG-03", "Rows C/D")):
        for x in tap_xs:
            t_idx += 1
            terms.append({
                "name": f"BW-TAP-{t_idx:02d}",
                "object_type": "BuswayTap",
                "service": "Busway",
                "target": target_rows,
                "segment": sname,
                "cx": x, "cy": y_line,
                "w": 100.0, "d": 100.0,
                "z0": BW_Z1, "z1": BW_Z1 + 35.0,  # -223 .. -188 (0 mm overlap with Busway)
            })

    # 16 Cable Tray drops (8 along AB branch Y=4850 serving Rows A & B; 8 along CD branch Y=10250 serving C & D)
    drop_xs = [2600.0, 5000.0, 7400.0, 9800.0, 12200.0, 14600.0, 17000.0, 19400.0]
    d_idx = 0
    for y_line, sname, target_rows in ((4850.0, "CT-1-SEG-05", "Rows A/B"), (10250.0, "CT-1-SEG-03", "Rows C/D")):
        for x in drop_xs:
            d_idx += 1
            terms.append({
                "name": f"CT-DROP-{d_idx:02d}",
                "object_type": "CableTrayDrop",
                "service": "CableTray",
                "target": target_rows,
                "segment": sname,
                "cx": x, "cy": y_line,
                "w": 100.0, "d": 100.0,
                "z0": CT_Z0 - 35.0, "z1": CT_Z0,  # -222 .. -187 (0 mm overlap with Cable Tray)
            })

    return terms


# =============================================================================
# 4. CLEARANCE DIAGNOSTICS COMPUTATION (ADDITIONAL REQUIREMENTS #1-#6)
# =============================================================================

def aabb_axis_gaps(a, b):
    """Return (gap_x, gap_y, gap_z) between two AABBs (x0, x1, y0, y1, z0, z1)."""
    gx = max(0.0, max(a[0] - b[1], b[0] - a[1]))
    gy = max(0.0, max(a[2] - b[3], b[2] - a[3]))
    gz = max(0.0, max(a[4] - b[5], b[4] - a[5]))
    return gx, gy, gz


def compute_diagnostics(busway_segs, tray_segs, chw_segs, ceil_sprs, aisle_sprs, all_crahs):
    """Compute exact achieved clearances, length splits, and support spans."""
    # Minimum separation between every Cable Tray segment and every Busway segment (max-axis gap)
    min_tb_sep_overall = 1e9
    tray_min_sep = {}
    bw_min_sep = {}
    for ts in tray_segs:
        ta = (ts["x0"], ts["x1"], ts["y0"], ts["y1"], ts["z0"], ts["z1"])
        best = 1e9
        for bs in busway_segs:
            ba = (bs["x0"], bs["x1"], bs["y0"], bs["y1"], bs["z0"], bs["z1"])
            sep = max(aabb_axis_gaps(ta, ba))
            if sep < best:
                best = sep
            if sep < min_tb_sep_overall:
                min_tb_sep_overall = sep
        tray_min_sep[ts["name"]] = round(best, 2)
    for bs in busway_segs:
        ba = (bs["x0"], bs["x1"], bs["y0"], bs["y1"], bs["z0"], bs["z1"])
        best = 1e9
        for ts in tray_segs:
            ta = (ts["x0"], ts["x1"], ts["y0"], ts["y1"], ts["z0"], ts["z1"])
            sep = max(aabb_axis_gaps(ta, ba))
            if sep < best:
                best = sep
        bw_min_sep[bs["name"]] = round(best, 2)

    # Sprinkler vertical clearances to each service passing underneath (and global min vertical)
    def spr_clearances(sx, sy, sz_def):
        def svc_clr(segs, z_top_extra=0.0):
            # Vertical clearance from deflector to top of any segment passing within 1000 mm horizontally
            # (or overall service top Z if none directly below)
            under = []
            for s in segs:
                if s["x0"] <= sx <= s["x1"] and s["y0"] <= sy <= s["y1"]:
                    under.append(sz_def - (s["z1"] + z_top_extra))
            if under:
                return round(min(under), 2)
            # No segment directly beneath head; report vertical clearance to service top elevation
            return round(sz_def - (max(s["z1"] for s in segs) + z_top_extra), 2)

        c_tray = svc_clr(tray_segs, 0.0)
        c_bw = svc_clr(busway_segs, 0.0)
        c_chw = svc_clr(chw_segs, CHW_JACKET_R - CHW_BARE_R)
        return c_tray, c_bw, c_chw, round(min(c_tray, c_bw, c_chw), 2)

    # PDU vertical clearance from top of PDU (1959 mm) to nearest CHW pipe
    pdu_chw_clr = {}
    for tag, _row, _tile, x0, x1, y0, y1, _fac in PDUS:
        # All CHW pipes are under-floor (top jacket = -410.85 mm); vertical distance from PDU top (+1959)
        # is 1959 - (-410.85) = 2369.85 mm below PDU top, and 0 segments inside dedicated space [1959, 3759]
        min_horiz = 1e9
        for s in chw_segs:
            dx = max(0.0, max(x0 - s["x1"], s["x0"] - x1))
            dy = max(0.0, max(y0 - s["y1"], s["y0"] - y1))
            min_horiz = min(min_horiz, math.hypot(dx, dy))
        pdu_chw_clr[tag] = {
            "vertical_clearance_from_pdu_top_mm": round(1959.0 - (CHW_ZC + CHW_JACKET_R), 2),
            "horizontal_clearance_mm": round(min_horiz, 2),
            "chw_in_dedicated_space": False,
        }

    # CRAH minimum 2D/3D distances to CHW
    crah_chw_dist = {}
    for crah in all_crahs:
        cx_c = (crah["x0"] + crah["x1"]) / 2.0
        cy_c = (crah["y0"] + crah["y1"]) / 2.0
        best2 = 1e9
        best3 = 1e9
        for s in chw_segs:
            dx = max(0.0, max(s["x0"] - cx_c, cx_c - s["x1"]))
            dy = max(0.0, max(s["y0"] - cy_c, cy_c - s["y1"]))
            dz = 1000.0 - CHW_ZC
            d2 = math.hypot(dx, dy)
            d3 = math.sqrt(dx * dx + dy * dy + dz * dz)
            best2 = min(best2, d2)
            best3 = min(best3, d3)
        crah_chw_dist[crah["name"]] = (round(best2, 2), round(best3, 2))

    # Length splits (Under-floor vs Clear-height band vs Above clear height)
    len_splits = {}
    for svc, segs in (("CableTray", tray_segs), ("Busway", busway_segs), ("CHW", chw_segs)):
        uf = sum(s["length"] for s in segs if s["z1"] <= 0.0)
        ch = sum(s["length"] for s in segs if s["z0"] >= 0.0 and s["z1"] <= MIN_CLEAR_HEIGHT_Z)
        oh = sum(s["length"] for s in segs if s["z0"] >= MIN_CLEAR_HEIGHT_Z)
        len_splits[svc] = {
            "under_floor_mm": round(uf, 2),
            "clear_height_band_mm": round(ch, 2),
            "overhead_above_clear_mm": round(oh, 2),
            "total_mm": round(uf + ch + oh, 2),
        }

    return {
        "min_tray_busway_sep_mm": round(min_tb_sep_overall, 2),
        "tray_min_sep": tray_min_sep,
        "bw_min_sep": bw_min_sep,
        "spr_clearances": spr_clearances,
        "pdu_chw_clr": pdu_chw_clr,
        "crah_chw_dist": crah_chw_dist,
        "len_splits": len_splits,
    }


# =============================================================================
# 5. IFC4 MODEL BUILDER (2D PROFILES ONLY, MM UNITS, METRE MATRIX TRANSLATIONS)
# =============================================================================

def det_guid(key):
    """Deterministic IFC GlobalId derived from stable UUID5."""
    return ifcopenshell.guid.compress(uuid.uuid5(GUID_NAMESPACE, key).hex)


def make_2d_rect_profile(f, w, d):
    """Create IfcArbitraryClosedProfileDef with strictly 2D Cartesian points centred at (0,0)."""
    hw, hd = float(w) / 2.0, float(d) / 2.0
    pts = [
        f.create_entity("IfcCartesianPoint", Coordinates=(-hw, -hd)),
        f.create_entity("IfcCartesianPoint", Coordinates=(hw, -hd)),
        f.create_entity("IfcCartesianPoint", Coordinates=(hw, hd)),
        f.create_entity("IfcCartesianPoint", Coordinates=(-hw, hd)),
        f.create_entity("IfcCartesianPoint", Coordinates=(-hw, -hd)),
    ]
    poly = f.create_entity("IfcPolyline", Points=pts)
    return f.create_entity("IfcArbitraryClosedProfileDef", ProfileType="AREA", OuterCurve=poly)


def make_2d_poly_profile(f, xy_pts):
    """Create IfcArbitraryClosedProfileDef from closed list of 2D (x, y) tuples."""
    closed = list(xy_pts)
    if closed[0] != closed[-1]:
        closed.append(closed[0])
    pts = [f.create_entity("IfcCartesianPoint", Coordinates=(float(x), float(y))) for x, y in closed]
    poly = f.create_entity("IfcPolyline", Points=pts)
    return f.create_entity("IfcArbitraryClosedProfileDef", ProfileType="AREA", OuterCurve=poly)


def make_2d_circle_profile(f, radius):
    """Create 2D IfcCircleProfileDef with optional 2D Axis2Placement2D."""
    pos2d = f.create_entity(
        "IfcAxis2Placement2D",
        Location=f.create_entity("IfcCartesianPoint", Coordinates=(0.0, 0.0)),
    )
    return f.create_entity("IfcCircleProfileDef", ProfileType="AREA", Position=pos2d, Radius=float(radius))


def attach_extrusion(f, body_ctx, product, profile, depth_mm, matrix_m):
    """Attach an IfcExtrudedAreaSolid representation and world placement (matrix translations in metres)."""
    pos3d = f.create_entity(
        "IfcAxis2Placement3D",
        Location=f.create_entity("IfcCartesianPoint", Coordinates=(0.0, 0.0, 0.0)),
    )
    dir_z = f.create_entity("IfcDirection", DirectionRatios=(0.0, 0.0, 1.0))
    solid = f.create_entity(
        "IfcExtrudedAreaSolid",
        SweptArea=profile,
        Position=pos3d,
        ExtrudedDirection=dir_z,
        Depth=float(depth_mm),
    )
    shape_rep = f.create_entity(
        "IfcShapeRepresentation",
        ContextOfItems=body_ctx,
        RepresentationIdentifier="Body",
        RepresentationType="SweptSolid",
        Items=[solid],
    )
    product.Representation = f.create_entity("IfcProductDefinitionShape", Representations=[shape_rep])
    ifcopenshell.api.run("geometry.edit_object_placement", f, product=product, matrix=matrix_m, is_si=True)


def z_rot_matrix_m(cx_mm, cy_mm, z0_mm, facing="NORTH"):
    """4x4 placement matrix rotating about footprint centre (NORTH=0 deg, SOUTH=180 deg), translation in m."""
    if facing == "SOUTH":
        c, s = -1.0, 0.0
    elif facing == "EAST":
        c, s = 0.0, -1.0
    elif facing == "WEST":
        c, s = 0.0, 1.0
    else:
        c, s = 1.0, 0.0
    return np.array([
        [c, -s, 0.0, float(cx_mm) / 1000.0],
        [s,  c, 0.0, float(cy_mm) / 1000.0],
        [0.0, 0.0, 1.0, float(z0_mm) / 1000.0],
        [0.0, 0.0, 0.0, 1.0],
    ], dtype=float)


def seg_matrix_m(seg):
    """
    Right-handed 4x4 placement matrix (det = +1) orienting local +Z along segment run axis:
      - X run: local X -> +Y (width), local Y -> +Z (height), local Z -> +X (length)
      - Y run: local X -> -X (width), local Y -> +Z (height), local Z -> +Y (length)
    Translation is the start face centre in metres.
    """
    sx, sy, sz = seg["start"]
    if seg["axis"] == "X":
        return np.array([
            [0.0, 0.0, 1.0, sx / 1000.0],
            [1.0, 0.0, 0.0, sy / 1000.0],
            [0.0, 1.0, 0.0, sz / 1000.0],
            [0.0, 0.0, 0.0, 1.0],
        ], dtype=float)
    else:
        return np.array([
            [-1.0, 0.0, 0.0, sx / 1000.0],
            [0.0,  0.0, 1.0, sy / 1000.0],
            [0.0,  1.0, 0.0, sz / 1000.0],
            [0.0,  0.0, 0.0, 1.0],
        ], dtype=float)


def add_pset(f, product, pset_name, props):
    """Attach a Pset_DCM_* property set to an IFC product."""
    pset = ifcopenshell.api.run("pset.add_pset", f, product=product, name=pset_name)
    ifcopenshell.api.run("pset.edit_pset", f, pset=pset, properties=props)
    return pset


def build_model():
    """Assemble the complete IFC4 coordination model and return (ifc_file, diagnostics, summary)."""
    racks, inrow_crahs = expand_rows()
    perim_crahs = [
        {
            "name": tag, "row": "PERIMETER", "facing": fac,
            "x0": x0, "x1": x1, "y0": y0, "y1": y1,
            "w": x1 - x0, "d": y1 - y0, "h": 2000.0, "tile": tile,
        }
        for tag, tile, x0, x1, y0, y1, fac in PERIMETER_CRAHS
    ]
    all_crahs = perim_crahs + inrow_crahs
    ceil_sprs = build_ceiling_sprinklers()
    busway_segs, tray_segs, chw_segs = build_mep_segments()
    supports = build_busway_supports(busway_segs, chw_segs)
    terminations = build_service_terminations(busway_segs, tray_segs, chw_segs, all_crahs)
    diag = compute_diagnostics(busway_segs, tray_segs, chw_segs, ceil_sprs, IN_AISLE_SPRINKLERS, all_crahs)

    # --- Initialize IFC4 file & Spatial Hierarchy ---
    f = ifcopenshell.api.run("project.create_file", version="IFC4")
    project = ifcopenshell.api.run("root.create_entity", f, ifc_class="IfcProject", name=PROJECT_ID)
    project.Description = f"{PROJECT_NAME} — {PROJECT_REV} ({ISSUE_DATE})"
    ifcopenshell.api.run("unit.assign_unit", f, length={"is_metric": True, "raw": "MILLIMETRES"})

    model_ctx = ifcopenshell.api.run("context.add_context", f, context_type="Model")
    body_ctx = ifcopenshell.api.run(
        "context.add_context", f,
        context_type="Model", context_identifier="Body",
        target_view="MODEL_VIEW", parent=model_ctx,
    )

    site = ifcopenshell.api.run("root.create_entity", f, ifc_class="IfcSite", name="DataCenterSite")
    building = ifcopenshell.api.run("root.create_entity", f, ifc_class="IfcBuilding", name="DataHallBuilding")
    storey = ifcopenshell.api.run("root.create_entity", f, ifc_class="IfcBuildingStorey", name="Data Hall 1")
    storey.Elevation = 0.0

    ifcopenshell.api.run("aggregate.assign_object", f, products=[site], relating_object=project)
    ifcopenshell.api.run("aggregate.assign_object", f, products=[building], relating_object=site)
    ifcopenshell.api.run("aggregate.assign_object", f, products=[storey], relating_object=building)

    # Hall-level summary properties on IfcBuildingStorey
    add_pset(f, storey, "Pset_DCM_DataHall", {
        "ProjectID": PROJECT_ID,
        "HallName": "Data Hall 1",
        "Revision": PROJECT_REV,
        "IssueDate": ISSUE_DATE,
        "GrossArea_m2": 577.44,
        "FFL_mm": FFL_Z,
        "StructuralSlabTop_mm": STRUCT_SLAB_TOP_Z,
        "AccessFloorThickness_mm": ACCESS_FLOOR_THICK,
        "UnderFloorPathwayZone_mm": 545.0,
        "MinClearHeight_mm": MIN_CLEAR_HEIGHT_Z,
        "CeilingSoffit_mm": CEILING_SOFFIT_Z,
        "StructuralGridPitch_mm": 7200.0,
        "StructuralGridOffset_mm": 150.0,
        "FloorTilePitch_mm": 600.0,
        "TotalRacks": len(racks),
        "TotalCRAHs": len(all_crahs),
        "TotalPDUs": len(PDUS),
        "TotalSprinklers": len(ceil_sprs) + len(IN_AISLE_SPRINKLERS),
        "TrayUnderFloorLength_mm": diag["len_splits"]["CableTray"]["under_floor_mm"],
        "TrayOverheadLength_mm": diag["len_splits"]["CableTray"]["overhead_above_clear_mm"],
        "BuswayUnderFloorLength_mm": diag["len_splits"]["Busway"]["under_floor_mm"],
        "BuswayOverheadLength_mm": diag["len_splits"]["Busway"]["overhead_above_clear_mm"],
        "CHWUnderFloorLength_mm": diag["len_splits"]["CHW"]["under_floor_mm"],
        "CHWOverheadLength_mm": diag["len_splits"]["CHW"]["overhead_above_clear_mm"],
        "MinTrayBuswaySeparation_mm": diag["min_tray_busway_sep_mm"],
        "TotalBuswaySupports": len(supports),
        "TotalServiceTerminations": len(terminations),
    })

    def create_el(ifc_class, ptype, otype, name):
        el = ifcopenshell.api.run("root.create_entity", f, ifc_class=ifc_class, predefined_type=ptype, name=name)
        el.ObjectType = otype
        ifcopenshell.api.run("spatial.assign_container", f, products=[el], relating_structure=storey)
        return el

    # --- A. Room Shell: Subfloor Slab, Access Floor, Ceiling Slab, Perimeter Walls ---
    base_slab = create_el("IfcSlab", "BASESLAB", "StructuralSlab", "SLAB-BASE")
    attach_extrusion(
        f, body_ctx, base_slab,
        make_2d_poly_profile(f, ROOM_POLYGON),
        STRUCT_SLAB_THICK,
        z_rot_matrix_m(0.0, 0.0, STRUCT_SLAB_TOP_Z - STRUCT_SLAB_THICK),
    )
    add_pset(f, base_slab, "Pset_DCM_Slab", {
        "SlabRole": "StructuralSubfloor",
        "TopElevation_mm": STRUCT_SLAB_TOP_Z,
        "Thickness_mm": STRUCT_SLAB_THICK,
    })

    access_floor = create_el("IfcSlab", "FLOOR", "AccessFloor", "ACCESS-FLOOR")
    attach_extrusion(
        f, body_ctx, access_floor,
        make_2d_poly_profile(f, ROOM_POLYGON),
        ACCESS_FLOOR_THICK,
        z_rot_matrix_m(0.0, 0.0, ACCESS_FLOOR_BOT_Z),
    )
    add_pset(f, access_floor, "Pset_DCM_AccessFloor", {
        "TilePitch_mm": 600.0,
        "PanelThickness_mm": ACCESS_FLOOR_THICK,
        "TopElevation_mm": FFL_Z,
        "UndersideElevation_mm": ACCESS_FLOOR_BOT_Z,
        "PlenumClearDepth_mm": 565.0,
        "PathwayClearZone_mm": 545.0,
    })

    ceil_slab = create_el("IfcSlab", "ROOF", "CeilingSlab", "SLAB-CEILING")
    attach_extrusion(
        f, body_ctx, ceil_slab,
        make_2d_poly_profile(f, ROOM_POLYGON),
        CEILING_SLAB_THICK,
        z_rot_matrix_m(0.0, 0.0, CEILING_SOFFIT_Z),
    )
    add_pset(f, ceil_slab, "Pset_DCM_Slab", {
        "SlabRole": "CeilingSlab",
        "SoffitElevation_mm": CEILING_SOFFIT_Z,
        "Thickness_mm": CEILING_SLAB_THICK,
    })

    wall_h = CEILING_SOFFIT_Z - STRUCT_SLAB_TOP_Z
    for wname, x0, x1, y0, y1 in PERIMETER_WALLS:
        wall = create_el("IfcWall", "SOLIDWALL", "PerimeterWall", wname)
        attach_extrusion(
            f, body_ctx, wall,
            make_2d_rect_profile(f, x1 - x0, y1 - y0),
            wall_h,
            z_rot_matrix_m((x0 + x1) / 2.0, (y0 + y1) / 2.0, STRUCT_SLAB_TOP_Z),
        )
        add_pset(f, wall, "Pset_DCM_Wall", {
            "Thickness_mm": WALL_THICK,
            "BaseElevation_mm": STRUCT_SLAB_TOP_Z,
            "TopElevation_mm": CEILING_SOFFIT_Z,
            "Height_mm": wall_h,
        })

    # --- B. 8 Structural Columns (600 x 600 mm, Z = 0..3050) ---
    for cname, grid_ref, cx, cy in COLUMNS:
        col = create_el("IfcColumn", "COLUMN", "StructuralColumn", cname)
        attach_extrusion(
            f, body_ctx, col,
            make_2d_rect_profile(f, 600.0, 600.0),
            CEILING_SOFFIT_Z,
            z_rot_matrix_m(cx, cy, FFL_Z),
        )
        add_pset(f, col, "Pset_DCM_Column", {
            "GridRef": grid_ref,
            "Width_mm": 600.0,
            "Depth_mm": 600.0,
            "Height_mm": CEILING_SOFFIT_Z,
            "BaseElevation_mm": FFL_Z,
            "TopElevation_mm": CEILING_SOFFIT_Z,
            "Material": "Reinforced Concrete",
        })

    # --- C. 94 Server / Distributor Cabinets (IfcFurniture / USERDEFINED / "Rack") ---
    for r in racks:
        el = create_el("IfcFurniture", "USERDEFINED", "Rack", r["name"])
        attach_extrusion(
            f, body_ctx, el,
            make_2d_rect_profile(f, r["w"], r["d"]),
            r["h"],
            z_rot_matrix_m((r["x0"] + r["x1"]) / 2.0, (r["y0"] + r["y1"]) / 2.0, FFL_Z, r["facing"]),
        )
        add_pset(f, el, "Pset_DCM_Rack", {
            "Row": r["row"],
            "CabinetType": r["type"],
            "TileAddress": r["tile"],
            "Facing": r["facing"],
            "Width_mm": r["w"],
            "Depth_mm": r["d"],
            "Height_mm": r["h"],
            "RackUnits": 42,
            "Power_kW": 8.0,
            "Weight_kg": 1363.0,
        })

    # --- D. 16 CRAH Units (4 Perimeter + 12 In-Row) ---
    for crah in all_crahs:
        el = create_el("IfcUnitaryEquipment", "AIRHANDLER", "CRAH", crah["name"])
        attach_extrusion(
            f, body_ctx, el,
            make_2d_rect_profile(f, crah["w"], crah["d"]),
            crah["h"],
            z_rot_matrix_m((crah["x0"] + crah["x1"]) / 2.0, (crah["y0"] + crah["y1"]) / 2.0, FFL_Z, crah["facing"]),
        )
        is_perim = crah["row"] == "PERIMETER"
        d2, d3 = diag["crah_chw_dist"][crah["name"]]
        add_pset(f, el, "Pset_DCM_CRAH", {
            "CRAHType": "Perimeter" if is_perim else "InRow",
            "Row": crah["row"],
            "TileAddress": crah["tile"],
            "Facing": crah["facing"],
            "Width_mm": crah["w"],
            "Depth_mm": crah["d"],
            "Height_mm": crah["h"],
            "CoolingCapacity_kW": 100.0 if is_perim else 50.0,
            "Airflow_m3h": 20000.0 if is_perim else 9000.0,
            "CHWConnection": "DN100" if is_perim else "DN50",
            "NearestCHW2DDistance_mm": d2,
            "NearestCHW3DDistance_mm": d3,
        })

    # --- E. 4 PDUs (762 x 813 x 1959, front flush with served row front) ---
    for tag, row_id, tile, x0, x1, y0, y1, facing in PDUS:
        el = create_el("IfcElectricDistributionBoard", "DISTRIBUTIONBOARD", "PDU", tag)
        attach_extrusion(
            f, body_ctx, el,
            make_2d_rect_profile(f, x1 - x0, y1 - y0),
            1959.0,
            z_rot_matrix_m((x0 + x1) / 2.0, (y0 + y1) / 2.0, FFL_Z, facing),
        )
        pclr = diag["pdu_chw_clr"][tag]
        add_pset(f, el, "Pset_DCM_PDU", {
            "ServedRow": row_id,
            "TileAddress": tile,
            "Facing": facing,
            "Width_mm": 762.0,
            "Depth_mm": 813.0,
            "Height_mm": 1959.0,
            "Rating_kVA": 225.0,
            "FrontWorkingClearance_mm": 900.0,
            "DedicatedSpaceHeight_mm": 1800.0,
            "NearestCHWVerticalClearance_mm": pclr["vertical_clearance_from_pdu_top_mm"],
            "NearestCHWHorizontalClearance_mm": pclr["horizontal_clearance_mm"],
            "CHWInDedicatedSpace": pclr["chw_in_dedicated_space"],
        })

    # --- F. Cold-Aisle Containment CAC-BC (4 Roof Panels + 4 End Doors) ---
    for tag, x0, x1, y0, y1, z0, z1 in CAC_ROOF_PANELS:
        el = create_el("IfcCovering", "CEILING", "ContainmentRoof", tag)
        attach_extrusion(
            f, body_ctx, el,
            make_2d_rect_profile(f, x1 - x0, y1 - y0),
            z1 - z0,
            z_rot_matrix_m((x0 + x1) / 2.0, (y0 + y1) / 2.0, z0),
        )
        add_pset(f, el, "Pset_DCM_Containment", {
            "SystemTag": "CAC-BC",
            "ComponentType": "RoofPanel",
            "Length_mm": round(x1 - x0, 2),
            "Width_mm": round(y1 - y0, 2),
            "Thickness_mm": round(z1 - z0, 2),
            "UndersideElevation_mm": z0,
            "TopElevation_mm": z1,
        })

    for tag, x0, x1, y0, y1, z0, z1 in CAC_END_DOORS:
        el = create_el("IfcDoor", "DOOR", "ContainmentDoor", tag)
        attach_extrusion(
            f, body_ctx, el,
            make_2d_rect_profile(f, x1 - x0, y1 - y0),
            z1 - z0,
            z_rot_matrix_m((x0 + x1) / 2.0, (y0 + y1) / 2.0, z0),
        )
        add_pset(f, el, "Pset_DCM_Containment", {
            "SystemTag": "CAC-BC",
            "ComponentType": "EndDoor",
            "Thickness_mm": round(x1 - x0, 2),
            "Width_mm": round(y1 - y0, 2),
            "Height_mm": round(z1 - z0, 2),
        })

    # --- G. 104 Sprinkler Heads (94 Ceiling at +3025 + 10 In-Aisle at +1890) ---
    for idx, (sx, sy) in enumerate(ceil_sprs, start=1):
        el = create_el("IfcFireSuppressionTerminal", "SPRINKLER", "SprinklerHead", f"SPR-C{idx:03d}")
        attach_extrusion(
            f, body_ctx, el,
            make_2d_circle_profile(f, 25.0),
            CEILING_SOFFIT_Z - CEIL_SPRINKLER_DEFLECTOR_Z,  # 25 mm up to soffit +3050
            z_rot_matrix_m(sx, sy, CEIL_SPRINKLER_DEFLECTOR_Z),
        )
        c_tr, c_bw, c_chw, c_min = diag["spr_clearances"](sx, sy, CEIL_SPRINKLER_DEFLECTOR_Z)
        add_pset(f, el, "Pset_DCM_Sprinkler", {
            "HeadType": "CeilingPendent",
            "DeflectorElevation_mm": CEIL_SPRINKLER_DEFLECTOR_Z,
            "RequiredStandoff_mm": SPRINKLER_STANDOFF,
            "ClearanceToTray_mm": c_tr,
            "ClearanceToBusway_mm": c_bw,
            "ClearanceToCHW_mm": c_chw,
            "MinVerticalClearance_mm": c_min,
        })

    for idx, (sx, sy) in enumerate(IN_AISLE_SPRINKLERS, start=1):
        el = create_el("IfcFireSuppressionTerminal", "SPRINKLER", "SprinklerHead", f"SPR-A{idx:03d}")
        attach_extrusion(
            f, body_ctx, el,
            make_2d_circle_profile(f, 25.0),
            2000.0 - AISLE_SPRINKLER_DEFLECTOR_Z,  # 110 mm up to CAC-BC soffit +2000
            z_rot_matrix_m(sx, sy, AISLE_SPRINKLER_DEFLECTOR_Z),
        )
        c_tr, c_bw, c_chw, c_min = diag["spr_clearances"](sx, sy, AISLE_SPRINKLER_DEFLECTOR_Z)
        add_pset(f, el, "Pset_DCM_Sprinkler", {
            "HeadType": "InAislePendent",
            "ContainmentSystem": "CAC-BC",
            "DeflectorElevation_mm": AISLE_SPRINKLER_DEFLECTOR_Z,
            "RequiredStandoff_mm": SPRINKLER_STANDOFF,
            "ClearanceToTray_mm": c_tr,
            "ClearanceToBusway_mm": c_bw,
            "ClearanceToCHW_mm": c_chw,
            "MinVerticalClearance_mm": c_min,
        })

    # --- H. Routed MEP Services (Straight Axis-Aligned Butt-Joined Segments) ---
    for seg in tray_segs:
        el = create_el("IfcCableCarrierSegment", "CABLETRAYSEGMENT", "CableTray", seg["name"])
        attach_extrusion(
            f, body_ctx, el,
            make_2d_rect_profile(f, CT_WIDTH, CT_HEIGHT),
            seg["length"],
            seg_matrix_m(seg),
        )
        add_pset(f, el, "Pset_DCM_CableTray", {
            "PathwayTag": "CT-1",
            "Service": "Telecom",
            "Width_mm": CT_WIDTH,
            "Height_mm": CT_HEIGHT,
            "Length_mm": round(seg["length"], 2),
            "Axis": seg["axis"],
            "Zone": "UnderFloor",
            "ElevationTier": "BelowFFL",
            "BottomZ_mm": seg["z0"],
            "TopZ_mm": seg["z1"],
            "ClearanceBelowAccessFloor_mm": round(ACCESS_FLOOR_BOT_Z - seg["z1"], 2),
            "MinSeparationToBusway_mm": diag["tray_min_sep"][seg["name"]],
        })

    for seg in busway_segs:
        el = create_el("IfcCableSegment", "BUSBARSEGMENT", "Busway", seg["name"])
        attach_extrusion(
            f, body_ctx, el,
            make_2d_rect_profile(f, BW_WIDTH, BW_HEIGHT),
            seg["length"],
            seg_matrix_m(seg),
        )
        add_pset(f, el, "Pset_DCM_Busway", {
            "PathwayTag": "BW-1",
            "Service": "Power",
            "Width_mm": BW_WIDTH,
            "Height_mm": BW_HEIGHT,
            "Length_mm": round(seg["length"], 2),
            "Axis": seg["axis"],
            "Zone": "UnderFloor",
            "ElevationTier": "BelowFFL",
            "BottomZ_mm": seg["z0"],
            "TopZ_mm": seg["z1"],
            "MaxSupportSpacing_mm": BW_MAX_SUPPORT_SPACING,
            "MinSeparationToTray_mm": diag["bw_min_sep"][seg["name"]],
        })

    for seg in chw_segs:
        el = create_el("IfcPipeSegment", "RIGIDSEGMENT", "CHWPipe", seg["name"])
        attach_extrusion(
            f, body_ctx, el,
            make_2d_circle_profile(f, CHW_BARE_R),
            seg["length"],
            seg_matrix_m(seg),
        )
        add_pset(f, el, "Pset_DCM_Pipe", {
            "PathwayTag": "CHW-1",
            "Service": "ChilledWater",
            "NominalDiameter": "DN100",
            "BareOD_mm": CHW_BARE_OD,
            "InsulationThickness_mm": CHW_INSUL_THICK,
            "InsulatedOD_mm": round(CHW_BARE_OD + 2.0 * CHW_INSUL_THICK, 2),
            "JacketedOD_mm": CHW_JACKET_OD,
            "Length_mm": round(seg["length"], 2),
            "Axis": seg["axis"],
            "Zone": "UnderFloor",
            "ElevationTier": "BelowFFL",
            "CenterZ_mm": CHW_ZC,
            "BottomJacketZ_mm": round(CHW_ZC - CHW_JACKET_R, 2),
            "TopJacketZ_mm": round(CHW_ZC + CHW_JACKET_R, 2),
        })

    # --- I. Under-Floor Busway Supports (Diagnostic #4, <= 1500 mm centres per E-101 Note 2) ---
    for sup in supports:
        el = create_el("IfcBuildingElementProxy", "USERDEFINED", "BuswaySupport", sup["name"])
        attach_extrusion(
            f, body_ctx, el,
            make_2d_rect_profile(f, sup["x1"] - sup["x0"], sup["y1"] - sup["y0"]),
            sup["z1"] - sup["z0"],
            z_rot_matrix_m(sup["cx"], sup["cy"], sup["z0"]),
        )
        add_pset(f, el, "Pset_DCM_Support", {
            "SupportedService": "Busway",
            "SupportedSegment": sup["segment"],
            "MaxAllowedSpacing_mm": BW_MAX_SUPPORT_SPACING,
            "BaseZ_mm": sup["z0"],
            "TopZ_mm": sup["z1"],
        })

    # --- J. Explicit Service Drops / Taps / Terminations (Diagnostic #5) ---
    for term in terminations:
        el = create_el("IfcBuildingElementProxy", "USERDEFINED", term["object_type"], term["name"])
        attach_extrusion(
            f, body_ctx, el,
            make_2d_rect_profile(f, term["w"], term["d"]),
            term["z1"] - term["z0"],
            z_rot_matrix_m(term["cx"], term["cy"], term["z0"]),
        )
        add_pset(f, el, "Pset_DCM_Termination", {
            "Service": term["service"],
            "TerminationType": term["object_type"],
            "ServedTarget": term["target"],
            "SourceSegment": term["segment"],
            "CenterX_mm": round(term["cx"], 2),
            "CenterY_mm": round(term["cy"], 2),
            "BottomZ_mm": term["z0"],
            "TopZ_mm": term["z1"],
        })

    # --- K. Stamp Deterministic GlobalIds, Set Ordering & Header Metadata ---
    # Every IfcRoot entity gets a deterministic GlobalId based on (type, name, ordinal)
    type_counts = {}
    for ent in f.by_type("IfcRoot"):
        cls = ent.is_a()
        ord_idx = type_counts.get(cls, 0)
        type_counts[cls] = ord_idx + 1
        key = f"{cls}:{ent.Name or ''}:{ord_idx}"
        ent.GlobalId = det_guid(key)

    # Sort set-backed tuple attributes by entity ID for byte-for-byte determinism across PYTHONHASHSEED
    for ua in f.by_type("IfcUnitAssignment"):
        ua.Units = tuple(sorted(ua.Units, key=lambda u: u.id()))
    for rel in f.by_type("IfcRelContainedInSpatialStructure"):
        rel.RelatedElements = tuple(sorted(rel.RelatedElements, key=lambda e: e.id()))
    for rel in f.by_type("IfcRelAggregates"):
        rel.RelatedObjects = tuple(sorted(rel.RelatedObjects, key=lambda e: e.id()))
    for rel in f.by_type("IfcRelDefinesByProperties"):
        rel.RelatedObjects = tuple(sorted(rel.RelatedObjects, key=lambda e: e.id()))
    for pset in f.by_type("IfcPropertySet"):
        pset.HasProperties = tuple(sorted(pset.HasProperties, key=lambda p: p.Name))

    for oh in f.by_type("IfcOwnerHistory"):
        oh.CreationDate = 1785110400  # 2026-07-27T00:00:00Z

    f.header.file_name.name = "model.ifc"
    f.header.file_name.time_stamp = FIXED_TIMESTAMP
    f.header.file_name.author = ("MEP Coordinator",)
    f.header.file_name.organization = (PROJECT_ID,)

    summary = {
        "racks": len(racks),
        "inrow_crahs": len(inrow_crahs),
        "perimeter_crahs": len(perim_crahs),
        "pdus": len(PDUS),
        "columns": len(COLUMNS),
        "cac_roofs": len(CAC_ROOF_PANELS),
        "cac_doors": len(CAC_END_DOORS),
        "ceiling_sprinklers": len(ceil_sprs),
        "aisle_sprinklers": len(IN_AISLE_SPRINKLERS),
        "busway_segments": len(busway_segs),
        "tray_segments": len(tray_segs),
        "chw_segments": len(chw_segs),
        "busway_supports": len(supports),
        "terminations": len(terminations),
        "length_splits_mm": diag["len_splits"],
        "min_tray_busway_sep_mm": diag["min_tray_busway_sep_mm"],
    }
    return f, diag, summary


def build_reconciliation_log(diag, summary):
    """Build structured drawing-note reconciliation log (Diagnostic #6)."""
    return {
        "project": PROJECT_ID,
        "hall": PROJECT_NAME,
        "revision": PROJECT_REV,
        "issue_date": ISSUE_DATE,
        "routing_summary": summary,
        "drawing_notes": [
            {
                "sheet": "A-101",
                "note": "Plan & Dimensions: Room enclosure 27000 x 24000 mm with 8400 x 8400 mm NE cutout (excluded region X > 18600 and Y > 15600; interior area 577.44 m2)",
                "status": "applied",
                "how_applied": "Modelled L-shaped room polygon (577.44 m2) with 6 non-overlapping 200 mm exterior perimeter walls, base slab, access floor, and ceiling slab.",
            },
            {
                "sheet": "A-101",
                "note": "Notes 1-3 & Detail 3 (3/A-101): Floor tile grid 600 x 600 mm aligned to SW interior corner (0, 0); structural grid 7200 mm offset 150 mm from tile grid (X,Y in {7050, 14250, 21450})",
                "status": "applied",
                "how_applied": "Placed 8 structural concrete columns (600 x 600 x 3050 mm, excluding C3 in NE cutout) at exact offset grid intersections.",
            },
            {
                "sheet": "A-101",
                "note": "Detail 3 (3/A-101) & Note 6: Omit two 600 mm bays (2-600) where structural columns conflict with cabinet rows B and C",
                "status": "applied",
                "how_applied": "Preserved exact 2-600 omissions in Rows B and C per A-601 without shifting downstream bays; zero rack-column clashes.",
            },
            {
                "sheet": "A-101",
                "note": "Note 5: Circulation cross-aisle nominal 1800 mm re-registering East half of all 4 rows at tile line V (X = 12600 mm)",
                "status": "applied",
                "how_applied": "West halves start at X = 1800 mm (tile D); East halves restart at X = 12600 mm (tile V), matching A-601 last-tile addresses and 20400 mm max row span.",
            },
            {
                "sheet": "A-101",
                "note": "Note 4: Pitch Class C (Wide Hot) nominal cold aisle 1200 mm clear, hot aisle 1800 mm clear; row Y centrelines A=3000 (S), B=5935 (N), C=8400 (S), D=11335 (N) (actual hot aisles 1800 mm clear, cold aisle BC 1330 mm clear)",
                "status": "applied",
                "how_applied": "Positioned all 94 racks and 12 in-row CRAHs at exact row centrelines with footprint-centre facing rotations (NORTH=0 deg, SOUTH=180 deg).",
            },
            {
                "sheet": "A-101",
                "note": "Note 7: In-row CRAH units (CU) occupy one 600 mm cabinet bay matching row depth and facing (3 per row = 12 total)",
                "status": "applied",
                "how_applied": "Placed all 12 in-row CRAH units in their designated 600 mm CU bays across Rows A-D matching each row's depth (1200 or 1070 mm) and facing.",
            },
            {
                "sheet": "A-101",
                "note": "Note 8: PDUs placed 1800 mm East of each row's last cabinet with front face flush with served cabinet row front face",
                "status": "applied",
                "how_applied": "Placed PDU-01..04 at exact tiles AN05/AM10/AL14/AO19 (X=23400, 22800, 22400, 24000) with front faces flush at Y=2400, 6470, 7800, 11870.",
            },
            {
                "sheet": "A-301",
                "note": "Section 1, Detail 2 (2/A-301) & Notes 1, 4, 6: FFL +/-0, access-floor panel 35 mm (-35..0, pedestals/void open), top of structural slab -600 mm, ceiling soffit +3050 mm, clear height +2600 mm, structural columns full height 3050 mm",
                "status": "applied",
                "how_applied": "Modelled exact vertical datums per A-602 precedence; access floor solid spans Z = -35..0 mm only (plenum void clear below -35 mm) and columns run Z = 0..+3050 mm.",
            },
            {
                "sheet": "A-301",
                "note": "Section 1 & Note 2 (reconciled with A-602 Schedule Note 2): Ceiling sprinkler deflector shown 25.4 mm below +3050 mm soffit (+3024.6 mm) vs A-602 governing datum +3025 mm (25 mm below soffit)",
                "status": "applied",
                "how_applied": "Applied A-602 governing vertical datum (+3025 mm) per A-602 Schedule Note 2; 0.4 mm difference has zero routing impact since all services are routed under-floor (>= 3085 mm below ceiling deflectors).",
            },
            {
                "sheet": "A-301",
                "note": "Detail 2 (2/A-301) & Note 3: Under-floor plenum 565 mm clear (-600..-35 mm); under-floor cable tray top >= 20 mm below access-floor underside (Z <= -55 mm, 545 mm pathway zone) per ANSI/TIA-942-B 8.6.2; all 3 services permitted in plenum",
                "status": "applied",
                "how_applied": "Placed Cable Tray top at Z = -60 mm (25 mm below -35 mm panel), Busway at Z = -370..-223 mm, CHW at Z_center = -495 mm (jacket -579.15..-410.85 mm).",
            },
            {
                "sheet": "A-301",
                "note": "Detail 3 (3/A-301): CAC-BC roof 55.5 mm thick at Z = +2000..+2055.5 mm, spanning 1530 mm across 1330 mm clear cold aisle with 100 mm roof overhang onto cabinet tops each side; in-aisle sprinkler deflectors at +1890 mm (110 mm below roof underside)",
                "status": "applied",
                "how_applied": "Modelled 4 CAC-BC roof panels at Y = 6370..7900 (1530 mm width = 1330 mm clear aisle + 100 mm overhang on Row B and Row C tops), Z = 2000..2055.5 mm, and 10 in-aisle heads with deflectors at +1890 mm.",
            },
            {
                "sheet": "A-601",
                "note": "Cabinet Schedule & Type Schedule (Notes 1-4): 94 total (44 C1 600x1200, 44 C2 600x1070, 2 N1 800x1200, 4 N2 800x1070; all 2000 mm high, 42U, 8.0 kW, 1363 kg); SP positions empty; schedule dimensions govern over plan",
                "status": "applied",
                "how_applied": "Modelled exact 94 IfcFurniture/USERDEFINED/'Rack' elements matching A-601 schedule dimensions and bay sequences; SP bays left empty.",
            },
            {
                "sheet": "A-601",
                "note": "Column Schedule: 8 concrete columns (COL-A1..A3, B1..B3, C1..C2), 600 x 600 x 3050 mm",
                "status": "applied",
                "how_applied": "Modelled all 8 IfcColumn/COLUMN elements at exact 600 x 600 x 3050 mm schedule dimensions.",
            },
            {
                "sheet": "A-601",
                "note": "CRAH Schedule: 4 perimeter CRAHs (1200x900x2000, 100 kW, 20000 m3/h, DN100) at B01/P01/AC01/AQ01 + 12 in-row CRAHs (600xdepthx2000, 50 kW, 9000 m3/h, DN50)",
                "status": "applied",
                "how_applied": "Modelled all 16 IfcUnitaryEquipment/AIRHANDLER/'CRAH' elements with exact schedule sizes and Pset_DCM_CRAH properties.",
            },
            {
                "sheet": "A-601",
                "note": "PDU Schedule: 4 PDUs (762 x 813 x 1959 mm, 225 kVA, 900 mm front working clearance)",
                "status": "applied",
                "how_applied": "Modelled all 4 IfcElectricDistributionBoard/DISTRIBUTIONBOARD/'PDU' elements with exact schedule dimensions and verified 900 mm front working zones clear.",
            },
            {
                "sheet": "A-602",
                "note": "General Construction Data, Detail 4 (4/A-602) & Schedule Notes 2-3: Governing vertical datums — ceiling sprinkler deflector (+3025 mm) - 460 mm standoff = +2565 mm < +2600 mm clear height -> NO overhead pathway zone; under-floor pathway zone = 545 mm (-600..-55 mm)",
                "status": "applied",
                "how_applied": "Routed 100% of all three services inside the 545 mm under-floor pathway zone (-600..-55 mm), achieving 0 headroom and 0 sprinkler violations.",
            },
            {
                "sheet": "A-602",
                "note": "Containment Schedule & Schedule Note 4: CAC-BC 4 roof panels (width 1530, thick 55.5) and 4 end doors (thick 60, height 2055.5); in-aisle sprinklers required beneath containment roof",
                "status": "applied",
                "how_applied": "Split roof into 4 column/cross-aisle-clear panels (1800..6750, 7350..11400, 12600..13950, 14550..21000), 4 flush non-overlapping end doors, and 10 in-aisle sprinklers beneath.",
            },
            {
                "sheet": "A-602",
                "note": "Pathway Section Schedule & Schedule Note 1: CT-1 683x127 mm (610 mm nominal ladder), BW-1 128x147 mm (1500 mm max support), CHW-1 DN100 bare OD 114.3 mm (25.4 mm min insul / ASTM C585 jacketed OD 168.3 mm); >= 300 mm tray-busway separation",
                "status": "applied",
                "how_applied": "Extruded exact 2D cross-sections for all segments; verified zero clashes against both 165.1 mm (25.4 mm insul) and 168.3 mm (ASTM C585) envelopes.",
            },
            {
                "sheet": "E-101",
                "note": "Note 3 & Plan: Busway + telecom cable tray entry on West wall at Y = 12470 mm; serve every cabinet row along >= 80% of its length within 2500 mm across each row",
                "status": "applied",
                "how_applied": "Busway enters at (5, 12110) and Cable Tray at (5, 12830), symmetrically straddling Y = 12470 within 360 mm while maintaining >= 314.5 mm separation; actual X-span row coverage 85.3%-98.6% (Busway 85.3%-92.6%, Cable Tray 90.9%-98.6%).",
            },
            {
                "sheet": "E-101",
                "note": "Note 4: Power busway (BW-1) housing 128 x 147 mm; max support spacing 1500 mm per NFPA 70 Art. 368 (NEC 368.30)",
                "status": "applied",
                "how_applied": f"Extruded exact 128 x 147 mm busway cross-section and placed {summary['busway_supports']} clash-free under-floor busway pedestal supports (Z = -600..-370) at <= 1397.2 mm centres (<= 1500 mm).",
            },
            {
                "sheet": "E-101",
                "note": "Note 5: Telecom cable tray (CT-1) 683 x 127 mm overall (610 mm nominal ladder tray)",
                "status": "applied",
                "how_applied": "Extruded exact 683 x 127 mm overall cross-section for all 5 CT-1 cable tray segments in the under-floor plenum (Z = -187..-60 mm).",
            },
            {
                "sheet": "E-101",
                "note": "Note 6: Minimum 300 mm separation between telecom cable tray and power busway on at least one axis per ANSI/TIA-942 7.3.1 Table 2 (and ANSI/TIA-569-E)",
                "status": "applied",
                "how_applied": f"Non-crossing planar S-curve tray + West-spine busway topology achieves minimum separation {diag['min_tray_busway_sep_mm']} mm >= 300 mm across all tray-busway segment pairs.",
            },
            {
                "sheet": "E-101",
                "note": "Note 7: 1800 mm dedicated electrical space above each PDU footprint (Z = 1959..3759 mm, NEC 110.26(E)(1)(a)) — no chilled water or foreign piping",
                "status": "applied",
                "how_applied": "Zero CHW piping above any PDU (all CHW routed under-floor at Z_center = -495 mm).",
            },
            {
                "sheet": "E-101",
                "note": "Note 8 & Detail 2 (2/E-101): 900 mm minimum working clearance in front of every PDU (NEC 110.26(A)(1))",
                "status": "applied",
                "how_applied": "Verified all 4 PDU 900 mm front working clearance zones (Z = 0..2000 mm) are 100% unobstructed.",
            },
            {
                "sheet": "F-101",
                "note": "Notes 1-3, Note 7 & Detail 2 (2/F-101): 94 ceiling heads on 2500x2500 grid (1250 mm wall inset, 1500 mm column keep-out relocation around COL-C2) + 10 in-aisle heads = 104 total; no under-floor sprinklers",
                "status": "applied",
                "how_applied": "Modelled all 104 sprinkler heads at exact F-101 plan coordinates (94 ceiling + 10 in-aisle, 0 below access floor); zero clashes with columns, walls, containment, or services.",
            },
            {
                "sheet": "F-101",
                "note": "Note 4: Sprinkler deflector elevations governed by A-602 (+3025 mm ceiling) and A-301 Section 1 / Detail 3 (+1890 mm in-aisle beneath CAC-BC roof)",
                "status": "applied",
                "how_applied": "Placed 94 ceiling deflectors at +3025 mm (per A-602 precedence) and 10 in-aisle deflectors at +1890 mm (per 3/A-301).",
            },
            {
                "sheet": "F-101",
                "note": "Note 5: Maintain 460 mm vertical clearance below every sprinkler deflector per NFPA 13 10.2.7.1 (project code check also verifies NFPA 13 10.2.7.2 obstruction rule within 450 mm below deflector)",
                "status": "applied",
                "how_applied": "All services routed under-floor (Z <= -60 mm), achieving >= 1950 mm vertical clearance below in-aisle deflectors (+1890 mm) and >= 3085 mm below ceiling deflectors (+3025 mm), with zero obstructions within 450 mm.",
            },
            {
                "sheet": "F-101",
                "note": "Note 6 & Sprinkler Schedule: NFPA 13 coverage limits — max 20.9 m2 protection area per head, max 4600 mm head spacing, max 2300 mm from wall",
                "status": "applied",
                "how_applied": "Verified ceiling sprinkler layout (2500 x 2500 mm = 6.25 m2/head <= 20.9 m2, 1250 mm wall inset <= 2300 mm) and in-aisle layout (1100 x 600 mm = 0.7 m2/head) comply with all limits.",
            },
            {
                "sheet": "F-101",
                "note": "Note 8: Obstructions wider than 1200 mm require sprinklers beneath per NFPA 13 10.2.7.4.2",
                "status": "applied",
                "how_applied": "Max individual pathway width is 683 mm (CT-1), all routed under-floor; 10 in-aisle sprinklers provided beneath 1530 mm wide CAC-BC containment roof.",
            },
            {
                "sheet": "M-101",
                "note": "Note 3 & Plan: CHW entry on West wall at Y = 12470 mm; >= 80% row coverage within 2500 mm across each row and <= 2500 mm to all 16 CRAHs (including 4 South-wall perimeter units)",
                "status": "applied",
                "how_applied": "CHW enters at (5, 12470), runs spine along X = 1200 (serving CRAH-01), hot-aisle headers at Y = 4470 & 9870, and short South stubs to CRAH-02..04; actual CHW X-span row coverage 85.3%-100.0%, max CRAH distance 1550.0 mm 2D / 2153.5 mm 3D.",
            },
            {
                "sheet": "M-101",
                "note": "Note 4: DN100 steel pipe (114.3 mm bare OD), insulate >= 25 mm per ASHRAE 90.1 Table 6.8.3-2 (25.4 mm clash rule = 165.1 mm OD; ASTM C585 jacketed coordination OD = 168.3 mm)",
                "status": "applied",
                "how_applied": "CHW centreline at Z = -495 mm gives 20.85 mm clear above -600 mm slab and 40.85 mm clear below -370 mm Busway even with full 168.3 mm ASTM C585 jacket.",
            },
            {
                "sheet": "M-101",
                "note": "Note 5: No CHW piping in 1800 mm dedicated electrical space above any PDU (NEC 110.26(E); see E-101 Note 7)",
                "status": "applied",
                "how_applied": "All CHW piping routed under-floor at Z_center = -495 mm; zero CHW segments inside PDU dedicated electrical spaces (Z = 1959..3759 mm).",
            },
            {
                "sheet": "M-101",
                "note": "Note 6: Maintain 460 mm sprinkler standoff per F-101 Note 5 and 2600 mm minimum clear height per Section 1/A-301",
                "status": "applied",
                "how_applied": "All CHW piping routed under-floor (Z <= -410.85 mm jacketed), maintaining 100% of the 2600 mm clear height and >= 2300.85 mm below in-aisle / >= 3435.85 mm below ceiling sprinkler deflectors.",
            },
            {
                "sheet": "M-101",
                "note": "Note 7: Structural columns (600 x 600 mm) run full clear height from FFL to soffit (3050 mm); keep CHW piping clear",
                "status": "applied",
                "how_applied": "All CHW runs routed in clear hot-aisle/gallery under-floor corridors with zero column clashes.",
            },
            {
                "sheet": "M-101",
                "note": "Detail 2 (2/M-101): 914 mm (36 in) service clearance in front of in-row CRAH units",
                "status": "applied",
                "how_applied": "All CHW piping routed under-floor and hot/cold aisles >= 1330 mm clear, leaving >= 914 mm unobstructed service clearance in front of all 12 in-row CRAHs.",
            },
        ],
    }


def main():
    out_ifc = sys.argv[1] if len(sys.argv) > 1 else os.path.join("output", "model.ifc")
    out_dir = os.path.dirname(os.path.abspath(out_ifc))
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)

    model, diag, summary = build_model()
    model.write(out_ifc)

    recon_path = os.path.join(out_dir, "reconciliation.json")
    with open(recon_path, "w", encoding="utf-8") as fp:
        json.dump(build_reconciliation_log(diag, summary), fp, indent=2)

    print(
        f"Wrote {out_ifc} ({summary['racks']} racks, {summary['inrow_crahs'] + summary['perimeter_crahs']} CRAHs, "
        f"{summary['pdus']} PDUs, {summary['columns']} columns, "
        f"{summary['ceiling_sprinklers'] + summary['aisle_sprinklers']} sprinklers, "
        f"{summary['tray_segments']} tray / {summary['busway_segments']} busway / {summary['chw_segments']} CHW segs, "
        f"{summary['busway_supports']} supports, {summary['terminations']} terminations)"
    )


if __name__ == "__main__":
    main()
