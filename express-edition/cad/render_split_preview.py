"""
Render two previews for the Option 1 Centerline-Split Golden Gate Bridge bookend:
  1. bookend_split_assembled_preview.png : 2x2 assembled views (cast-iron tone)
  2. bookend_split_features_preview.png  : 3-panel P2S plate, mating faces, and close-up
"""

import os
import numpy as np
import trimesh
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.collections import PolyCollection
from mpl_toolkits.mplot3d.art3d import Poly3DCollection


def load_assembled_mesh(pegs_stl, sockets_stl):
    ma = trimesh.load(pegs_stl)
    mb = trimesh.load(sockets_stl)

    # Half A ("pegs"): (u, v, h) -> (+u, 32 - h, v)
    ta = np.eye(4)
    ta[1, 1], ta[1, 2], ta[1, 3] = 0.0, -1.0, 32.0
    ta[2, 1], ta[2, 2], ta[2, 3] = 1.0, 0.0, 0.0
    ma.apply_transform(ta)

    # Half B ("sockets"): (u, v, h) -> (-u, h - 32, v)
    tb = np.eye(4)
    tb[0, 0] = -1.0
    tb[1, 1], tb[1, 2], tb[1, 3] = 0.0, 1.0, -32.0
    tb[2, 1], tb[2, 2], tb[2, 3] = 1.0, 0.0, 0.0
    mb.apply_transform(tb)

    return trimesh.util.concatenate([ma, mb])


def shade_mesh(m, base_rgb, light_vec=(0.45, -0.55, 0.70)):
    light = np.array(light_vec, dtype=float)
    light /= np.linalg.norm(light)
    shade = np.clip(m.face_normals @ light, -0.2, 1.0)
    shade = 0.50 + 0.50 * np.clip((shade + 0.2) / 1.2, 0.0, 1.0)
    cols = np.c_[np.outer(shade, np.array(base_rgb)), np.ones(len(shade))]
    return cols


def render_assembled(out_path, pegs_stl, sockets_stl):
    m = load_assembled_mesh(pegs_stl, sockets_stl)

    views = [
        (22, -55, "3/4 Front (Assembled)", (0.45, -0.55, 0.70)),
        (18, -132, "3/4 Back (Flush Book Face & Foot)", (-0.50, -0.45, 0.74)),
        (0, -90, "Side Elevation", (0.25, -0.75, 0.61)),
        (5, 180, "Tower End-On (Book Side, Single X-Brace)", (-0.75, -0.25, 0.61)),
    ]

    fig = plt.figure(figsize=(15, 11.5), facecolor="white")
    b = m.bounds
    c = b.mean(axis=0)
    r = (b[1] - b[0]).max() * 0.43

    for i, (el, az, title, lvec) in enumerate(views):
        cols = shade_mesh(m, base_rgb=(0.38, 0.39, 0.42), light_vec=lvec)
        ax = fig.add_subplot(2, 2, i + 1, projection="3d")
        pc = Poly3DCollection(
            m.triangles,
            facecolors=cols,
            edgecolors=cols,
            linewidths=0.15,
            antialiased=False,
        )
        ax.add_collection3d(pc)
        ax.set_xlim(c[0] - r, c[0] + r)
        ax.set_ylim(c[1] - r, c[1] + r)
        ax.set_zlim(c[2] - r, c[2] + r)
        ax.set_box_aspect((1, 1, 1))
        ax.set_proj_type("ortho")
        ax.view_init(el, az)
        ax.set_axis_off()
        ax.set_title(title, fontsize=13.5, fontweight="bold", pad=4)

    fig.suptitle(
        "Golden Gate Bridge Bookend (Option 1 Split, 184 × 64 × 180 mm • 2.0 mm Slim Foot)",
        fontsize=15.5,
        fontweight="bold",
        y=0.98,
    )
    plt.tight_layout(rect=(0, 0, 1, 0.95))
    plt.savefig(out_path, dpi=110)
    plt.close(fig)


def classify_face_colors(norms, z_vals, z_highlight=32.0, base_rgb=(0.38, 0.40, 0.44), hi_rgb=(0.72, 0.76, 0.82)):
    light = np.array([0.35, -0.35, 0.87])
    light /= np.linalg.norm(light)
    shade = 0.50 + 0.50 * np.clip(norms @ light, 0.0, 1.0)

    rgb = np.tile(np.array(base_rgb), (len(z_vals), 1))
    on_face = (z_vals >= z_highlight - 0.12) & (z_vals <= z_highlight + 0.12)
    above = z_vals > z_highlight + 0.12
    in_pocket = (z_vals >= z_highlight - 1.50) & (z_vals < z_highlight - 0.12)
    rgb[on_face] = np.array(hi_rgb)
    rgb[in_pocket] = np.array([0.86, 0.36, 0.20])  # anti-seep moats, sockets & bevels
    rgb[above] = np.array([0.14, 0.58, 0.52])      # alignment pegs & tenons
    return np.c_[rgb * shade[:, None], np.ones(len(z_vals))]


