"""
Golden Gate Bridge Bookend V2 — Modular Precision-Keyed Architectural Edition
(Bambu Lab P2S Ready, 100% Support-Free, 0.4 mm Nozzle).

Assembled bridge coordinates (mm):
  X : along bridge span. Flush book-contact face at X = 0.0.
      Slim foot (optional): X in [-58.0, 0.0], Z in [0.0, 2.0].
      Bridge span + Art Deco anchorage pylon: X in [0.0, 134.0].
  Y : across bridge width, centered on Y = 0.0 (max width 59.0 mm at plinth;
      57.0 mm across tower steel; 50.0 mm across span cables/railings).
  Z : vertical standing height (Z = 0.0 shelf, Z = 180.0 tower saddle crown).

Modular 6-part architecture (zero supports, optimal filament orientation per part):
  1. tower_body      (X = 0 down on PEI: dual fluted Deco legs, 4 above-deck
                      progressive portal struts w/ haunches & fascia bands,
                      sub-deck strut + gusseted X-brace, dual bottom dovetails)
  2. tower_base      (Z = 0 down on PEI: 3-tier Deco pier pedestals + unbroken
                      2.0 mm slide-on book foot + interlocking dovetail sockets)
     [+ tower_base_nofoot swap-in variant]
  3. span_frame_L    (Y = +25 down on PEI: 45-deg half-oct cable, 11 raised cable
                      bands, 11 x 2.0 mm hangers, 1:1 aligned stiffening truss,
                      1:1 aligned open Art Deco parapet railing, 4 key tenons)
  4. span_frame_R    (Y = -25 down on PEI: exact mirror of span_frame_L)
  5. anchorage_pylon (Z = 0 down on PEI: terraced vertically fluted Deco pylon,
                      41-deg zero-overhang corbeled roadway arch, 41-deg gable
                      frame pockets, top-open M8/M10 nut ballast bay)
  6. roadway_deck    (Z = 48 down on PEI: caps ballast bay, sidewalks, center
                      zipper median & lane dividers; rests continuously along
                      tower seat, span ledges & pylon saddle)

Exports in /home/antigravity/ggbridge_bookend/v2/:
  - gg_v2_p2s_plate_all.step / .stl       (all 6 parts nested on 1 P2S plate)
  - gg_v2_p2s_plate_steel.step / .stl     (optional Plate 1 for two-tone)
  - gg_v2_p2s_plate_concrete.step / .stl  (optional Plate 2 for two-tone)
  - gg_v2_tower_base_nofoot.step / .stl   (optional swap-in base without foot)
  - parts/01..06_*.step / .stl            (individual printable parts)
"""

import math
import os
import cadquery as cq
import numpy as np
import trimesh
from scipy.spatial import cKDTree

# ---------------- Parametric Dimensions (mm) ----------------
TOWER_H = 180.0
PLINTH_W = 59.0          # Y in [-29.5, +29.5]
TOWER_CTR_Y = 22.5       # center Y of each tower leg
SPAN_OUT_Y = 25.0        # outer face of main cable / parapet / truss fascia
DECK_Z = 48.0            # roadway bottom seat height
DECK_THK = 4.2           # main deck structural thickness (Z = 48.0 .. 52.2)

FOOT_LEN = 58.0
FOOT_T = 2.0

RADIAL_CLEAR = 0.10      # nominal per-side slip clearance for glue-free press fit
RIB_PROUD = 0.16         # crush-rib protrusion beyond nominal wall (0.06 mm net crush/side)
AXIAL_CLEAR = 0.30       # blind-pocket bottom depth margin (prevents bottoming out)
TIP_CHAMFER = 0.55       # 45-deg lead-in chamfer on tenon tips for smooth hand press

P2S_BED = 256.0
P2S_HALF = P2S_BED / 2.0  # 128.0


def cable_z(x):
    """Parabolic main cable centerline in assembled (X, Z) coords (X in [11.8, 106.0])."""
    t = max(0.0, (106.0 - x) / 94.2)
    return 60.0 + 109.2 * (t ** 1.95)


# 11 evenly spaced hanger & stiffening-truss post stations along span
HANGER_XS = [17.0 + i * 8.3 for i in range(11)]  # 17.0 .. 100.0 mm


def box_mm(x0, x1, y0, y1, z0, z1):
    """Axis-aligned solid box from explicit coordinate bounds."""
    return (
        cq.Workplane("XY")
        .box(x1 - x0, y1 - y0, z1 - z0, centered=False)
        .translate((x0, y0, z0))
    )


def xy_poly_extrude(pts_xy, z0, z1):
    """Extrude an XY polygon strictly upward along +Z from z0 to z1."""
    return (
        cq.Workplane("XY")
        .workplane(offset=z0)
        .polyline(pts_xy)
        .close()
        .extrude(z1 - z0)
    )


def beveled_tenon_xy(x0, x1, y0, y1, h0, h1, ch=TIP_CHAMFER, overlap_base=0.6):
    """
    Axis-aligned rectangular tenon resting on bed h0 - overlap_base, rising to h1
    with a 45-deg tip chamfer on its +h nose (0-deg bed overhang).
    """
    stem_top = h1 - ch
    base = box_mm(x0, x1, y0, y1, h0 - overlap_base, stem_top)
    cx = 0.5 * (x0 + x1)
    cy = 0.5 * (y0 + y1)
    wx, wy = x1 - x0, y1 - y0
    cap = (
        cq.Workplane("XY")
        .workplane(offset=stem_top - 0.04)
        .center(cx, cy)
        .rect(wx, wy)
        .workplane(offset=ch + 0.04)
        .rect(wx - 2.0 * ch, wy - 2.0 * ch)
        .loft(ruled=True)
    )
    return base.union(cap)


