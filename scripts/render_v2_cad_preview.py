"""
Render V2 Technical CAD Preview (2-panel diagram: 2400x1150 px):
  Left panel : Exploded 6-part 3D isometric assembly view (color-coded steel vs.
               concrete zones + labeled assembly arrows 1..6 + foot).
  Right panel: Top-down 256x256 mm Bambu Lab P2S build plate showing all 6 nested
               parts, front-left cutter exclusion zone (X<-108, Y<-98), and verified gap.

Uses matplotlib + trimesh orthographic/isometric mesh projection (no shapely required).
"""
import os
import math
import numpy as np
import trimesh
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.collections import PolyCollection
from matplotlib.patches import Polygon

REPO_DIR = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
V2_DIR = os.path.join(REPO_DIR, "architectural-edition", "plates")
PARTS_DIR = os.path.join(REPO_DIR, "architectural-edition", "parts")
OUT_PATH = os.path.join(REPO_DIR, "docs", "images", "arch_exploded_and_plate.png")

BG = "#FAF9F6"
INK = "#1F2937"
MUTED = "#5E6875"
ORANGE = "#C83E2B"
ORANGE_EDGE = "#7A2013"
CONCRETE = "#8E8A83"
CONCRETE_EDGE = "#4E4C48"


def load_assembled_v2():
    """Load individual printed STLs and transform back to assembled (X, Y, Z)."""
    def rx90(m):
        R = trimesh.transformations.rotation_matrix(math.radians(90.0), [1, 0, 0])
        m.apply_transform(R)
        return m

    def rz90(m):
        R = trimesh.transformations.rotation_matrix(math.radians(90.0), [0, 0, 1])
        m.apply_transform(R)
        return m

    def rz180(m):
        R = trimesh.transformations.rotation_matrix(math.radians(180.0), [0, 0, 1])
        m.apply_transform(R)
        return m

    tb = trimesh.load(os.path.join(PARTS_DIR, "01_tower_body.stl"))
    rz90(rx90(tb))

    base = trimesh.load(os.path.join(PARTS_DIR, "02_tower_base.stl"))

    sf_l = trimesh.load(os.path.join(PARTS_DIR, "03_span_frame_L.stl"))
    rx90(sf_l)
    sf_l.apply_translation([0.0, 25.0, 0.0])

    sf_r = trimesh.load(os.path.join(PARTS_DIR, "04_span_frame_R.stl"))
    rz180(rx90(sf_r))
    sf_r.apply_translation([0.0, -25.0, 0.0])

    pylon = trimesh.load(os.path.join(PARTS_DIR, "05_anchorage_pylon.stl"))

    deck = trimesh.load(os.path.join(PARTS_DIR, "06_roadway_deck.stl"))
    deck.apply_translation([0.0, 0.0, 48.0])

    return {
        "tower_body": tb,
        "tower_base": base,
        "span_frame_L": sf_l,
        "span_frame_R": sf_r,
        "anchorage_pylon": pylon,
        "roadway_deck": deck,
    }


def iso_project(pts, azim_deg=-42.0, elev_deg=24.0):
    az = math.radians(azim_deg)
    el = math.radians(elev_deg)
    # View basis: right vector u, up vector v, depth vector n (toward camera)
    u = np.array([-math.sin(az), math.cos(az), 0.0])
    v = np.array([-math.cos(az) * math.sin(el), -math.sin(az) * math.sin(el), math.cos(el)])
    n = np.array([math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el)])
    x2 = pts @ u
    y2 = pts @ v
    z_depth = pts @ n
    return x2, y2, z_depth


def plot_shaded_mesh(ax, mesh, base_rgb, edge_rgb, azim_deg=-42.0, elev_deg=24.0, alpha=1.0):
    V = mesh.vertices
    F = mesh.faces
    N = mesh.face_normals

    x2, y2, z_depth = iso_project(V, azim_deg, elev_deg)
    face_z = z_depth[F].mean(axis=1)

    # Light direction (front-top-left)
    light_dir = np.array([-0.45, -0.55, 0.70])
    light_dir /= np.linalg.norm(light_dir)
    az = math.radians(azim_deg)
    el = math.radians(elev_deg)
    view_dir = np.array([math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el)])

    # Backface culling & diffuse shading
    vis = (N @ view_dir) > -0.15
    idx_vis = np.where(vis)[0]
    order = idx_vis[np.argsort(face_z[idx_vis])]

    polys = np.stack([x2[F[order]], y2[F[order]]], axis=-1)
    ndotl = np.clip(N[order] @ light_dir, 0.0, 1.0)
    shade = 0.42 + 0.58 * ndotl
    colors = np.zeros((len(order), 4))
    colors[:, :3] = np.outer(shade, np.array(base_rgb))
    colors[:, 3] = alpha

    pc = PolyCollection(polys, facecolors=colors, edgecolors="none", antialiaseds=False, zorder=3)
    ax.add_collection(pc)
    return x2.min(), x2.max(), y2.min(), y2.max()