def draw_topdown_mesh(ax, mesh, z_highlight=32.0):
    up_mask = mesh.face_normals[:, 2] >= -0.05
    tris = mesh.triangles[up_mask]
    norms = mesh.face_normals[up_mask]
    z_mean = tris[:, :, 2].mean(axis=1)
    order = np.argsort(z_mean)
    tris = tris[order]
    norms = norms[order]
    z_sorted = z_mean[order]

    cols = classify_face_colors(norms, z_sorted, z_highlight=z_highlight)
    pc = PolyCollection(
        tris[:, :, :2],
        facecolors=cols,
        edgecolors=cols,
        linewidths=0.15,
        antialiased=False,
    )
    ax.add_collection(pc)


def slice_step_box(step_path, xmin, xmax, ymin, ymax, zmin, zmax):
    import cadquery as cq
    s = cq.importers.importStep(step_path)
    cutter = (
        cq.Workplane("XY")
        .box(xmax - xmin, ymax - ymin, zmax - zmin, centered=False)
        .translate((xmin, ymin, zmin))
    )
    sliced = s.intersect(cutter)
    verts, tris = sliced.val().tessellate(0.05)
    v_arr = np.array([[v.x, v.y, v.z] for v in verts])
    f_arr = np.array(tris)
    return trimesh.Trimesh(vertices=v_arr, faces=f_arr, process=True)