# ==============================================================================
# PART 1: tower_body  (Printed X = 0 back book-contact face down: u=Y, v=Z, h=X)
# Bed->Assembled transform: Rx(+90) then Rz(+90) => (u, v, h) -> (h, u, v) = (X, Y, Z)
# ==============================================================================
def build_tower_body():
    parts = []

    # 1. Stepped cellular Art Deco tower legs across 4 tiers (starting on h = 0)
    # Tier definition: (z0, z1, [(half_width_y, h_max), ...])
    tiers = [
        (15.0, 66.0, [(6.0, 5.5), (4.4, 10.5), (2.7, 14.4)]),
        (66.0, 106.0, [(5.4, 4.8), (4.0, 9.2), (2.3, 12.8)]),
        (106.0, 142.0, [(4.8, 4.2), (3.5, 8.0), (1.9, 11.4)]),
        (142.0, 173.0, [(4.2, 3.8), (3.0, 7.2), (1.6, 10.2)]),
    ]
    for sy in (-1.0, 1.0):
        cy = sy * TOWER_CTR_Y
        for z0, z1, ribs in tiers:
            for hw, h1 in ribs:
                parts.append(box_mm(cy - hw, cy + hw, z0, z1, 0.0, h1))

        # Horizontal Art Deco belt moldings between tiers (zero overhang in +h)
        for bz, hw, h1 in [(64.8, 6.4, 11.2), (104.8, 5.8, 9.8), (140.8, 5.2, 8.6)]:
            parts.append(box_mm(cy - hw, cy + hw, bz, bz + 1.5, 0.0, h1))

        # Sculpted Art Deco cable-saddle bracket at Tier 4 (hosts upper span tenon)
        parts.append(box_mm(cy - 3.9, cy + 4.3, 165.0, 173.5, 0.0, 11.6))

        # Lower truss-receptor boss at Tier 1 (hosts lower truss tenon; clears deck)
        # Keep inside face at |Y| = 19.0 so deck tongue (|Y|<=13.8) stays completely clear!
        y_in = sy * 19.0
        y_out = sy * 27.2
        parts.append(
            box_mm(min(y_in, y_out), max(y_in, y_out), 36.8, 49.4, 0.0, 15.4)
        )

        # Sculpted Art Deco cable-saddle crown (Z = 173.0 .. 180.0, stepped spire)
        parts.append(box_mm(cy - 4.4, cy + 4.4, 173.0, 175.4, 0.0, 10.8))
        parts.append(box_mm(cy - 3.3, cy + 3.3, 175.4, 178.0, 0.0, 8.6))
        parts.append(box_mm(cy - 1.9, cy + 1.9, 178.0, TOWER_H, 0.0, 6.4))

        # Bottom interlocking dovetail tenon (Z = 3.5 .. 16.0)
        # Flush on h = 0.0 (width 6.8 mm in Y), flaring cleanly outward in Y as h rises to 9.5 mm (7.2 deg -> 0 overhang!)
        w0 = 3.4   # half-width at h = 0
        w1 = 4.6   # half-width at h = 9.5
        tenon_main = (
            cq.Workplane("XY")
            .workplane(offset=0.0)
            .center(cy, 10.0)
            .rect(2.0 * w0, 12.0)
            .workplane(offset=9.5)
            .rect(2.0 * w1, 12.0)
            .loft(ruled=True)
        )
        tenon_tip = (
            cq.Workplane("XY")
            .workplane(offset=0.0)
            .center(cy, 3.85)
            .rect(2.0 * (w0 - 0.35), 0.7)
            .workplane(offset=9.0)
            .rect(2.0 * (w1 - 0.35), 0.7)
            .loft(ruled=True)
        )
        parts.append(tenon_main)
        parts.append(tenon_tip)

        # Horizontal crush ribs along h (X assembled, 0-deg overhang in print space!)
        # 3 ribs per ±Y dovetail side face perpendicular to -Z drop-in -> firm glue-free grip
        for rz in (6.8, 10.2, 13.6):
            for sgn in (-1.0, 1.0):
                # Trapezoidal rib profile in (Y, Z) extruded along h from 0.0 to 9.4 (matching flare!)
                bw = 1.40  # base height in Z
                cw = 0.40  # flat crest height in Z
                y0_b = cy + sgn * (w0 - 0.08)
                y0_t = cy + sgn * (w0 + RIB_PROUD)
                y1_b = cy + sgn * (w1 - 0.08)
                y1_t = cy + sgn * (w1 + RIB_PROUD)
                pts_h0 = [
                    (y0_b, rz - bw / 2.0),
                    (y0_t, rz - cw / 2.0),
                    (y0_t, rz + cw / 2.0),
                    (y0_b, rz + bw / 2.0),
                ]
                pts_h1 = [
                    (y1_b, rz - bw / 2.0),
                    (y1_t, rz - cw / 2.0),
                    (y1_t, rz + cw / 2.0),
                    (y1_b, rz + bw / 2.0),
                ]
                if sgn < 0:
                    pts_h0 = list(reversed(pts_h0))
                    pts_h1 = list(reversed(pts_h1))
                rib = (
                    cq.Workplane("XY")
                    .workplane(offset=0.0)
                    .polyline(pts_h0)
                    .close()
                    .workplane(offset=9.3)
                    .polyline(pts_h1)
                    .close()
                    .loft(ruled=True)
                )
                parts.append(rib)

    # 2. Portal Cross-Struts: 1 sub-deck + 4 progressively stepped above-deck Art Deco struts
    # Sub-deck strut (Z = 41.0..48.0, flush out to h=15.55 matching span frame & deck front abutment!)
    parts.append(box_mm(-19.5, 19.5, 41.0, 48.0, 0.0, 15.55))

    # Top-open deck mounting saddle: back stop wall (h = 0..5.0) + extended abutment cheek walls
    # Cheek walls run all the way out to h = 15.55 (|Y| in [14.10, 21.35], Z = 48.0..52.2)
    # completely eliminating the old XY corner hole between tower_body and roadway_deck!
    parts.append(box_mm(-19.5, 19.5, 47.8, 52.6, 0.0, 5.0))
    for sy in (-1.0, 1.0):
        yi, yo = sy * (14.0 + RADIAL_CLEAR), sy * 19.5
        parts.append(box_mm(min(yi, yo), max(yi, yo), 47.8, 52.4, 0.0, 15.55))
        # Upper outer corner abutment fill (closes |Y|=19.5..21.35, Z=48.1..52.2, X=0..15.55; clear of lo_sock!)
        ya, yb = sy * 19.3, sy * 21.35
        parts.append(box_mm(min(ya, yb), max(ya, yb), 48.1, 52.2, 0.0, 15.55))

    # 4 progressively stepped above-deck Deco portal struts (openings 30.5 -> 23.0 -> 18.0 -> 14.0 mm)
    struts = [
        (82.5, 90.0, 18.0, 8.6),
        (113.0, 120.0, 18.6, 7.6),
        (138.0, 144.5, 19.2, 6.8),
        (158.5, 164.5, 19.8, 6.2),
    ]
    for z0, z1, y_span, h_strut in struts:
        # Main strut bar
        parts.append(box_mm(-y_span, y_span, z0, z1, 0.0, h_strut))
        # Raised horizontal Deco fascia molding bands on front (+h) face
        zc = 0.5 * (z0 + z1)
        parts.append(box_mm(-y_span, y_span, zc - 2.1, zc - 0.6, h_strut - 0.2, h_strut + 1.1))
        parts.append(box_mm(-y_span, y_span, zc + 0.6, zc + 2.1, h_strut - 0.2, h_strut + 1.1))
        # Center vertical Deco keystone rib (flush from h = 0.0 -> zero overhangs!)
        parts.append(box_mm(-1.6, 1.6, z0 - 0.5, z1 + 0.5, 0.0, h_strut + 1.3))
        # 45-deg inner corner haunches (XY triangles on bed -> 0 deg overhang!)
        for sy in (-1.0, 1.0):
            y_leg = sy * (17.3 if z0 < 100 else (17.9 if z0 < 145 else 18.5))
            haunch_pts = [
                (y_leg, z0 + 0.3),
                (y_leg - sy * 3.0, z0 + 0.3),
                (y_leg, z0 - 2.9),
            ]
            parts.append(xy_poly_extrude(haunch_pts, 0.0, h_strut - 0.8))

    # 3. Below-deck gusseted X-brace (embedded inside legs to ±18.8 mm, Z = 15.0 .. 41.4)
    xbrace_bars = [
        [(-18.8, 15.0), (-15.0, 15.0), (18.8, 41.4), (15.0, 41.4)],
        [(15.0, 15.0), (18.8, 15.0), (-15.0, 41.4), (-18.8, 41.4)],
    ]
    for pts in xbrace_bars:
        parts.append(xy_poly_extrude(pts, 0.0, 6.8))
    # Octagonal central gusset plate at crossing (Y=0, Z=28.1)
    gusset = (
        cq.Workplane("XY")
        .workplane(offset=0.0)
        .center(0.0, 28.1)
        .polygon(8, 8.6)
        .extrude(8.2)
    )
    parts.append(gusset)

    solid = parts[0]
    for p in parts[1:]:
        solid = solid.union(p)

    # 4. Cut blind +h mounting sockets for span_frame_L and span_frame_R
    # Glue-free tolerances: RADIAL_CLEAR (0.10 mm/side), AXIAL_CLEAR (0.30 mm bottom margin)
    for sy in (-1.0, 1.0):
        # Upper cable pocket: tenon |Y| in [21.4, 25.0], Z in [166.5, 171.9], X in [5.2, 12.4]
        y_a = sy * (21.4 - RADIAL_CLEAR)
        y_b = sy * (25.0 + RADIAL_CLEAR)
        up_sock = box_mm(min(y_a, y_b), max(y_a, y_b), 166.5 - RADIAL_CLEAR, 171.9 + RADIAL_CLEAR, 5.2 - AXIAL_CLEAR, 13.0)
        solid = solid.cut(up_sock)

        # Lower truss pocket: tenon |Y| in [21.6, 25.0], Z in [38.2, 47.8], X in [8.0, 16.2]
        y_la = sy * (21.6 - RADIAL_CLEAR)
        y_lb = sy * (25.0 + RADIAL_CLEAR)
        lo_sock = box_mm(min(y_la, y_lb), max(y_la, y_lb), 38.2 - RADIAL_CLEAR, 47.8 + RADIAL_CLEAR, 8.0 - AXIAL_CLEAR, 16.5)
        solid = solid.cut(lo_sock)

    return solid


