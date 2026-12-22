"""
Golden Gate Bridge Bookend - Option 1 Centerline-Split (Bambu Lab P2S Ready).

Assembled bridge coordinates (mm):
  X : along bridge. Flush book-contact face at X = 0.
      Book foot (optional): X in [-60.0, 0.0], 2.0 mm slim profile.
      Bridge span + anchorage: X in [0.0, 124.0].
  Y : across bridge width, split symmetrically along Y = 0 (total width 64.0 mm).
  Z : vertical standing height (Z = 0 shelf, Z = 180.0 tower crown).

Print-bed coordinates (u, v, h) (outer face down on Textured PEI plate):
  h = 0.0  : outer face on the build plate (0 supports needed)
  h = 32.0 : inner mating face (Y = 0)
  Half A ("pegs")    : u = +X, v = Z, h = 32.0 - Y
  Half B ("sockets") : u = -X, v = Z, h = 32.0 + Y

Features:
  - Zero supports (every feature starts on h=0 or tapers inward/<=22 deg).
  - Glue-free press-fit assembly: 7 vented octagonal friction-fit pegs
    (0.05 mm corner interference + 8 crescent air-relief channels) +
    crush-ribbed stadium mid-deck tenon (8 locking points total).
  - Solid flat mating faces (no glue moats needed) with a 0.35 mm 45-deg
    shadow-line exterior seam bevel for a clean architectural reveal.
  - Pre-nested single-plate 256 x 256 mm 2-body layouts.
"""

import math
import os
import cadquery as cq
import numpy as np
import trimesh

# ---------------- Parametric Dimensions (mm) ----------------
HALF_W = 32.0
TOWER_H = 180.0
FOOT_LEN = 60.0
FOOT_T = 2.0
FOOT_BEVEL = 0.25

SEAM_BEVEL = 0.35        # 45-deg exterior shadow-line bevel at h = HALF_W
RADIAL_CLEAR = 0.10      # nominal per-side slip clearance for stadium mortise
RIB_PROUD = 0.16         # stadium tenon crush-rib protrusion (0.06 mm net crush/side)
OCT_PRESS_INTERF = 0.05  # octagonal peg corner bite into round socket (8 air-vent flats)
AXIAL_CLEAR = 0.35       # extra socket depth (prevents bottoming out)

P2S_BED = 256.0
P2S_HALF = P2S_BED / 2.0  # 128.0


def map_x_bounds(x0, x1, sx):
    u0, u1 = sx * x0, sx * x1
    return (min(u0, u1), max(u0, u1))


def box_uvh(x0, x1, z0, z1, h0, h1, sx):
    u0, u1 = map_x_bounds(x0, x1, sx)
    return (
        cq.Workplane("XY")
        .box(u1 - u0, z1 - z0, h1 - h0, centered=False)
        .translate((u0, z0, h0))
    )


def mating_box(x0, x1, z0, z1, h0, h1, sx, bevel=(True, True, True, True), bevel_size=SEAM_BEVEL):
    """
    Box from h0 to h1 with a 45-deg bevel inset at the top mating plane h1
    on selected faces (bx0, bx1, bz0, bz1) in nominal (X, Z) space.
    """
    u0, u1 = map_x_bounds(x0, x1, sx)
    v0, v1 = z0, z1
    bx0, bx1, bz0, bz1 = bevel
    bu0, bu1 = (bx0, bx1) if sx > 0 else (bx1, bx0)

    b = bevel_size
    h_neck = h1 - b
    base = (
        cq.Workplane("XY")
        .box(u1 - u0, v1 - v0, h_neck - h0, centered=False)
        .translate((u0, v0, h0))
    )

    # Top inset bounds at h1
    tu0 = u0 + (b if bu0 else 0.0)
    tu1 = u1 - (b if bu1 else 0.0)
    tv0 = v0 + (b if bz0 else 0.0)
    tv1 = v1 - (b if bz1 else 0.0)

    cu_b, cv_b = 0.5 * (u0 + u1), 0.5 * (v0 + v1)
    cu_t, cv_t = 0.5 * (tu0 + tu1), 0.5 * (tv0 + tv1)

    cap = (
        cq.Workplane("XY")
        .workplane(offset=h_neck)
        .center(cu_b, cv_b)
        .rect(u1 - u0, v1 - v0)
        .workplane(offset=b)
        .center(cu_t - cu_b, cv_t - cv_b)
        .rect(tu1 - tu0, tv1 - tv0)
        .loft(ruled=True)
    )
    return base.union(cap)