def render_features(out_path, plate_stl, pegs_stl, sockets_stl, pegs_step, sockets_step):
    from scipy.spatial import cKDTree

    m_plate = trimesh.load(plate_stl)
    s0, s1 = m_plate.split(only_watertight=False)
    dist, _ = cKDTree(s0.vertices[:, :2]).query(s1.vertices[:, :2])
    part_gap = float(dist.min())

    m_pegs = trimesh.load(pegs_stl)
    m_socks = trimesh.load(sockets_stl)

    fig = plt.figure(figsize=(21, 7.6), facecolor="white")
    gs = fig.add_gridspec(1, 3, width_ratios=[1.0, 1.32, 1.08], wspace=0.10)

    # ---- Panel 1: Bambu Lab P2S Build Plate (256 x 256 mm) ----
    ax1 = fig.add_subplot(gs[0, 0])
    ax1.set_facecolor("#ffffff")
    ax1.add_patch(patches.Rectangle((-128, -128), 256, 256, lw=2.2, ec="#1f2937", fc="#eef0f3"))
    ax1.add_patch(patches.Rectangle((-124, -124), 248, 248, lw=0.9, ls="--", ec="#9ca3af", fc="none"))
    ax1.add_patch(
        patches.Rectangle(
            (-128, -128), 20, 30, lw=1.2, ec="#dc2626", fc="#fca5a5", alpha=0.55, zorder=5
        )
    )
    ax1.text(
        -118, -113, "Cutter\nZone", color="#991b1b", fontsize=8, fontweight="bold",
        ha="center", va="center", zorder=6
    )

    draw_topdown_mesh(ax1, s0, z_highlight=32.0)
    draw_topdown_mesh(ax1, s1, z_highlight=32.0)
    ax1.set_xlim(-136, 136)
    ax1.set_ylim(-136, 136)
    ax1.set_aspect("equal")
    ax1.set_xlabel("Bed X (mm)", fontsize=10)
    ax1.set_ylabel("Bed Y (mm)", fontsize=10)
    ax1.set_title(
        f"1. Bambu Lab P2S 1-Plate Nest (256 × 256 mm)\n0 Supports • {part_gap:.1f} mm Gap • Cutter Clear",
        fontsize=12, fontweight="bold", pad=10,
    )

    # ---- Panel 2: Mating Faces Side-by-Side ----
    ax2 = fig.add_subplot(gs[0, 1])
    ax2.set_facecolor("#ffffff")
    m_pegs_disp = m_pegs.copy()
    m_socks_disp = m_socks.copy()
    # Half A spans X in [-60, 124] -> translate (+60, 0, 0) => [0, 184]
    m_pegs_disp.apply_translation((60.0, 0.0, 0.0))
    # Half B spans X in [-124, 60] -> translate (+333, 0, 0) => [209, 393] (25 mm gap)
    m_socks_disp.apply_translation((333.0, 0.0, 0.0))

    draw_topdown_mesh(ax2, m_pegs_disp, z_highlight=32.0)
    draw_topdown_mesh(ax2, m_socks_disp, z_highlight=32.0)

    ax2.text(
        92.0, -14, "Half A: Vented Pegs & Tenons",
        ha="center", va="top", fontsize=10.5, fontweight="bold", color="#0f766e"
    )
    ax2.text(
        301.0, -14, "Half B: Chamfered Sockets & Mortises",
        ha="center", va="top", fontsize=10.5, fontweight="bold", color="#374151"
    )

    leg_items = [
        patches.Patch(fc=(0.72, 0.76, 0.82), ec="#4b5563", label="Flat Seal Rim (Mating Face)"),
        patches.Patch(fc=(0.86, 0.36, 0.20), ec="none", label="Anti-Seep Glue Moats, Sockets & Bevels"),
        patches.Patch(fc=(0.14, 0.58, 0.52), ec="none", label="Octagonal Pegs & Stadium Tenons"),
    ]
    ax2.legend(
        handles=leg_items, loc="upper center", bbox_to_anchor=(0.5, 1.00),
        fontsize=9, framealpha=0.95, ncol=1
    )
    ax2.set_xlim(-8, 402)
    ax2.set_ylim(-32, 238)
    ax2.set_aspect("equal")
    ax2.set_axis_off()
    ax2.set_title(
        "2. Mating Faces (Looking Down at h = 32 mm)\n6 Alignment Points + Closed Glue Moats",
        fontsize=12, fontweight="bold", pad=10,
    )

    # ---- Panel 3: Zoomed Isometric Close-Up (Pier & Mid-Deck Mating Features) ----
    ax3 = fig.add_subplot(gs[0, 2], projection="3d")
    z_a = slice_step_box(pegs_step, 44.0, 122.0, 28.0, 50.0, 22.0, 40.0)
    z_b = slice_step_box(sockets_step, -122.0, -44.0, 28.0, 50.0, 22.0, 40.0)
    # Rotate z_b 180 deg around Z -> X in [44, 122], Y in [-47.6, -30.0]
    rz = np.eye(4); rz[0, 0] = -1.0; rz[1, 1] = -1.0
    z_b.apply_transform(rz)
    # Translate Y by +114 -> Y in [66.4, 84.0] (clean 18.8 mm gap beside z_a at [30.0, 47.6])
    z_b.apply_translation((0.0, 114.0, 0.0))

    combo = trimesh.util.concatenate([z_a, z_b])
    cols3 = classify_face_colors(combo.face_normals, combo.triangles_center[:, 2], z_highlight=32.0)

    pc3 = Poly3DCollection(
        combo.triangles,
        facecolors=cols3,
        edgecolors=cols3,
        linewidths=0.15,
        antialiased=False,
    )
    ax3.add_collection3d(pc3)

    b3 = combo.bounds
    c3 = b3.mean(axis=0)
    r3 = (b3[1] - b3[0]).max() * 0.49
    ax3.set_xlim(c3[0] - r3, c3[0] + r3)
    ax3.set_ylim(c3[1] - r3, c3[1] + r3)
    ax3.set_zlim(c3[2] - r3 * 0.40, c3[2] + r3 * 0.58)
    ax3.set_box_aspect((1, 1, 0.58))
    ax3.set_proj_type("ortho")
    ax3.view_init(40, -52)
    ax3.set_axis_off()

    # Clean elevated labels with leader lines and crisp pill backgrounds
    lbl_box_teal = dict(boxstyle="round,pad=0.22", fc="white", ec="#0f766e", lw=0.9, alpha=0.94)
    lbl_box_org = dict(boxstyle="round,pad=0.22", fc="white", ec="#c2410c", lw=0.9, alpha=0.94)

    callouts = [
        ((54.0, 43.8, 35.5), (50.0, 32.0, 44.0), "Deck Tenon", "#0f766e", lbl_box_teal),
        ((108.0, 38.8, 36.5), (124.0, 22.0, 33.5), "Octagonal\nVented Peg", "#0f766e", lbl_box_teal),
        ((108.0, 75.2, 32.0), (104.0, 84.0, 43.5), "Chamfered\nSocket + Trap", "#9a3412", lbl_box_org),
        ((78.0, 70.2, 32.0), (74.0, 82.0, 43.0), "Glue Moat +\n0.35 mm Bevel Rim", "#9a3412", lbl_box_org),
    ]
    for (px, py, pz), (lx, ly, lz), txt, col, box_kw in callouts:
        ax3.plot([px, lx], [py, ly], [pz, lz], color=col, lw=1.1, ls="-", zorder=20)
        ax3.text(lx, ly, lz, txt, color=col, fontsize=8.5, fontweight="bold", ha="center", va="center", bbox=box_kw, zorder=25)

    ax3.set_title(
        "3. Close-Up: Anchorage & Deck Mating Zone\nVented Peg • Chamfered Socket • Seal Rim + Moat",
        fontsize=12, fontweight="bold", pad=10,
    )

    fig.suptitle(
        "3D-Printability, Alignment & Anti-Glue-Seepage Features",
        fontsize=15.5,
        fontweight="bold",
        y=0.98,
    )
    plt.savefig(out_path, dpi=120, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    d = os.path.dirname(os.path.abspath(__file__))
    render_assembled(
        os.path.join(d, "bookend_split_assembled_preview.png"),
        os.path.join(d, "gg_bookend_half_pegs.stl"),
        os.path.join(d, "gg_bookend_half_sockets.stl"),
    )
    render_features(
        os.path.join(d, "bookend_split_features_preview.png"),
        os.path.join(d, "gg_bookend_p2s_plate.stl"),
        os.path.join(d, "gg_bookend_half_pegs.stl"),
        os.path.join(d, "gg_bookend_half_sockets.stl"),
        os.path.join(d, "gg_bookend_half_pegs.step"),
        os.path.join(d, "gg_bookend_half_sockets.step"),
    )
    print("Previews rendered successfully.")