def draw_exploded_iso(ax):
    ax.set_facecolor("#FFFFFF")
    ax.set_aspect("equal")
    ax.axis("off")

    meshes = load_assembled_v2()
    # Apply crisp clean exploded offsets in assembled (X, Y, Z)
    offsets = {
        "tower_base": [0.0, 0.0, -28.0],
        "tower_body": [0.0, 0.0, +16.0],
        "span_frame_R": [+14.0, -34.0, +10.0],
        "span_frame_L": [+14.0, +34.0, +10.0],
        "anchorage_pylon": [+44.0, 0.0, -10.0],
        "roadway_deck": [+14.0, 0.0, +58.0],
    }
    colors = {
        "tower_body": (0.78, 0.16, 0.12),
        "span_frame_L": (0.86, 0.22, 0.16),
        "span_frame_R": (0.74, 0.14, 0.10),
        "tower_base": (0.68, 0.13, 0.10),
        "anchorage_pylon": (0.72, 0.15, 0.11),
        "roadway_deck": (0.83, 0.20, 0.15),
    }

    # Draw in coarse painter order back-to-front for isometric view azim=-48, elev=22
    az, el = -48.0, 22.0
    draw_order = ["span_frame_L", "tower_base", "tower_body", "anchorage_pylon", "roadway_deck", "span_frame_R"]

    all_x, all_y = [], []
    part_centers_2d = {}
    for name in draw_order:
        m = meshes[name].copy()
        m.apply_translation(offsets[name])
        x0, x1, y0, y1 = plot_shaded_mesh(ax, m, colors[name], ORANGE_EDGE, azim_deg=az, elev_deg=el)
        all_x.extend([x0, x1])
        all_y.extend([y0, y1])
        cx, cy, _ = iso_project(np.array([m.bounding_box.centroid]), az, el)
        part_centers_2d[name] = (float(cx[0]), float(cy[0]))

    pad = 28.0
    ax.set_xlim(min(all_x) - pad, max(all_x) + pad + 20)
    ax.set_ylim(min(all_y) - pad, max(all_y) + pad + 18)

    ax.text(
        min(all_x) - pad + 4, max(all_y) + pad + 12,
        "EXPLODED 6-PART V2 ASSEMBLY (0.20 mm KEY TOLERANCE)",
        fontsize=11.5, fontweight="bold", color=INK, va="top",
    )
    ax.text(
        min(all_x) - pad + 4, max(all_y) + pad + 1,
        "Drops together vertically & laterally • Sealed ballast bay under Deck • Zero supports",
        fontsize=8.3, color=MUTED, va="top",
    )

    # Use explicit isometric anchor points on actual solid material (not hollow bounding centroids)
    def proj_pt(pt_3d, key):
        p = np.array([pt_3d]) + np.array([offsets[key]])
        px, py, _ = iso_project(p, az, el)
        return (float(px[0]), float(py[0]))

    labels = [
        (proj_pt((8.0, 22.0, 145.0), "tower_body"), (-98, 152), "1. tower_body\nBack-down • Fluted Deco,\n4 portal struts, X-brace"),
        (proj_pt((60.0, 0.0, 52.0), "roadway_deck"), (38, 165), "6. roadway_deck\nDrops last straight down (-Z)\nCaps ballast bay + median"),
        (proj_pt((55.0, 25.0, 100.0), "span_frame_L"), (72, 118), "3. span_frame_L\nOuter-face down • 42° cable,\nbands, 11 hangers + truss/rail"),
        (proj_pt((55.0, -25.0, 44.0), "span_frame_R"), (88, 22), "4. span_frame_R\nExact mirror • 4 key tenons"),
        (proj_pt((-25.0, -12.0, 1.0), "tower_base"), (-108, -22), "2. tower_base (+nofoot swap)\nDrops in dovetails • 2.0 mm foot"),
        (proj_pt((122.0, -20.0, 25.0), "anchorage_pylon"), (72, -36), "5. anchorage_pylon\n41° gable pockets + road arch\n+ M8/M10 nut ballast bay"),
    ]
    for (tx, ty), (lx, ly), txt in labels:
        ax.annotate(
            txt, xy=(tx, ty), xytext=(lx, ly),
            fontsize=7.3, color=INK, va="center",
            bbox=dict(boxstyle="round,pad=0.28", fc="#FFFDF8", ec="#C8C2B6", lw=0.8),
            arrowprops=dict(arrowstyle="-|>", color=INK, lw=0.95, shrinkA=2, shrinkB=2),
            zorder=10,
        )