def poly_extrude_uvh(pts_xz, h0, h1, sx):
    pts = [(sx * x, z) for (x, z) in pts_xz]
    if sx < 0:
        pts = list(reversed(pts))
    return (
        cq.Workplane("XY")
        .workplane(offset=h0)
        .polyline(pts)
        .close()
        .extrude(h1 - h0)
    )


def cut_moat(solid, x0, x1, z0, z1, inset, width, depth, sx):
    """
    Cuts a closed rectangular overflow channel into the h = HALF_W mating face,
    leaving a raised outer sealing land of width (inset - SEAM_BEVEL).
    """
    outer = box_uvh(
        x0 + inset,
        x1 - inset,
        z0 + inset,
        z1 - inset,
        HALF_W - depth,
        HALF_W + 1.0,
        sx,
    )
    inner = box_uvh(
        x0 + inset + width,
        x1 - inset - width,
        z0 + inset + width,
        z1 - inset - width,
        HALF_W - depth - 0.5,
        HALF_W + 1.5,
        sx,
    )
    moat = outer.cut(inner)
    return solid.cut(moat)


def add_oct_peg(solid, x, z, r_peg, height, sx):
    """
    Glue-free octagonal friction-fit peg: 8 sharp corners bite OCT_PRESS_INTERF
    into the round socket wall while 8 flat faces leave crescent air-relief vents.
    """
    u = sx * x
    v = z
    tip_h = 0.90
    r_tip = max(0.5, r_peg - 0.55)
    stem_top = HALF_W + height - tip_h

    stem = (
        cq.Workplane("XY")
        .workplane(offset=HALF_W - 0.5)
        .center(u, v)
        .polygon(8, 2.0 * r_peg)
        .extrude(stem_top - (HALF_W - 0.5))
    )
    nose = (
        cq.Workplane("XY")
        .workplane(offset=stem_top - 0.05)
        .center(u, v)
        .polygon(8, 2.0 * r_peg)
        .workplane(offset=tip_h + 0.05)
        .polygon(8, 2.0 * r_tip)
        .loft(ruled=True)
    )
    return solid.union(stem).union(nose)


def cut_round_socket(solid, x, z, r_peg, height, mouth_chamfer, sx):
    """
    Round blind press-fit socket sized r_peg - OCT_PRESS_INTERF so the 8 octagon
    corners grip tightly without glue while flat facets vent air.
    """
    u = sx * x
    v = z
    r_sock = r_peg - OCT_PRESS_INTERF
    depth = height + AXIAL_CLEAR

    cyl = (
        cq.Workplane("XY")
        .workplane(offset=HALF_W - depth)
        .center(u, v)
        .circle(r_sock)
        .extrude(depth + 0.5)
    )
    cone = (
        cq.Workplane("XY")
        .workplane(offset=HALF_W - mouth_chamfer)
        .center(u, v)
        .circle(r_sock)
        .workplane(offset=mouth_chamfer)
        .circle(r_sock + mouth_chamfer)
        .loft(ruled=True)
    )
    top_clear = (
        cq.Workplane("XY")
        .workplane(offset=HALF_W - 0.02)
        .center(u, v)
        .circle(r_sock + mouth_chamfer)
        .extrude(1.0)
    )
    return solid.cut(cyl.union(cone).union(top_clear))