# ==============================================================================
# PART 2: tower_base  (Printed Z = 0 bottom shelf face down: u=X, v=Y, h=Z)
# Bed->Assembled transform: identity (u, v, h) = (X, Y, Z)
# ==============================================================================
def build_tower_base(with_foot=True):
    parts = []

    # 1. Optional monolithic 2.0 mm slim foot (X in [-58.0, 0.0], Y in [-29.0, +29.0], Z in [0.0, 2.0])
    if with_foot:
        foot = box_mm(-FOOT_LEN, 0.5, -29.0, 29.0, 0.0, FOOT_T)
        # 1.0 mm 45-deg slide-on leading ramp at X = -58.0
        ramp_cut = (
            cq.Workplane("XZ")
            .polyline([(-FOOT_LEN - 0.5, FOOT_T + 0.5), (-FOOT_LEN - 0.5, FOOT_T - 1.0), (-FOOT_LEN + 1.0, FOOT_T + 0.5)])
            .close()
            .extrude(62.0)
            .translate((0.0, 31.0, 0.0))
        )
        # Wait: Workplane("XZ") normal is -Y, so extruding +62 goes along -Y! Translate +31 covers Y in [-31, +31].
        foot = foot.cut(ramp_cut)
        parts.append(foot)

        # 1.4 mm stress-relief fillet at inside foot-to-plinth root (X=0, Z=2.0)
        fillet_wedge = (
            cq.Workplane("XZ")
            .polyline([(0.2, FOOT_T - 0.2), (-1.4, FOOT_T), (0.2, FOOT_T + 1.4)])
            .close()
            .extrude(58.0)
            .translate((0.0, 29.0, 0.0))
        )
        parts.append(fillet_wedge)

    # 2. 3-Step Art Deco concrete plinth & dual pier pedestals (X >= 0)
    # Tier 1 lower plinth slab across full bridge width (X in [0, 19.5], |Y| <= 29.5, Z = 0..5.5)
    parts.append(box_mm(0.0, 19.5, -PLINTH_W / 2.0, PLINTH_W / 2.0, 0.0, 5.5))
    # Central lowered concrete sill (X in [0, 14.5], |Y| <= 15.0, Z = 5.5..8.5)
    parts.append(box_mm(0.0, 14.5, -15.0, 15.0, 5.5, 8.5))

    # Tier 2 & Tier 3 stepped pedestals under each tower leg
    for sy in (-1.0, 1.0):
        # Tier 2: |Y| in [14.5, 29.3], X in [0, 18.2], Z = 5.5..11.0
        y2a, y2b = sy * 14.5, sy * 29.3
        parts.append(box_mm(0.0, 18.2, min(y2a, y2b), max(y2a, y2b), 5.5, 11.0))
        # Tier 3: |Y| in [15.0, 29.1], X in [0, 17.4], Z = 11.0..15.0
        y3a, y3b = sy * 15.0, sy * 29.1
        parts.append(box_mm(0.0, 17.4, min(y3a, y3b), max(y3a, y3b), 11.0, 15.0))

    solid = parts[0]
    for p in parts[1:]:
        solid = solid.union(p)

    # 3. Cut dual vertical interlocking dovetail sockets (Z = 3.2..15.0)
    # Mate with tower_body tenons (w0 = 3.4 at X=0 -> w1 = 4.6 at X=9.5) + horizontal crush ribs (0.16 proud).
    # Base clearance = RADIAL_CLEAR (0.10 mm/side) -> net crush-rib engagement = 0.06 mm/side!
    for sy in (-1.0, 1.0):
        cy = sy * TOWER_CTR_Y
        sw0 = 3.4 + RADIAL_CLEAR
        sw1 = 4.6 + RADIAL_CLEAR
        pts_dovetail = [
            (-0.3, cy - (sw0 - 0.038)),
            (9.5 + RADIAL_CLEAR, cy - sw1),
            (9.5 + RADIAL_CLEAR, cy + sw1),
            (-0.3, cy + (sw0 - 0.038)),
        ]
        sock = xy_poly_extrude(pts_dovetail, 3.5 - AXIAL_CLEAR, 15.4)
        solid = solid.cut(sock)

        # Upward-facing 45-deg funnel chamfer at Z = 14.3 .. 15.0 (nz > 0 -> 0 overhang!)
        pts_chamfer_bot = pts_dovetail
        pts_chamfer_top = [
            (-0.3, cy - (sw0 - 0.038 + 0.70)),
            (9.5 + RADIAL_CLEAR + 0.70, cy - (sw1 + 0.70)),
            (9.5 + RADIAL_CLEAR + 0.70, cy + (sw1 + 0.70)),
            (-0.3, cy + (sw0 - 0.038 + 0.70)),
        ]
        funnel = (
            cq.Workplane("XY")
            .workplane(offset=14.3)
            .polyline(pts_chamfer_bot)
            .close()
            .workplane(offset=0.7)
            .polyline(pts_chamfer_top)
            .close()
            .loft(ruled=True)
        )
        solid = solid.cut(funnel)

    return solid