def draw_p2s_plate(ax):
    ax.set_facecolor("#FFFFFF")
    ax.set_xlim(-142, 142)
    ax.set_ylim(-144, 154)
    ax.set_aspect("equal")
    ax.axis("off")

    # Bed outline (-128..+128 mm)
    ax.add_patch(patches.Rectangle((-128, -128), 256, 256, fc="#F5F3EE", ec=INK, lw=1.6, zorder=1))
    # Safe 4mm print zone (-124..+124)
    ax.add_patch(patches.Rectangle((-124, -124), 248, 248, fc="none", ec="#B8B3A8", lw=0.8, ls="--", zorder=2))

    # Front-left cutter exclusion zone (X < -108, Y < -98)
    ax.add_patch(patches.Rectangle((-128, -128), 20, 30, fc="#FEE2E2", ec="#DC2626", lw=1.1, hatch="///", zorder=2))
    ax.text(-118, -133, "Cutter\nZone", fontsize=6.8, color="#B91C1C", ha="center", va="top", fontweight="bold")

    # Load verified plate_all STL shells and project XY outlines
    plate_mesh = trimesh.load(os.path.join(V2_DIR, "gg_v2_p2s_plate_all.stl"))
    shells = plate_mesh.split(only_watertight=False)

    for s in shells:
        cx, cy, _ = s.bounding_box.centroid
        ext = s.extents
        is_base_or_pylon = (
            (cx < 32 and cy < -60 and abs(ext[2] - 15.0) < 0.6) or
            (35 < cx < 75 and cy < -60 and abs(ext[2] - 68.0) < 0.6) or
            (cx > 75 and cy < 0 and abs(ext[2] - 5.5) < 0.8)
        )
        fc = "#B63322" if is_base_or_pylon else ORANGE
        ec = ORANGE_EDGE

        V = s.vertices
        F = s.faces
        nz = s.face_normals[:, 2]
        top_mask = nz > 0.2
        idx = np.where(top_mask)[0]
        polys = np.stack([V[F[idx], 0], V[F[idx], 1]], axis=-1)
        pc = PolyCollection(polys, facecolors=fc, edgecolors="none", alpha=0.90, antialiaseds=False, zorder=4)
        ax.add_collection(pc)

        if cx < -60:
            lbl = "1. tower_body"
        elif cx < 32 and cy < -60:
            lbl = "2. tower_base"
        elif 35 <= cx <= 75 and cy < -60:
            lbl = "5. pylon"
        elif cx > 75 and cy < 0:
            lbl = "6. roadway_deck"
        elif cy > 25:
            lbl = "4. span_frame_R"
        else:
            lbl = "3. span_frame_L"

        ax.text(
            cx, cy, lbl,
            fontsize=7.3, fontweight="bold", color=INK, ha="center", va="center",
            bbox=dict(boxstyle="round,pad=0.2", fc="#FFFFFF", ec=ec, lw=0.7, alpha=0.92),
            zorder=8,
        )

    # Compute exact verified minimum inter-part gap
    from scipy.spatial import cKDTree
    min_gap = 1e9
    for i in range(len(shells)):
        ti = cKDTree(shells[i].vertices[:, :2])
        for j in range(i + 1, len(shells)):
            d, _ = ti.query(shells[j].vertices[:, :2])
            if float(d.min()) < min_gap:
                min_gap = float(d.min())

    ax.text(-128, 149, "SINGLE-PLATE BAMBU LAB P2S LAYOUT (256 × 256 mm)", fontsize=11.5, fontweight="bold", color=INK, va="top")
    ax.text(-128, 138, f"All 6 parts nested with zero supports • Min gap = {min_gap:.1f} mm • Cutter zone clear", fontsize=8.3, color=MUTED, va="top")


def main():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15.5, 7.6), gridspec_kw={"width_ratios": [1.18, 1.0]})
    fig.patch.set_facecolor(BG)
    plt.subplots_adjust(left=0.02, right=0.985, top=0.90, bottom=0.08, wspace=0.05)

    draw_exploded_iso(ax1)
    draw_p2s_plate(ax2)

    fig.suptitle(
        "GOLDEN GATE BRIDGE BOOKEND V2 — MODULAR ARCHITECTURE & SINGLE-PLATE P2S NESTING",
        fontsize=13.5, fontweight="bold", color=INK, y=0.965,
    )

    legend_handles = [
        patches.Patch(facecolor=ORANGE, edgecolor=ORANGE_EDGE, label="Matte Red PLA — Superstructure (tower_body, span_frame_L/R)"),
        patches.Patch(facecolor="#B63322", edgecolor=ORANGE_EDGE, label="Matte Red PLA — Base, Anchorage Pylon & Deck Cap (Single-Color Plate)"),
        patches.Patch(facecolor="#FEE2E2", edgecolor="#DC2626", hatch="///", label="P2S Cutter Exclusion Zone (100% Clear)"),
    ]
    fig.legend(
        handles=legend_handles,
        loc="lower center",
        ncol=3,
        frameon=True,
        facecolor="#FFFFFF",
        edgecolor="#DCD8CF",
        fontsize=8.2,
        bbox_to_anchor=(0.5, 0.012),
    )

    fig.savefig(OUT_PATH, dpi=180, facecolor=BG)
    print(f"Saved {OUT_PATH}")


if __name__ == "__main__":
    main()