def add_stadium_tenon(solid, x0, x1, z0, z1, height, top_chamfer, sx):
    cx = sx * 0.5 * (x0 + x1)
    cz = 0.5 * (z0 + z1)
    length = abs(x1 - x0)
    width = abs(z1 - z0)
    stem_top = HALF_W + height - top_chamfer

    stem = (
        cq.Workplane("XY")
        .workplane(offset=HALF_W - 0.5)
        .center(cx, cz)
        .slot2D(length, width)
        .extrude(stem_top - (HALF_W - 0.5))
    )
    nose = (
        cq.Workplane("XY")
        .workplane(offset=stem_top - 0.05)
        .center(cx, cz)
        .slot2D(length, width)
        .workplane(offset=top_chamfer + 0.05)
        .slot2D(length - 2.0 * top_chamfer, width - 2.0 * top_chamfer)
        .loft(ruled=True)
    )
    out = solid.union(stem).union(nose)

    # Axial crush ribs along both flat Z walls of the stadium tenon (0.16 proud -> 0.06 net bite/side)
    half_w = 0.5 * width
    rib_top = stem_top - 0.15
    for dx in (-2.8, 0.0, 2.8):
        rx = cx + dx
        for sz in (-1.0, 1.0):
            zb = cz + sz * (half_w - 0.08)
            zt = cz + sz * (half_w + RIB_PROUD)
            pts_r = [
                (rx - 0.60, zb),
                (rx - 0.18, zt),
                (rx + 0.18, zt),
                (rx + 0.60, zb),
            ]
            if sz < 0:
                pts_r = list(reversed(pts_r))
            rib = (
                cq.Workplane("XY")
                .workplane(offset=HALF_W - 0.2)
                .polyline(pts_r)
                .close()
                .extrude(rib_top - (HALF_W - 0.2))
            )
            out = out.union(rib)
    return out


def cut_stadium_mortise(solid, x0, x1, z0, z1, height, mouth_chamfer, sx):
    cx = sx * 0.5 * (x0 + x1)
    cz = 0.5 * (z0 + z1)
    length = abs(x1 - x0) + 2.0 * RADIAL_CLEAR
    width = abs(z1 - z0) + 2.0 * RADIAL_CLEAR
    depth = height + AXIAL_CLEAR

    pocket = (
        cq.Workplane("XY")
        .workplane(offset=HALF_W - depth)
        .center(cx, cz)
        .slot2D(length, width)
        .extrude(depth + 0.5)
    )
    funnel = (
        cq.Workplane("XY")
        .workplane(offset=HALF_W - mouth_chamfer)
        .center(cx, cz)
        .slot2D(length, width)
        .workplane(offset=mouth_chamfer)
        .slot2D(length + 2.0 * mouth_chamfer, width + 2.0 * mouth_chamfer)
        .loft(ruled=True)
    )
    top_clear = (
        cq.Workplane("XY")
        .workplane(offset=HALF_W - 0.02)
        .center(cx, cz)
        .slot2D(length + 2.0 * mouth_chamfer, width + 2.0 * mouth_chamfer)
        .extrude(1.0)
    )
    return solid.cut(pocket.union(funnel).union(top_clear))


def cable_z(x):
    t = (104.0 - x) / 97.0
    return 55.0 + 116.0 * (t * t)


def build_parabolic_cable(sx):
    xs = [5.5 + i * (106.0 - 5.5) / 27.0 for i in range(28)]
    pts = [(x, cable_z(x)) for x in xs]

    def ribbon_wire(w):
        upper = []
        lower = []
        for i, (x, z) in enumerate(pts):
            if i == 0:
                dx, dz = pts[1][0] - x, pts[1][1] - z
            elif i == len(pts) - 1:
                dx, dz = x - pts[i - 1][0], z - pts[i - 1][1]
            else:
                dx, dz = pts[i + 1][0] - pts[i - 1][0], pts[i + 1][1] - pts[i - 1][1]
            ln = math.hypot(dx, dz)
            nx, nz = -dz / ln, dx / ln
            upper.append((sx * (x + w * nx), z + w * nz))
            lower.append((sx * (x - w * nx), z - w * nz))
        poly = upper + list(reversed(lower))
        if sx < 0:
            poly = list(reversed(poly))
        return poly

    base = (
        cq.Workplane("XY")
        .workplane(offset=0.0)
        .polyline(ribbon_wire(3.2))
        .close()
        .extrude(4.4)
    )
    bevel_cap = (
        cq.Workplane("XY")
        .workplane(offset=4.35)
        .polyline(ribbon_wire(3.2))
        .close()
        .workplane(offset=2.05)
        .polyline(ribbon_wire(1.6))
        .close()
        .loft(ruled=True)
    )
    return base.union(bevel_cap)


def build_x_brace(sx):
    u0, u1 = map_x_bounds(4.5, 9.5, sx)
    bars = []
    for poly_vh in [
        [(10.0, 11.5), (12.8, 11.5), (20.8, 32.0), (17.2, 32.0)],
        [(25.2, 11.5), (28.0, 11.5), (20.8, 32.0), (17.2, 32.0)],
    ]:
        # Workplane("YZ") maps (X_local -> +Y_global (v=Z), Y_local -> +Z_global (h))
        # and extrudes along +X_global (u).
        b = (
            cq.Workplane("YZ")
            .polyline(poly_vh)
            .close()
            .extrude(u1 - u0)
            .translate((u0, 0.0, 0.0))
        )
        bars.append(b)
    return bars[0].union(bars[1])