# ==============================================================================
# PART 3 & 4: span_frame_L & span_frame_R
# Printed outer face (|Y| = 25.0) down on bed: h = 25.0 - |Y| (0..4.8 mm).
#   side == "L" (+Y = 25 - h): u = +X, v = Z  -> Bed->Asm: Rx(+90), tr(0, +25, 0)
#   side == "R" (-Y = h - 25): u = -X, v = Z  -> Bed->Asm: Rx(+90) then Rz(180), tr(0, -25, 0)
# ==============================================================================
def build_span_frame(side="L"):
    assert side in ("L", "R")
    sx = 1.0 if side == "L" else -1.0

    def map_u(x0, x1):
        u0, u1 = sx * x0, sx * x1
        return min(u0, u1), max(u0, u1)

    def box_uvh(x0, x1, z0, z1, h0, h1):
        u0, u1 = map_u(x0, x1)
        return box_mm(u0, u1, z0, z1, h0, h1)

    def poly_uvh(pts_xz, h0, h1):
        pts = [(sx * x, z) for (x, z) in pts_xz]
        if sx < 0:
            pts = list(reversed(pts))
        return xy_poly_extrude(pts, h0, h1)

    parts = []

    # 1. Parabolic Main Cable (5.0 mm wide base h=0..2.6 -> 42-deg chamfer loft to 1.6 mm crest h=4.6)
    xs = [11.4 + i * (106.2 - 11.4) / 31.0 for i in range(32)]
    pts = [(x, cable_z(x)) for x in xs]

    def cable_wire(half_w):
        upper, lower = [], []
        for i, (x, z) in enumerate(pts):
            if i == 0:
                dx, dz = pts[1][0] - x, pts[1][1] - z
            elif i == len(pts) - 1:
                dx, dz = x - pts[i - 1][0], z - pts[i - 1][1]
            else:
                dx, dz = pts[i + 1][0] - pts[i - 1][0], pts[i + 1][1] - pts[i - 1][1]
            ln = math.hypot(dx, dz)
            nx, nz = -dz / ln, dx / ln
            upper.append((sx * (x + half_w * nx), z + half_w * nz))
            lower.append((sx * (x - half_w * nx), z - half_w * nz))
        poly = upper + list(reversed(lower))
        if sx < 0:
            poly = list(reversed(poly))
        return poly

    cable_base = (
        cq.Workplane("XY").workplane(offset=0.0).polyline(cable_wire(2.5)).close().extrude(2.6)
    )
    cable_crest = (
        cq.Workplane("XY")
        .workplane(offset=2.55)
        .polyline(cable_wire(2.5))
        .close()
        .workplane(offset=2.05)
        .polyline(cable_wire(0.8))
        .close()
        .loft(ruled=True)
    )
    cable_clip = box_uvh(11.8, 105.8, 50.0, 178.0, -0.5, 6.0)
    parts.append(cable_base.intersect(cable_clip))
    parts.append(cable_crest.intersect(cable_clip))

    # 2. Raised 45-deg beveled Cast-Steel Cable-Band Collars + 11 Slender 2.0 mm Hangers
    for hx in HANGER_XS:
        cz = cable_z(hx)
        dx = 0.5
        dz = cable_z(hx + 0.25) - cable_z(hx - 0.25)
        ln = math.hypot(dx, dz)
        tx, tz = dx / ln, dz / ln
        nx, nz = -tz, tx

        def band_poly(bw, bh):
            p = [
                (hx - bw * tx + bh * nx, cz - bw * tz + bh * nz),
                (hx + bw * tx + bh * nx, cz + bw * tz + bh * nz),
                (hx + bw * tx - bh * nx, cz + bw * tz - bh * nz),
                (hx - bw * tx - bh * nx, cz - bw * tz - bh * nz),
            ]
            pts_u = [(sx * px, pz) for (px, pz) in p]
            if sx < 0:
                pts_u = list(reversed(pts_u))
            return pts_u

        parts.append(
            cq.Workplane("XY").workplane(offset=0.0).polyline(band_poly(1.45, 3.1)).close().extrude(3.0)
        )
        parts.append(
            cq.Workplane("XY")
            .workplane(offset=2.95)
            .polyline(band_poly(1.45, 3.1))
            .close()
            .workplane(offset=2.05)
            .polyline(band_poly(0.95, 1.4))
            .close()
            .loft(ruled=True)
        )

        # Slender 2.0 mm hanger rod (h = 0..3.0, Z = 48.0 .. cz)
        parts.append(box_uvh(hx - 1.0, hx + 1.0, 48.0, cz, 0.0, 3.0))

    # 3. 1:1 Aligned Vertical-Post + Alternating-Diagonal Stiffening Truss (Z = 38.0 .. 48.2, X >= 15.6)
    parts.append(box_uvh(15.6, 105.8, 38.0, 39.8, 0.0, 3.4))   # bottom chord
    parts.append(box_uvh(15.6, 105.8, 46.4, 48.2, 0.0, 3.4))   # top chord
    for idx, hx in enumerate(HANGER_XS):
        parts.append(box_uvh(hx - 1.0, hx + 1.0, 39.5, 47.0, 0.0, 3.4))
        if idx < len(HANGER_XS) - 1:
            nx_h = HANGER_XS[idx + 1]
            if idx % 2 == 0:
                diag_pts = [
                    (hx - 0.9, 46.8), (hx + 0.9, 46.8),
                    (nx_h + 0.9, 39.4), (nx_h - 0.9, 39.4),
                ]
            else:
                diag_pts = [
                    (hx - 0.9, 39.4), (hx + 0.9, 39.4),
                    (nx_h + 0.9, 46.8), (nx_h - 0.9, 46.8),
                ]
            parts.append(poly_uvh(diag_pts, 0.0, 3.2))

    # Inner & outer end gusset walls closing the first & last partial bays cleanly
    parts.append(box_uvh(15.6, 17.5, 38.0, 52.2, 0.0, 3.4))
    parts.append(box_uvh(100.0, 105.8, 38.0, 52.2, 0.0, 3.4))

    # 4. Outer Roadway Fascia + Continuous Inner Deck-Support Ledge (flush at Z=48.0 -> zero vertical rock!)
    parts.append(box_uvh(15.6, 105.8, 48.0, 52.2, 0.0, 3.4))
    parts.append(box_uvh(16.0, 105.6, 46.4, 48.0, 0.0, 4.8))

    # 5. 1:1 Hanger-Aligned Open Art Deco Parapet Railing (Z = 52.2 .. 56.6, h = 0..3.4)
    parts.append(box_uvh(15.6, 105.8, 54.8, 56.6, 0.0, 3.4))   # continuous handrail
    for px in [16.5] + HANGER_XS + [104.9]:
        parts.append(box_uvh(px - 0.9, px + 0.9, 52.0, 55.2, 0.0, 3.4))

    # 6. Four Flush-on-Bed (h = 0..3.6) Beveled Key Tenons + Horizontal Crush Ribs (0-deg overhang!)
    def tenon_uvh(x0, x1, z0, z1, h1):
        u0, u1 = map_u(x0, x1)
        return beveled_tenon_xy(u0, u1, z0, z1, 0.0, h1, ch=TIP_CHAMFER, overlap_base=0.0)

    def add_tenon_crush_ribs(x_a, x_b, z0, z1, h_top, is_tower_side=True):
        """
        Add gentle trapezoidal crush ribs (0.16 mm proud -> 0.06 mm net press interference):
          - Axial ribs along X on the flat +h inner face (bite the inner Y wall of both tower & pylon!)
          - Side ribs on ±Z edges (bite top/bottom Z walls inside the rectangular tower pockets)
        All extruded straight up along +h from the bed -> 0.0 deg overhang!
        """
        u0, u1 = map_u(x_a, x_b)
        rib_h_len = h_top - TIP_CHAMFER - 0.15
        # Side ribs on ±Z edges (only needed for tower flat-roof pockets; pylon has 41-deg gable roof)
        if is_tower_side:
            cx_list = [x_a + 0.35 * (x_b - x_a), x_a + 0.68 * (x_b - x_a)]
            for rx in cx_list:
                ur = sx * rx
                for sz in (-1.0, 1.0):
                    zb = z1 - 0.08 if sz > 0 else z0 + 0.08
                    zt = z1 + RIB_PROUD if sz > 0 else z0 - RIB_PROUD
                    pts_r = [
                        (ur - 0.65, zb),
                        (ur - 0.20, zt),
                        (ur + 0.20, zt),
                        (ur + 0.65, zb),
                    ]
                    if sz < 0:
                        pts_r = list(reversed(pts_r))
                    parts.append(xy_poly_extrude(pts_r, 0.0, rib_h_len))
        # Horizontal inner-face (+h) friction ribs running parallel to -X insertion
        # (bites the vertical inner |Y| wall of EVERY pocket, including gable-roof pylon pockets!)
        z_mid = 0.5 * (z0 + z1)
        dz_span = z1 - z0
        rib_zs = [z0 + 0.28 * dz_span, z0 + 0.72 * dz_span] if dz_span < 7.0 else [z0 + 0.22 * dz_span, z_mid, z0 + 0.78 * dz_span]
        for rz in rib_zs:
            # 3D wedge along +h with 45-deg tip lead-in (zero bed overhang!)
            r_u0 = u0 + (TIP_CHAMFER + 0.15 if sx > 0 else 0.20)
            r_u1 = u1 - (0.20 if sx > 0 else TIP_CHAMFER + 0.15)
            if r_u1 - r_u0 > 1.2:
                parts.append(
                    cq.Workplane("XY")
                    .workplane(offset=h_top - 0.15)
                    .center(0.5 * (r_u0 + r_u1), rz)
                    .rect(r_u1 - r_u0, 1.05)
                    .workplane(offset=RIB_PROUD + 0.15)
                    .rect(r_u1 - r_u0 - 0.40, 0.36)
                    .loft(ruled=True)
                )

    # Tower upper cable tenon (bridges cleanly into cable at X=11.8..12.4)
    parts.append(tenon_uvh(5.2, 12.4, 166.5, 171.9, 3.6))
    add_tenon_crush_ribs(5.4, 10.6, 166.5, 171.9, 3.6, is_tower_side=True)
    # Tower lower truss tenon (bridges into truss end block at X=15.6..16.2)
    parts.append(tenon_uvh(8.0, 16.2, 38.2, 47.8, 3.4))
    add_tenon_crush_ribs(8.2, 14.4, 38.2, 47.8, 3.4, is_tower_side=True)
    # Pylon upper cable tenon (bridges into cable at X=105.0..105.8)
    parts.append(tenon_uvh(105.0, 111.8, 57.5, 62.3, 3.6))
    add_tenon_crush_ribs(106.4, 111.5, 57.5, 62.3, 3.6, is_tower_side=False)
    # Pylon lower truss tenon (bridges into truss end block at X=105.0..105.8)
    parts.append(tenon_uvh(105.0, 111.8, 38.2, 47.8, 3.4))
    add_tenon_crush_ribs(106.4, 111.5, 38.2, 47.8, 3.4, is_tower_side=False)

    solid = parts[0]
    for p in parts[1:]:
        solid = solid.union(p)
    return solid