def build_warren_truss_girder(sx):
    g = box_uvh(10.0, 100.0, 32.0, 40.2, 0.0, 3.6, sx)
    n = 8
    pitch = (98.0 - 12.0) / n  # 10.75 mm
    # Horizontal half-inset of 1.40 mm gives ~2.0 mm perpendicular web struts
    hi = 1.40
    z_bot = 34.0
    z_top = 39.6
    slope = (40.0 - 34.0) / (pitch / 2.0)

    cuts = []
    for i in range(n):
        xa = 12.0 + i * pitch
        up_pts = [
            (xa + hi, z_bot),
            (xa + pitch - hi, z_bot),
            (xa + 0.5 * pitch, 40.0 - hi * slope),
        ]
        cuts.append(poly_extrude_uvh(up_pts, -1.0, 5.0, sx))

        if i < n - 1:
            dn_pts = [
                (xa + 0.5 * pitch + hi, z_top),
                (xa + 1.5 * pitch - hi, z_top),
                (xa + pitch, z_bot + hi * slope),
            ]
            cuts.append(poly_extrude_uvh(dn_pts, -1.0, 5.0, sx))

    cut_all = cuts[0]
    for c in cuts[1:]:
        cut_all = cut_all.union(c)
    return g.cut(cut_all)


def build_half(with_foot=True, side="pegs"):
    assert side in ("pegs", "sockets")
    sx = 1.0 if side == "pegs" else -1.0

    parts = []

    # 1. Tower base plinth (flush at X = 0)
    parts.append(
        mating_box(
            0.0, 18.0, 0.0, 10.0, 0.0, HALF_W, sx,
            bevel=(not with_foot, True, True, True),
        )
    )

    # 2. Optional slim book foot (X in [-60, 0], 2.0 mm thick) + stress-relief inside fillet
    if with_foot:
        foot = mating_box(
            -FOOT_LEN, 0.0, 0.0, FOOT_T, 0.0, HALF_W, sx,
            bevel=(True, False, True, True),
            bevel_size=FOOT_BEVEL,
        )
        # 1.0 mm 45-deg slide-on ramp at far tip (-FOOT_LEN, FOOT_T)
        ramp_cut = poly_extrude_uvh(
            [
                (-FOOT_LEN - 0.5, FOOT_T + 0.5),
                (-FOOT_LEN - 0.5, FOOT_T - 1.0),
                (-FOOT_LEN + 1.0, FOOT_T + 0.5),
            ],
            -1.0,
            HALF_W + 1.0,
            sx,
        )
        foot = foot.cut(ramp_cut)
        parts.append(foot)

        # 1.2 mm stress-relief fillet at inside corner (0, FOOT_T)
        parts.append(
            poly_extrude_uvh(
                [(0.0, FOOT_T - 0.2), (-1.2, FOOT_T), (0.0, FOOT_T + 1.2)],
                0.0,
                HALF_W,
                sx,
            )
        )

    # 3. Stepped Art Deco tower leg (flush at X = 0, stepping inward as Z & h rise)
    for x1, z0, z1, h1 in [
        (14.0, 10.0, 62.0, 13.0),
        (12.6, 62.0, 108.0, 11.8),
        (11.2, 108.0, 148.0, 10.6),
        (10.0, 148.0, 176.0, 9.6),
        (11.2, 176.0, TOWER_H, 10.6),  # top saddle cap sitting on h = 0
    ]:
        parts.append(box_uvh(0.0, x1, z0, z1, 0.0, h1, sx))

    # 4. Four tower portal cross-struts (h = 0..HALF_W)
    for x0, x1, z0, z1 in [
        (1.5, 12.5, 28.0, 36.5),
        (1.2, 11.2, 86.0, 95.0),
        (1.0, 10.2, 122.0, 131.0),
        (0.8, 9.8, 156.0, 165.0),
    ]:
        parts.append(
            mating_box(x0, x1, z0, z1, 0.0, HALF_W, sx, bevel=(True, True, True, True))
        )

    # 5. Below-deck X-bracing (21.3 deg overhang, forms single X across halves)
    parts.append(build_x_brace(sx))

    # 6. Road deck, Warren-truss girder, and side railing
    parts.append(
        mating_box(
            6.0, 108.0, 40.0, 47.6, 0.0, HALF_W, sx,
            bevel=(False, False, True, True),
        )
    )
    parts.append(build_warren_truss_girder(sx))
    parts.append(box_uvh(10.0, 100.0, 47.4, 50.8, 0.0, 3.0, sx))

    # 7. Anchorage plinth, pier outer column, upper cross-wall, sloped cable anchor
    parts.append(
        mating_box(
            92.0, 124.0, 0.0, 10.0, 0.0, HALF_W, sx,
            bevel=(True, True, True, True),
        )
    )
    parts.append(box_uvh(96.0, 120.0, 10.0, 47.6, 0.0, 20.0, sx))
    parts.append(
        mating_box(
            96.0, 120.0, 30.0, 47.6, 0.0, HALF_W, sx,
            bevel=(False, True, True, True),
        )
    )
    parts.append(
        poly_extrude_uvh(
            [(94.0, 47.0), (120.0, 47.0), (120.0, 56.0), (106.0, 62.0), (94.0, 52.0)],
            0.0,
            10.0,
            sx,
        )
    )

    # 8. Parabolic main cable (flat + inner 45-deg bevel) + 9 vertical hangers
    parts.append(build_parabolic_cable(sx))
    for hx in [22, 31, 40, 49, 58, 67, 76, 85, 93]:
        parts.append(box_uvh(hx - 1.6, hx + 1.6, 45.0, cable_z(hx), 0.0, 4.2, sx))

    solid = parts[0]
    for p in parts[1:]:
        solid = solid.union(p)

    # ---------------- Glue-Free Press-Fit Alignment Features (7 pegs + 1 ribbed tenon) ----------------
    # Solid flat mating faces (no glue moats needed) keep both halves stiffer & faster to print.
    oct_pins = [
        (5.3, 160.5, 1.6, 3.8, 0.50),   # Top portal strut
        (5.6, 126.5, 1.6, 3.8, 0.50),   # Upper-mid portal strut (added for glue-free lock)
        (6.2, 90.5, 1.6, 3.8, 0.50),    # Lower-mid portal strut
        (7.0, 32.25, 1.6, 3.8, 0.50),   # Sub-deck portal strut (added for glue-free lock)
        (9.0, 5.0, 1.8, 4.2, 0.50),     # Tower plinth
        (108.0, 38.8, 2.4, 4.6, 0.55),  # Anchorage upper pier
        (108.0, 5.0, 1.8, 4.2, 0.50),   # Anchorage plinth
    ]
    if side == "pegs":
        for x, z, r, h, _ in oct_pins:
            solid = add_oct_peg(solid, x, z, r, h, sx)
        solid = add_stadium_tenon(solid, 48.0, 60.0, 42.4, 45.2, 3.8, 0.55, sx)
    else:
        for x, z, r, h, mc in oct_pins:
            solid = cut_round_socket(solid, x, z, r, h, mc, sx)
        solid = cut_stadium_mortise(solid, 48.0, 60.0, 42.4, 45.2, 3.8, 0.45, sx)

    return solid