# ==============================================================================
# PART 5: anchorage_pylon  (Printed Z = 0 bottom shelf face down: u=X, v=Y, h=Z)
# Bed->Assembled transform: identity (u, v, h) = (X, Y, Z)
# ==============================================================================
def build_anchorage_pylon():
    parts = []

    # 1. Stepped Art Deco concrete plinth (X in [104, 134], |Y| <= 29.0, Z = 0..10)
    parts.append(box_mm(104.0, 134.0, -29.0, 29.0, 0.0, 5.5))
    parts.append(box_mm(104.5, 133.5, -28.5, 28.5, 5.5, 10.0))

    # 2. Vertically fluted Deco concrete shaft (Z = 10..48.0 -> clean saddle floor for Z=48.0 deck!)
    parts.append(box_mm(106.0, 132.0, -27.2, 27.2, 10.0, 48.0))
    # Vertical Art Deco exterior pilasters on ±Y sides & +X front wall (step strictly inward from Z=10 plinth -> 0 overhang!)
    for sy in (-1.0, 1.0):
        for px0, px1 in [(107.0, 112.0), (114.5, 119.5), (122.0, 127.0)]:
            ya, yb = sy * 27.0, sy * 28.2
            parts.append(box_mm(px0, px1, min(ya, yb), max(ya, yb), 10.0, 48.2))
    for py0, py1 in [(-23.0, -18.5), (-14.5, -10.5), (-3.5, 3.5), (10.5, 14.5), (18.5, 23.0)]:
        parts.append(box_mm(131.8, 133.2, py0, py1, 10.0, 46.5))

    # 3. Terraced upper Deco side buttresses flanking deck seat (|Y| in [17.5, 27.2], strictly inside shaft!)
    for sy in (-1.0, 1.0):
        ya, yb = sy * 17.5, sy * 27.2
        # Tier A (Z = 48.0 .. 58.0, X = 106.0 .. 129.0)
        parts.append(box_mm(106.0, 129.0, min(ya, yb), max(ya, yb), 48.0, 58.0))
        # Tier B (Z = 58.0 .. 64.0, X = 107.0 .. 124.0, |Y| in [18.2, 26.4])
        ya2, yb2 = sy * 18.2, sy * 26.4
        parts.append(box_mm(107.0, 124.0, min(ya2, yb2), max(ya2, yb2), 58.0, 64.0))
        # Tier C crown (Z = 64.0 .. 68.0, X = 108.5 .. 119.5, |Y| in [19.2, 25.4])
        ya3, yb3 = sy * 19.2, sy * 25.4
        parts.append(box_mm(108.5, 119.5, min(ya3, yb3), max(ya3, yb3), 64.0, 68.0))

    # Rear Deco parapet end-wall behind roadway deck saddle seat (X in [124.0, 130.5], Z = 48..55)
    parts.append(box_mm(124.0, 130.5, -18.0, 18.0, 48.0, 54.5))
    parts.append(box_mm(124.5, 129.5, -12.0, 12.0, 54.5, 57.5))

    # Front (-X) return cheeks turning the pylon saddle into a strictly 4-SIDED enclosed pocket!
    # Sits solidly on the 2.5 mm pylon front wall (X=106.0..108.5), flanking a centered roadway throat (|Y|<=11.20).
    for sy in (-1.0, 1.0):
        yf0, yf1 = sy * 11.20, sy * 17.65
        parts.append(box_mm(106.0, 108.40, min(yf0, yf1), max(yf0, yf1), 48.0, 52.2))

    solid = parts[0]
    for p in parts[1:]:
        solid = solid.union(p)

    # 4. Cut 41.3-deg Corbeled Art Deco Arched Roadway Portal through X (strictly < 45 deg -> 0 overhang!)
    # Half-width = 11.0 mm, walls Z = 0..19.0, gable apex Z = 31.5 (rise = 12.5 => atan(11.0/12.5) = 41.3 deg)
    portal_pts = [
        (-11.0, -0.5),
        (11.0, -0.5),
        (11.0, 19.0),
        (0.0, 31.5),
        (-11.0, 19.0),
    ]
    portal_cut = (
        cq.Workplane("YZ")
        .workplane(offset=102.0)
        .polyline(portal_pts)
        .close()
        .extrude(34.0)
    )
    solid = solid.cut(portal_cut)

    # 5. Cut top-open sealed M8/M10 Steel-Nut Ballast Bay (X in [108.5, 122.5], |Y| <= 14.5, Z = 34.5..48.5)
    ballast_bay = box_mm(108.5, 122.5, -14.5, 14.5, 34.5, 48.5)
    solid = solid.cut(ballast_bay)

    # 6. Cut four -X horizontal pockets with 41-deg pitched triangular gable roofs (0.0000 mm^2 overhang!)
    # Glue-free tolerances: RADIAL_CLEAR (0.10 mm/side in Y), AXIAL_CLEAR (0.30 mm bottom margin)
    for sy in (-1.0, 1.0):
        # Upper cable pocket: tenon |Y| in [21.4, 25.0], Z in [57.5, 62.3], X in [105.0, 111.8]
        yc_in, yc_out = sy * (21.4 - RADIAL_CLEAR), sy * (25.0 + RADIAL_CLEAR)
        yc_lo, yc_hi = min(yc_in, yc_out), max(yc_in, yc_out)
        yc_mid = 0.5 * (yc_lo + yc_hi)  # hw = 1.9 mm, rise = 2.2 mm -> 40.8 deg from vertical!
        cable_pkt_pts = [
            (yc_lo, 57.5 - RADIAL_CLEAR),
            (yc_hi, 57.5 - RADIAL_CLEAR),
            (yc_hi, 62.3 + RADIAL_CLEAR),
            (yc_mid, 62.3 + RADIAL_CLEAR + 2.2),
            (yc_lo, 62.3 + RADIAL_CLEAR),
        ]
        c_pkt = (
            cq.Workplane("YZ")
            .workplane(offset=104.5)
            .polyline(cable_pkt_pts)
            .close()
            .extrude((111.8 + AXIAL_CLEAR) - 104.5)
        )
        solid = solid.cut(c_pkt)

        # Lower truss pocket: tenon |Y| in [21.6, 25.0], Z in [38.2, 47.8], X in [105.0, 111.8]
        yt_in, yt_out = sy * (21.6 - RADIAL_CLEAR), sy * (25.0 + RADIAL_CLEAR)
        yt_lo, yt_hi = min(yt_in, yt_out), max(yt_in, yt_out)
        yt_mid = 0.5 * (yt_lo + yt_hi)  # hw = 1.8 mm, rise = 2.1 mm -> 40.6 deg from vertical!
        truss_pkt_pts = [
            (yt_lo, 38.2 - RADIAL_CLEAR),
            (yt_hi, 38.2 - RADIAL_CLEAR),
            (yt_hi, 47.8 + RADIAL_CLEAR),
            (yt_mid, 47.8 + RADIAL_CLEAR + 2.1),
            (yt_lo, 47.8 + RADIAL_CLEAR),
        ]
        t_pkt = (
            cq.Workplane("YZ")
            .workplane(offset=104.5)
            .polyline(truss_pkt_pts)
            .close()
            .extrude((111.8 + AXIAL_CLEAR) - 104.5)
        )
        solid = solid.cut(t_pkt)

    return solid


# ==============================================================================
# PART 6: roadway_deck  (Printed bottom Z = 48.0 down on PEI: u=X, v=Y, h=Z-48.0)
# Bed->Assembled transform: identity + translate(0, 0, DECK_Z)
# ==============================================================================
def build_roadway_deck():
    parts = []
    DECK_GAP = 0.08          # uniform tight snug clearance per side on tower & 4-sided pylon pocket
    DECK_RIB_PROUD = 0.14    # 0.06 mm net crush bite against 0.08 mm wall clearance

    # Main deck slab between tower abutment (X=15.55) and pylon front face (X=106.00)
    parts.append(box_mm(15.65, 105.92, -21.50, 21.50, 0.0, DECK_THK))
    # Solid tower mounting tongue (3-sided snug fit inside tower cheeks ±14.10 and back wall X=5.00)
    parts.append(box_mm(5.10, 15.80, -14.02, 14.02, 0.0, DECK_THK))
    # Narrowed roadway throat passing cleanly through the pylon's front return cheeks (|Y|<=11.20)
    parts.append(box_mm(105.60, 108.60, -11.12, 11.12, 0.0, DECK_THK))
    # Strictly 4-SIDED snug pylon anchor block (enclosed on -X=108.40, +X=124.00, ±Y=17.50)
    parts.append(box_mm(108.40 + DECK_GAP, 124.00 - DECK_GAP, -(17.50 - DECK_GAP), 17.50 - DECK_GAP, 0.0, DECK_THK))

    # Vertical-extruded friction crush ribs (0-deg overhang, 0.06 mm net bite)
    def add_y_ribs(xs, y_abs, proud):
        for rx in xs:
            for sy in (-1.0, 1.0):
                yb = sy * (y_abs - 0.08)
                yt = sy * (y_abs + proud)
                pts_r = [(rx - 0.65, yb), (rx - 0.20, yt), (rx + 0.20, yt), (rx + 0.65, yb)]
                if sy < 0:
                    pts_r = list(reversed(pts_r))
                parts.append(xy_poly_extrude(pts_r, 0.0, DECK_THK))

    def add_x_ribs(ys, x_abs, dir_x, proud):
        for ry in ys:
            xb = x_abs - dir_x * 0.08
            xt = x_abs + dir_x * proud
            pts_r = [(xb, ry - 0.65), (xt, ry - 0.20), (xt, ry + 0.20), (xb, ry + 0.65)]
            if dir_x < 0:
                pts_r = list(reversed(pts_r))
            parts.append(xy_poly_extrude(pts_r, 0.0, DECK_THK))

    add_y_ribs([7.4, 10.5, 13.6], 14.02, DECK_RIB_PROUD)                # Tower cheeks (±14.10)
    add_y_ribs([26.0, 48.0, 72.0, 94.0], 21.50, RIB_PROUD)              # Span frames (±21.60)
    add_y_ribs([112.5, 119.5], 17.50 - DECK_GAP, DECK_RIB_PROUD)        # Pylon ±Y walls (±17.50)
    add_x_ribs([-7.0, 7.0], 124.00 - DECK_GAP, +1.0, DECK_RIB_PROUD)    # Pylon +X rear parapet (124.00)
    add_x_ribs([-14.2, 14.2], 108.40 + DECK_GAP, -1.0, DECK_RIB_PROUD)  # Pylon -X front cheeks (108.40)

    # Raised Golden Gate architectural deck surface details (zero overhang, crisp top face)
    for sy in (-1.0, 1.0):
        ya, yb = sy * 17.5, sy * 21.50
        parts.append(box_mm(15.65, 105.92, min(ya, yb), max(ya, yb), DECK_THK - 0.1, DECK_THK + 0.8))

    # Continuous center roadway zipper median (runs cleanly through pylon throat!)
    parts.append(box_mm(5.10, 123.92, -0.9, 0.9, DECK_THK - 0.1, DECK_THK + 1.1))

    # Dashed embossed lane dividers (4 lanes per side, 0.45 mm relief)
    for x0 in range(18, 104, 12):
        for ly in (-8.5, 8.5):
            parts.append(box_mm(float(x0), float(x0 + 6.0), ly - 0.35, ly + 0.35, DECK_THK - 0.1, DECK_THK + 0.45))

    solid = parts[0]
    for p in parts[1:]:
        solid = solid.union(p)
    return solid


# ==============================================================================
# Coordinate Mapping Helper & Plate Nesting (All 6 Parts on 1 P2S 256x256 Plate)
# ==============================================================================
def place_bed(solid, rot_deg, tx, ty):
    s = solid.rotate((0, 0, 0), (0, 0, 1), rot_deg)
    bb = s.val().BoundingBox()
    return s.translate((tx - bb.xmin, ty - bb.ymin, -bb.zmin))


def place_in_bounds(solid, rot_deg, xmin=None, xmax=None, ymin=None, ymax=None):
    s = solid.rotate((0, 0, 0), (0, 0, 1), rot_deg)
    bb = s.val().BoundingBox()
    dx = (xmin - bb.xmin) if xmin is not None else (xmax - bb.xmax)
    dy = (ymin - bb.ymin) if ymin is not None else (ymax - bb.ymax)
    return s.translate((dx, dy, -bb.zmin))


def verify_min_gap_2d(stl_path):
    m = trimesh.load(stl_path)
    shells = m.split(only_watertight=False)
    min_gap = 1e9
    for i in range(len(shells)):
        tree_i = cKDTree(shells[i].vertices[:, :2])
        for j in range(i + 1, len(shells)):
            d, _ = tree_i.query(shells[j].vertices[:, :2])
            g = float(d.min())
            if g < min_gap:
                min_gap = g
    return min_gap