def place_in_corner(solid, rot_deg, corner_x, corner_y, margin=4.0):
    s = solid.rotate((0, 0, 0), (0, 0, 1), rot_deg)
    bb = s.val().BoundingBox()
    lim = P2S_HALF - margin
    dx = (-lim - bb.xmin) if corner_x == 0 else (lim - bb.xmax)
    dy = (-lim - bb.ymin) if corner_y == 0 else (lim - bb.ymax)
    dz = -bb.zmin
    return s.translate((dx, dy, dz))


def build_p2s_plate(half_pegs, half_sockets, with_foot=True):
    if with_foot:
        p_a = place_in_corner(half_pegs, 90.0, 1, 0, margin=4.0)
        p_b = place_in_corner(half_sockets, 165.0, 0, 1, margin=4.0)
    else:
        p_a = place_in_corner(half_pegs, 90.0, 1, 0, margin=6.0)
        p_b = place_in_corner(half_sockets, 180.0, 0, 1, margin=6.0)
    return p_a, p_b


def export_clean_stl(cq_obj, path):
    tmp = path + ".raw.stl"
    cq.exporters.export(cq_obj, tmp, tolerance=0.04, angularTolerance=0.1)
    m = trimesh.load(tmp)
    m.merge_vertices(digits_vertex=4)
    m.update_faces(m.nondegenerate_faces())
    m.remove_unreferenced_vertices()
    m.export(path)
    os.remove(tmp)
    return trimesh.load(path)