def build_p2s_plates(parts_dict):
    tb = parts_dict["tower_body"]       # ~57 x 176.5
    base = parts_dict["tower_base"]     # ~77.5 x 59.0
    sf_l = parts_dict["span_frame_L"]   # ~106.6 x 134.0
    sf_r = parts_dict["span_frame_R"]   # ~106.6 x 134.0
    pylon = parts_dict["anchorage_pylon"]  # ~30 x 58
    deck = parts_dict["roadway_deck"]   # ~118.2 x 42.8

    lim = P2S_HALF - 4.0  # 124.0 mm safe bed margin

    # --- Plate ALL (All 6 parts nested on ONE P2S plate, cutter zone X<-108 & Y<-98 clear!) ---
    # Strategy:
    #   - tower_body upright on left edge: X=[-124, -67], Y=[-86, +90.5] (well above Y=-98!)
    #   - tower_base along bottom middle:  X=[-52, +25.5], Y=[-124, -65]
    #   - anchorage_pylon bottom-right-mid: X=[+39, +69], Y=[-124, -66]
    #   - roadway_deck vertical on far right: X=[+81.2, +124], Y=[-124, -5.8]
    #   - Interlocking yin-yang span frames in upper-right / upper-middle bay (Y in [-46, +124], X in [-52, +124]):
    #     Wait: Check L & R diagonal interlock!
    #     span_frame_L has high tower at X_local ~ 10, Z_local ~ 170 and deck along Z_local ~ 40, X_local ~ 10..112.
    #     If sf_l is rotated +90 deg: (u, v) -> (-v, u): deck sits on +X (+72?), tower points left-up!
    #     Actually test clean non-overlapping yin-yang placement:
    p_tb = place_in_bounds(tb, 0.0, xmin=-123.5, ymin=-85.0)
    p_base = place_in_bounds(base, 0.0, xmin=-51.0, ymin=-123.5)
    p_pylon = place_in_bounds(pylon, 0.0, xmin=40.0, ymin=-123.5)
    p_deck = place_in_bounds(deck, 90.0, xmax=123.5, ymin=-123.5)

    # Place sf_l & sf_r horizontally nested curve-to-curve above Y = -50:
    # sf_l rotated +90 deg: (u=+X, v=Z) -> (-Z, +X). Length along X_bed is Z (134 mm), width along Y_bed is X (106.6 mm).
    # Deck runs vertically along X_bed = xmax, cable curves to bottom-left!
    # Wait: let's flip both horizontally to check exact clearance:
    # sf_l (rot -90): (u=+X, v=Z) -> (+Z, -X): deck along X_bed = xmin (bottom-left), cable curves top-right -> bottom-right?
    # Let's place sf_l (rot 0: deck at bottom Y=-45, tower left X=-52) or sf_l (rot 90) vs sf_r (rot -90):
    # Check sf_r (u=-X, v=Z):
    #   rot -90: (-u, +v) -> (+v, +u) = (+Z, -X): deck vertical at X_min, top pylon at bottom-right.
    #   rot +90: (-v, -u): deck vertical at X_max (+123.5), tower tip at bottom-left, cable sweeps diagonally!
    # Let's try:
    #   sf_r rot +90 pushed to top-right corner (xmax=123.5, ymax=123.5):
    #     Wait: deck is on X = +123.5, spans Y=[+17, +123.5] (106.6 tall, clears p_deck top at -5.3 by > 22 mm!),
    #     and tower tip is at (-10.5, +123.5), cable sweeps from (-10.5, +123.5) down-right to (+85, +17)!
    #     Wait: corner at X=+123.5, Y=+123.5 is solid deck, diagonal goes (-10.5, +123.5) to (+85, +17) -> bottom-left triangle is WIDE OPEN!
    #   Now put sf_l (u=+X, v=Z) rotated -90 (or 0? Wait: rot -90 puts deck at X_min = -52, spanning Y=[-48, +58.6],
    #     tower tip pointing RIGHT to (+82, -48), diagonal sweeping from (+82, -48) up-left to (-52, +58.6)!!):
    #     Look at the two diagonals!!
    #       sf_l diagonal runs from (-52, +58.6) down-right to (+82, -48) (bottom-left triangle occupied!)
    #       sf_r diagonal runs from (-10.5, +123.5) down-right to (+123.5, +17) (top-right triangle occupied!)
    #     THEY ARE PARALLEL AND FACE EACH OTHER LIKE YIN AND YANG!!
    p_sfl = place_in_bounds(sf_l, 0.0, xmin=-52.0, ymin=-48.0)
    p_sfr = place_in_bounds(sf_r, 90.0, xmax=123.5, ymax=123.5)

    plate_all = [p_tb, p_base, p_sfl, p_sfr, p_pylon, p_deck]

    # --- Optional Plate Steel (for two-tone: tower_body, span_frame_L, span_frame_R) ---
    s_tb = place_in_bounds(tb, 0.0, xmin=-120.0, ymin=-86.0)
    s_sfl = place_in_bounds(sf_l, 0.0, xmin=-44.0, ymin=-54.0)
    s_sfr = place_in_bounds(sf_r, 90.0, xmax=120.0, ymax=116.0)
    plate_steel = [s_tb, s_sfl, s_sfr]

    # --- Optional Plate Concrete (for two-tone: tower_base, anchorage_pylon, roadway_deck) ---
    c_base = place_in_bounds(base, 0.0, xmin=-100.0, ymin=-35.0)
    c_pylon = place_in_bounds(pylon, 0.0, xmin=-2.0, ymin=-35.0)
    c_deck = place_in_bounds(deck, 0.0, xmin=-60.0, ymin=42.0)
    plate_concrete = [c_base, c_pylon, c_deck]

    return plate_all, plate_steel, plate_concrete


def export_clean_stl(cq_obj, path, tol=0.03):
    tmp = path + ".raw.stl"
    cq.exporters.export(cq_obj, tmp, tolerance=tol, angularTolerance=0.08)
    m = trimesh.load(tmp)
    m.merge_vertices(digits_vertex=4)
    m.update_faces(m.nondegenerate_faces())
    m.remove_unreferenced_vertices()
    m.export(path)
    os.remove(tmp)
    return trimesh.load(path)


def bed_to_assembled_dict(parts_dict):
    """Map every printed solid from build-plate coords back to assembled bridge coords (X, Y, Z)."""
    tb = (
        parts_dict["tower_body"]
        .rotate((0, 0, 0), (1, 0, 0), 90.0)
        .rotate((0, 0, 0), (0, 0, 1), 90.0)
    )
    base = parts_dict["tower_base"]
    base_nf = parts_dict["tower_base_nofoot"]
    sf_l = parts_dict["span_frame_L"].rotate((0, 0, 0), (1, 0, 0), 90.0).translate((0.0, SPAN_OUT_Y, 0.0))
    sf_r = (
        parts_dict["span_frame_R"]
        .rotate((0, 0, 0), (1, 0, 0), 90.0)
        .rotate((0, 0, 0), (0, 0, 1), 180.0)
        .translate((0.0, -SPAN_OUT_Y, 0.0))
    )
    pylon = parts_dict["anchorage_pylon"]
    deck = parts_dict["roadway_deck"].translate((0.0, 0.0, DECK_Z))
    return {
        "tower_body": tb,
        "tower_base": base,
        "tower_base_nofoot": base_nf,
        "span_frame_L": sf_l,
        "span_frame_R": sf_r,
        "anchorage_pylon": pylon,
        "roadway_deck": deck,
    }