def verify_all(half_pegs, half_sockets, plate_a, plate_b, with_foot, paths):
    tag = "with_foot" if with_foot else "nofoot"
    print(f"\n=== VERIFYING ({tag}) ===")

    # 1. Validity, Watertightness & Shell Count
    assert half_pegs.val().isValid(), "half_pegs OCCT solid invalid"
    assert half_sockets.val().isValid(), "half_sockets OCCT solid invalid"

    for label, stl_path, expected_shells in [
        ("half_pegs", paths["pegs_stl"], 1),
        ("half_sockets", paths["sockets_stl"], 1),
        ("p2s_plate", paths["plate_stl"], 2),
    ]:
        m = trimesh.load(stl_path)
        shells = m.split(only_watertight=False)
        print(
            f"  [{label}] watertight={m.is_watertight}, shells={len(shells)}, "
            f"vol={m.volume/1000:.1f}cm3, bbox={m.extents.round(2).tolist()}"
        )
        assert m.is_watertight, f"{stl_path} not watertight!"
        assert len(shells) == expected_shells, f"{stl_path} expected {expected_shells} shells, got {len(shells)}"

        # 2. Zero-overhang audit on individual halves (faces steeper than 45 deg above Z=0.25mm)
        if expected_shells == 1:
            cz = m.triangles_center[:, 2]
            nz = m.face_normals[:, 2]
            overhang_mask = (nz < -0.7071) & (cz > 0.25)
            overhang_area = float(m.area_faces[overhang_mask].sum())
            max_slope_deg = 0.0
            if np.any((nz < -0.01) & (cz > 0.25)):
                min_nz = float(nz[(nz < -0.01) & (cz > 0.25)].min())
                max_slope_deg = math.degrees(math.acos(max(-1.0, min(1.0, -min_nz))))
                # Convert angle from -Z to angle from vertical (0 = vertical, 90 = horizontal overhang)
                overhang_from_vert = 90.0 - max_slope_deg
            else:
                overhang_from_vert = 0.0
            print(
                f"    -> overhang(>45deg) area={overhang_area:.4f} mm^2, "
                f"max_downward_angle_from_vertical={overhang_from_vert:.1f} deg"
            )
            assert overhang_area < 0.5, f"Overhang area too large: {overhang_area}"

    # Verify STEP plate has 2 solids
    step_plate = cq.importers.importStep(paths["plate_step"])
    assert step_plate.solids().size() == 2, f"Expected 2 solids in plate STEP, got {step_plate.solids().size()}"

    # 3. Assembly Fit & Volumetric Interference Check
    # Half A ("pegs"): (u, v, h) -> (+u, 32 - h, v) => rotate X by +90, mirror? Wait:
    # Let's map (u, v, h) -> (+u, 32 - h, v):
    # Rotate around X by +90 deg: (x, y, z) -> (x, -z, y) = (u, -h, v). Then translate (0, +32, 0) -> (u, 32 - h, v)!
    asm_a = half_pegs.rotate((0, 0, 0), (1, 0, 0), 90.0).translate((0.0, HALF_W, 0.0))
    # Half B ("sockets"): (u, v, h) -> (-u, h - 32, v):
    # Rotate around Z by 180 deg: (u, v, h) -> (-u, -v, h), then rotate around X by -90 deg: (-u, h, -v)?
    # Check rotation around Y by 180 then X by -90:
    # Ry(180): (u, v, h) -> (-u, v, -h). Rx(-90): (x, y, z) -> (x, z, -y) -> (-u, -h, -v). Not quite.
    # Let's check Rx(+90) then Rz(180):
    # Rx(+90): (u, v, h) -> (u, -h, v). Rz(180): (x, y, z) -> (-x, -y, z) -> (-u, +h, v)!
    # Then translate (0, -32, 0) -> (-u, h - 32, v)! Exact!
    asm_b = (
        half_sockets.rotate((0, 0, 0), (1, 0, 0), 90.0)
        .rotate((0, 0, 0), (0, 0, 1), 180.0)
        .translate((0.0, -HALF_W, 0.0))
    )
    inter = asm_a.intersect(asm_b)
    inter_vol = inter.val().Volume()
    asm_union_bb = asm_a.union(asm_b).val().BoundingBox()
    print(
        f"  [assembly] press_fit_crush_vol={inter_vol:.3f} mm^3, "
        f"assembled_bbox=[{asm_union_bb.xlen:.1f}, {asm_union_bb.ylen:.1f}, {asm_union_bb.zlen:.1f}]"
    )
    assert inter_vol < 6.0, f"Excessive assembly interference detected: {inter_vol:.4f} mm^3!"

    # 4. P2S Build Plate Fit & Cutter Zone Audit
    m_plate = trimesh.load(paths["plate_stl"])
    b = m_plate.bounds
    assert abs(b[0][2]) < 1e-4, f"Plate min_z = {b[0][2]} != 0"
    assert b[0][0] >= -124.05 and b[1][0] <= 124.05, f"Plate X bounds exceeded: {b[:,0]}"
    assert b[0][1] >= -124.05 and b[1][1] <= 124.05, f"Plate Y bounds exceeded: {b[:,1]}"

    # Cutter exclusion zone: X < -108, Y < -98
    v_xy = m_plate.vertices[:, :2]
    in_cutter = np.any((v_xy[:, 0] < -108.0) & (v_xy[:, 1] < -98.0))
    assert not in_cutter, "Vertices inside front-left P2S cutter exclusion zone!"

    s0, s1 = m_plate.split(only_watertight=False)
    # Compute 2D XY minimum separation between shells using vertices (dense STL mesh)
    v0 = s0.vertices[:, :2]
    v1 = s1.vertices[:, :2]
    # Subsample if huge, then exact nearby check
    from scipy.spatial import cKDTree
    dist, _ = cKDTree(v0).query(v1)
    min_gap = float(dist.min())
    print(
        f"  [p2s_plate] bounds X=[{b[0][0]:.1f}, {b[1][0]:.1f}] Y=[{b[0][1]:.1f}, {b[1][1]:.1f}], "
        f"cutter_zone_clear={not in_cutter}, part_gap={min_gap:.1f} mm"
    )
    assert min_gap >= 8.0, f"Part-to-part gap too small: {min_gap:.1f} mm"


if __name__ == "__main__":
    cad_dir = os.path.dirname(os.path.abspath(__file__))
    edition_dir = os.path.abspath(os.path.join(cad_dir, ".."))
    plates_dir = os.path.join(edition_dir, "plates")
    halves_dir = os.path.join(edition_dir, "halves")
    os.makedirs(plates_dir, exist_ok=True)
    os.makedirs(halves_dir, exist_ok=True)

    for with_foot, prefix in [(True, "gg_bookend"), (False, "gg_bookend_nofoot")]:
        hp = build_half(with_foot=with_foot, side="pegs")
        hs = build_half(with_foot=with_foot, side="sockets")
        pa, pb = build_p2s_plate(hp, hs, with_foot=with_foot)
        plate_compound = cq.Compound.makeCompound([pa.val(), pb.val()])

        paths = {
            "pegs_stl": os.path.join(halves_dir, f"{prefix}_half_pegs.stl"),
            "pegs_step": os.path.join(halves_dir, f"{prefix}_half_pegs.step"),
            "sockets_stl": os.path.join(halves_dir, f"{prefix}_half_sockets.stl"),
            "sockets_step": os.path.join(halves_dir, f"{prefix}_half_sockets.step"),
            "plate_stl": os.path.join(plates_dir, f"{prefix}_p2s_plate.stl"),
            "plate_step": os.path.join(plates_dir, f"{prefix}_p2s_plate.step"),
        }

        cq.exporters.export(hp, paths["pegs_step"])
        cq.exporters.export(hs, paths["sockets_step"])
        cq.exporters.export(plate_compound, paths["plate_step"])

        export_clean_stl(hp, paths["pegs_stl"])
        export_clean_stl(hs, paths["sockets_stl"])
        export_clean_stl(cq.Workplane().add(plate_compound), paths["plate_stl"])

        verify_all(hp, hs, pa, pb, with_foot, paths)

    print("\nALL CHECKS PASSED.")