def verify_all(parts_dict, part_paths, plate_paths, asm_scratch_dir):
    print("\n=== AUDIT 1: INDIVIDUAL PART VALIDITY, WATERTIGHTNESS & ZERO OVERHANG ===")
    for name, solid in parts_dict.items():
        assert solid.val().isValid(), f"{name}: OCCT solid invalid!"
        m = trimesh.load(part_paths[name]["stl"])
        shells = m.split(only_watertight=False)
        cz = m.triangles_center[:, 2]
        nz = m.face_normals[:, 2]
        overhang_mask = (nz < -0.7071) & (cz > 0.25)
        overhang_area = float(m.area_faces[overhang_mask].sum())
        max_slope = 0.0
        if np.any((nz < -0.01) & (cz > 0.25)):
            min_nz = float(nz[(nz < -0.01) & (cz > 0.25)].min())
            max_slope = 90.0 - math.degrees(math.acos(max(-1.0, min(1.0, -min_nz))))
        print(
            f"  [{name:17s}] watertight={m.is_watertight}, shells={len(shells)}, "
            f"vol={m.volume/1000:5.1f}cm3, bbox={m.extents.round(2).tolist()}, "
            f"overhang(>45deg)={overhang_area:.4f}mm2 (max_slope={max_slope:.1f}deg)"
        )
        assert m.is_watertight, f"{name} STL not watertight!"
        assert len(shells) == 1, f"{name} expected 1 shell, got {len(shells)}"
        assert overhang_area < 0.01, f"{name} has unsupported overhang >45 deg: {overhang_area:.4f} mm^2"

    print("\n=== AUDIT 2: PAIRWISE ASSEMBLED FIT & CRUSH-RIB INTERFERENCE (15 PAIRS + NOFOOT) ===")
    asm = bed_to_assembled_dict(parts_dict)
    core_names = ["tower_body", "tower_base", "span_frame_L", "span_frame_R", "anchorage_pylon", "roadway_deck"]
    max_ov = 0.0
    for i in range(len(core_names)):
        for j in range(i + 1, len(core_names)):
            ni, nj = core_names[i], core_names[j]
            ov = asm[ni].intersect(asm[nj]).val().Volume()
            if ov > 1e-4:
                print(f"    CRUSH-FIT {ni} <-> {nj}: {ov:.3f} mm^3")
            max_ov = max(max_ov, ov)
            assert ov < 6.0, f"Excessive interference between {ni} and {nj}: {ov:.4f} mm^3!"

    # Also check tower_body <-> tower_base_nofoot
    ov_nf = asm["tower_body"].intersect(asm["tower_base_nofoot"]).val().Volume()
    print(f"    CRUSH-FIT tower_body <-> tower_base_nofoot: {ov_nf:.3f} mm^3")
    max_ov = max(max_ov, ov_nf)
    assert ov_nf < 6.0, f"Excessive interference with tower_base_nofoot: {ov_nf:.4f} mm^3!"

    full_u = asm[core_names[0]]
    for nm in core_names[1:]:
        full_u = full_u.union(asm[nm])
    bb_full = full_u.val().BoundingBox()

    nf_names = ["tower_body", "tower_base_nofoot", "span_frame_L", "span_frame_R", "anchorage_pylon", "roadway_deck"]
    nf_u = asm[nf_names[0]]
    for nm in nf_names[1:]:
        nf_u = nf_u.union(asm[nm])
    bb_nf = nf_u.val().BoundingBox()

    print(
        f"  [assembly_foot  ] 15 pairs + nofoot max_overlap={max_ov:.6f} mm^3, "
        f"bbox=[{bb_full.xlen:.1f}, {bb_full.ylen:.1f}, {bb_full.zlen:.1f}] mm"
    )
    print(
        f"  [assembly_nofoot] bbox=[{bb_nf.xlen:.1f}, {bb_nf.ylen:.1f}, {bb_nf.zlen:.1f}] mm"
    )

    print("\n=== AUDIT 3: BAMBU LAB P2S PLATE FIT, CUTTER ZONE & SHELL GAP ===")
    for pname, expected_n in [("all", 6), ("steel", 3), ("concrete", 3)]:
        step_p = plate_paths[pname]["step"]
        stl_p = plate_paths[pname]["stl"]
        imp = cq.importers.importStep(step_p)
        assert imp.solids().size() == expected_n, f"{pname} STEP expected {expected_n} solids, got {imp.solids().size()}"

        m = trimesh.load(stl_p)
        shells = m.split(only_watertight=False)
        assert len(shells) == expected_n, f"{pname} STL expected {expected_n} shells, got {len(shells)}"
        assert m.is_watertight, f"{pname} plate STL not watertight!"

        b = m.bounds
        assert abs(b[0][2]) < 1e-4, f"{pname} min_z = {b[0][2]}"
        assert b[0][0] >= -124.05 and b[1][0] <= 124.05, f"{pname} X bounds exceeded: {b[:,0]}"
        assert b[0][1] >= -124.05 and b[1][1] <= 124.05, f"{pname} Y bounds exceeded: {b[:,1]}"

        v_xy = m.vertices[:, :2]
        in_cutter = np.any((v_xy[:, 0] < -108.0) & (v_xy[:, 1] < -98.0))
        assert not in_cutter, f"{pname}: vertices inside cutter zone!"

        gap = verify_min_gap_2d(stl_p)
        print(
            f"  [plate_{pname:8s}] shells={len(shells)}, bounds X=[{b[0][0]:.1f},{b[1][0]:.1f}] "
            f"Y=[{b[0][1]:.1f},{b[1][1]:.1f}], cutter_clear={not in_cutter}, "
            f"min_gap={gap:.1f} mm, total_vol={m.volume/1000:.1f} cm3"
        )
        assert gap >= 8.0, f"{pname} part-to-part gap too tight: {gap:.1f} mm"

    # Also export STEP-sourced assembled STLs directly into scratch for Blender Cycles renders
    if asm_scratch_dir:
        os.makedirs(asm_scratch_dir, exist_ok=True)
        # Re-import from STEP files so Cycles renders 100% genuine STEP solid fidelity!
        s_tb = cq.importers.importStep(part_paths["tower_body"]["step"]).rotate((0, 0, 0), (1, 0, 0), 90.0).rotate((0, 0, 0), (0, 0, 1), 90.0)
        s_base = cq.importers.importStep(part_paths["tower_base"]["step"])
        s_sfl = cq.importers.importStep(part_paths["span_frame_L"]["step"]).rotate((0, 0, 0), (1, 0, 0), 90.0).translate((0.0, SPAN_OUT_Y, 0.0))
        s_sfr = cq.importers.importStep(part_paths["span_frame_R"]["step"]).rotate((0, 0, 0), (1, 0, 0), 90.0).rotate((0, 0, 0), (0, 0, 1), 180.0).translate((0.0, -SPAN_OUT_Y, 0.0))
        s_pyl = cq.importers.importStep(part_paths["anchorage_pylon"]["step"])
        s_deck = cq.importers.importStep(part_paths["roadway_deck"]["step"]).translate((0.0, 0.0, DECK_Z))

        step_steel = s_tb.union(s_sfl).union(s_sfr)
        step_concrete = s_base.union(s_pyl).union(s_deck)
        export_clean_stl(step_steel, os.path.join(asm_scratch_dir, "v2_step_asm_steel.stl"), tol=0.025)
        export_clean_stl(step_concrete, os.path.join(asm_scratch_dir, "v2_step_asm_concrete.stl"), tol=0.025)
        print(f"  [blender_assets] Exported STEP-verified v2_step_asm_steel.stl & v2_step_asm_concrete.stl")


if __name__ == "__main__":
    import sys
    cad_dir = os.path.dirname(os.path.abspath(__file__))
    edition_dir = os.path.abspath(os.path.join(cad_dir, ".."))
    plates_dir = os.path.join(edition_dir, "plates")
    parts_dir = os.path.join(edition_dir, "parts")
    os.makedirs(plates_dir, exist_ok=True)
    os.makedirs(parts_dir, exist_ok=True)

    blender_dir = None
    if "--blender-dir" in sys.argv:
        idx = sys.argv.index("--blender-dir")
        if idx + 1 < len(sys.argv):
            blender_dir = sys.argv[idx + 1]

    print("Building Golden Gate Bookend V2 solids...")
    parts_dict = {
        "tower_body": build_tower_body(),
        "tower_base": build_tower_base(with_foot=True),
        "tower_base_nofoot": build_tower_base(with_foot=False),
        "span_frame_L": build_span_frame(side="L"),
        "span_frame_R": build_span_frame(side="R"),
        "anchorage_pylon": build_anchorage_pylon(),
        "roadway_deck": build_roadway_deck(),
    }

    part_filenames = {
        "tower_body": "01_tower_body",
        "tower_base": "02_tower_base",
        "tower_base_nofoot": "02b_tower_base_nofoot",
        "span_frame_L": "03_span_frame_L",
        "span_frame_R": "04_span_frame_R",
        "anchorage_pylon": "05_anchorage_pylon",
        "roadway_deck": "06_roadway_deck",
    }

    part_paths = {}
    for k, solid in parts_dict.items():
        stem = part_filenames[k]
        step_out = os.path.join(parts_dir, f"{stem}.step")
        stl_out = os.path.join(parts_dir, f"{stem}.stl")
        cq.exporters.export(solid, step_out)
        export_clean_stl(solid, stl_out)
        part_paths[k] = {"step": step_out, "stl": stl_out}

    nf_step = os.path.join(plates_dir, "gg_v2_tower_base_nofoot.step")
    nf_stl = os.path.join(plates_dir, "gg_v2_tower_base_nofoot.stl")
    cq.exporters.export(parts_dict["tower_base_nofoot"], nf_step)
    export_clean_stl(parts_dict["tower_base_nofoot"], nf_stl)

    plate_all, plate_steel, plate_concrete = build_p2s_plates(parts_dict)
    plate_paths = {}
    for pname, solids_list in [("all", plate_all), ("steel", plate_steel), ("concrete", plate_concrete)]:
        comp = cq.Compound.makeCompound([s.val() for s in solids_list])
        step_p = os.path.join(plates_dir, f"gg_v2_p2s_plate_{pname}.step")
        stl_p = os.path.join(plates_dir, f"gg_v2_p2s_plate_{pname}.stl")
        cq.exporters.export(comp, step_p)
        export_clean_stl(cq.Workplane().add(comp), stl_p)
        plate_paths[pname] = {"step": step_p, "stl": stl_p}

    verify_all(parts_dict, part_paths, plate_paths, blender_dir)
    print("\nALL V2 CHECKS PASSED.")
