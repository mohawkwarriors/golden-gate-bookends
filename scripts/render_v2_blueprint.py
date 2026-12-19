"""
Render annotated V1 Current vs. V2 Proposed engineering callout blueprint (2790x1368 PNG).
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyBboxPatch, Polygon

import os
REPO_DIR = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
OUT_PATH = os.path.join(REPO_DIR, "docs", "images", "blueprint_express_vs_architectural.png")

BG = "#FAF9F6"
PANEL_BG = "#FFFFFF"
GRID_COL = "#ECE9E1"
INK = "#1F2937"
MUTED = "#5E6875"
ORANGE = "#C83E2B"
ORANGE_DARK = "#8F281A"
ORANGE_LIGHT = "#E66E5A"
CONCRETE = "#B43222"
CONCRETE_DARK = "#7D1E12"
CONCRETE_LIGHT = "#E9C5BE"
BLUE_ACCENT = "#1D4ED8"


def cable_z_v1(x):
    t = (104.0 - x) / 97.0
    return 55.0 + 116.0 * (t * t)


def cable_z_v2(x):
    t = (118.0 - x) / 111.0
    return 62.0 + 112.0 * (t ** 2.15)


def draw_v1(ax):
    ax.set_facecolor(PANEL_BG)
    ax.set_xlim(-78, 178)
    ax.set_ylim(-24, 210)
    ax.set_aspect("equal")
    ax.axis("off")

    for gx in range(-60, 161, 20):
        ax.plot([gx, gx], [-4, 192], color=GRID_COL, lw=0.6, zorder=0)
    for gz in range(0, 181, 20):
        ax.plot([-68, 170], [gz, gz], color=GRID_COL, lw=0.6, zorder=0)

    ax.plot([-72, 168], [0, 0], color=INK, lw=1.4, zorder=2)

    ax.text(
        -72, 201, "CURRENT V1  (124 × 64 × 180 mm)",
        fontsize=12.5, fontweight="bold", color=INK, va="top",
    )
    ax.text(
        -72, 190, "Single-color stylized baseline • 9 hangers • 8-bay unaligned Warren truss",
        fontsize=8.4, color=MUTED, va="top",
    )

    # 2.0 mm slim foot X in [-60, 0]
    foot = Polygon([(-60, 0), (0, 0), (0, 2.0), (-59, 2.0), (-60, 1.0)],
                   facecolor=ORANGE, edgecolor=ORANGE_DARK, lw=0.8, zorder=3)
    ax.add_patch(foot)

    # Tower plinth & front pier
    ax.add_patch(patches.Rectangle((0, 0), 18, 10, fc=ORANGE, ec=ORANGE_DARK, lw=0.8, zorder=3))
    ax.add_patch(patches.Rectangle((92, 0), 32, 10, fc=ORANGE, ec=ORANGE_DARK, lw=0.8, zorder=3))
    ax.add_patch(patches.Rectangle((96, 10), 24, 37.6, fc=ORANGE, ec=ORANGE_DARK, lw=0.8, zorder=3))
    ax.add_patch(Polygon([(94, 47), (120, 47), (120, 56), (106, 62), (94, 52)],
                         fc=ORANGE, ec=ORANGE_DARK, lw=0.8, zorder=3))

    # Stepped rectangular tower leg (plain)
    for x1, z0, z1 in [(14.0, 10, 62), (12.6, 62, 108), (11.2, 108, 148), (10.0, 148, 176), (11.2, 176, 180)]:
        ax.add_patch(patches.Rectangle((0, z0), x1, z1 - z0, fc=ORANGE, ec=ORANGE_DARK, lw=0.7, zorder=4))

    for x0, x1, z0, z1 in [(1.5, 12.5, 28, 36.5), (1.2, 11.2, 86, 95), (1.0, 10.2, 122, 131), (0.8, 9.8, 156, 165)]:
        ax.add_patch(patches.Rectangle((x0, z0), x1 - x0, z1 - z0, fc=ORANGE_DARK, ec=ORANGE_DARK, alpha=0.45, lw=0.5, zorder=3))

    # Road deck + solid railing
    ax.add_patch(patches.Rectangle((6, 40.0), 102, 7.6, fc=ORANGE, ec=ORANGE_DARK, lw=0.8, zorder=4))
    ax.add_patch(patches.Rectangle((10, 47.4), 90, 3.4, fc=ORANGE, ec=ORANGE_DARK, lw=0.7, zorder=4))

    # 8-bay unaligned Warren truss
    ax.add_patch(patches.Rectangle((10, 38.6), 90, 1.6, fc=ORANGE, ec=ORANGE_DARK, lw=0.6, zorder=4))
    ax.add_patch(patches.Rectangle((10, 32.0), 90, 2.0, fc=ORANGE, ec=ORANGE_DARK, lw=0.6, zorder=4))
    pitch = (98.0 - 12.0) / 8.0
    for i in range(8):
        xa = 12.0 + i * pitch
        ax.plot([xa, xa + 0.5 * pitch, xa + pitch], [33.5, 39.2, 33.5], color=ORANGE, lw=2.4, zorder=4)

    # 9 thick 3.2 mm hangers
    for hx in [22, 31, 40, 49, 58, 67, 76, 85, 93]:
        ax.add_patch(patches.Rectangle((hx - 1.6, 45.0), 3.2, cable_z_v1(hx) - 45.0,
                                       fc=ORANGE, ec=ORANGE_DARK, lw=0.5, zorder=3))

    # Main parabolic cable (6.4 mm wide ribbon)
    xs = np.linspace(5.5, 106.0, 40)
    zs = np.array([cable_z_v1(x) for x in xs])
    dx = np.gradient(xs)
    dz = np.gradient(zs)
    ln = np.hypot(dx, dz)
    nx, nz = -dz / ln, dx / ln
    w = 3.2
    poly_pts = list(zip(xs + w * nx, zs + w * nz)) + list(reversed(list(zip(xs - w * nx, zs - w * nz))))
    ax.add_patch(Polygon(poly_pts, fc=ORANGE, ec=ORANGE_DARK, lw=0.8, zorder=5))

    ax.plot([-8, 128], [43.8, 43.8], ls="--", color=MUTED, lw=0.8, alpha=0.7)
    ax.text(129, 44.5, "Deck @ 24% height", fontsize=7.5, color=MUTED, va="bottom")

    v1_notes = [
        ((10.5, 178), (36, 170), "Flat rectangular saddle cap\n& plain un-fluted tower tiers"),
        ((11.5, 127), (36, 136), "3 above-deck portal struts\n(64 mm wide stance)"),
        ((46, 100), (56, 110), "Thick 6.4 mm ribbon cable\n& 9 chunky 3.2 mm hangers\n(no cable-band collars)"),
        ((58, 50), (42, 68), "Solid 3.4 mm curb wall\nover 7.6 mm thick deck slab"),
        ((62, 33), (24, 16), "8-bay Warren truss\n(unaligned with hangers)"),
        ((114, 52), (124, 76), "Boxy front pier\nwith sloped triangle cap"),
    ]
    for (xy, xyt, txt) in v1_notes:
        ax.annotate(
            txt, xy=xy, xytext=xyt,
            fontsize=7.4, color=MUTED, va="center",
            bbox=dict(boxstyle="round,pad=0.28", fc="#F5F4F0", ec="#DCD8CF", lw=0.7),
            arrowprops=dict(arrowstyle="->", color=MUTED, lw=0.8, shrinkA=2, shrinkB=2),
            zorder=8,
        )

    ax.plot([0, 0], [-6, 184], ls=":", color=INK, lw=0.9, alpha=0.55)
    ax.text(-32, -10.5, "2.0 mm Foot (-60 mm)", fontsize=7.3, color=MUTED, ha="center")
    ax.text(3, -10.5, "Flush Book Face (X=0)", fontsize=7.3, color=INK, ha="left")


def draw_v2(ax):
    ax.set_facecolor(PANEL_BG)
    ax.set_xlim(-82, 278)
    ax.set_ylim(-24, 210)
    ax.set_aspect("equal")
    ax.axis("off")

    for gx in range(-60, 261, 20):
        ax.plot([gx, gx], [-4, 192], color=GRID_COL, lw=0.6, zorder=0)
    for gz in range(0, 181, 20):
        ax.plot([-68, 268], [gz, gz], color=GRID_COL, lw=0.6, zorder=0)

    ax.plot([-72, 165], [0, 0], color=INK, lw=1.4, zorder=2)

    ax.text(
        -76, 201, "ARCHITECTURAL EDITION V2  (134 × 59 × 180 mm)",
        fontsize=12.5, fontweight="bold", color=INK, va="top",
    )
    ax.text(
        -76, 190, "Fluted Art Deco towers • 4 portal struts • 11 hangers (5-wall) + 1:1 truss • Terraced pylon",
        fontsize=8.4, color=MUTED, va="top",
    )

    # 2.0 mm slim foot X in [-60, 0]
    foot = Polygon([(-60, 0), (0, 0), (0, 2.0), (-59, 2.0), (-60, 1.0)],
                   facecolor=CONCRETE, edgecolor=CONCRETE_DARK, lw=0.8, zorder=3)
    ax.add_patch(foot)

    # Stepped Art Deco Concrete Pier Pedestal under Tower (X = 0..19, Z = 0..15)
    ax.add_patch(patches.Rectangle((-1.0, 0), 21.0, 6.5, fc=CONCRETE, ec=CONCRETE_DARK, lw=0.8, zorder=3))
    ax.add_patch(patches.Rectangle((0.0, 6.5), 18.0, 5.0, fc=CONCRETE, ec=CONCRETE_DARK, lw=0.8, zorder=3))
    ax.add_patch(patches.Rectangle((0.5, 11.5), 16.0, 4.0, fc=CONCRETE, ec=CONCRETE_DARK, lw=0.8, zorder=3))

    # Below-deck gusseted X-brace inside pier
    ax.plot([3, 13], [16, 42], color=ORANGE_DARK, lw=2.0, zorder=3)
    ax.plot([13, 3], [16, 42], color=ORANGE_DARK, lw=2.0, zorder=3)

    # Vertically fluted stepped Art Deco steel tower legs
    tiers = [(14.6, 15.5, 64), (13.0, 64, 106), (11.5, 106, 142), (10.0, 142, 173)]
    for x1, z0, z1 in tiers:
        ax.add_patch(patches.Rectangle((0, z0), x1, z1 - z0, fc=ORANGE, ec=ORANGE_DARK, lw=0.75, zorder=4))
        for fx in [3.2, 6.5, min(9.5, x1 - 1.5)]:
            if fx < x1 - 0.8:
                ax.plot([fx, fx], [z0 + 1.5, z1 - 1.5], color=ORANGE_DARK, lw=0.7, alpha=0.8, zorder=5)
    crown = Polygon([(0, 173), (11.4, 173), (11.4, 176.5), (9.0, 180.0), (2.2, 180.0), (0, 177.5)],
                    fc=ORANGE, ec=ORANGE_DARK, lw=0.8, zorder=5)
    ax.add_patch(crown)

    # Terraced Art Deco Concrete Anchorage Pylon (X = 110..140, Z = 0..68)
    pylon_pts = [
        (108, 0), (140, 0), (140, 10), (137, 10), (137, 50),
        (132, 54), (132, 64), (124, 68), (114, 68), (110, 62), (110, 10), (108, 10)
    ]
    ax.add_patch(Polygon(pylon_pts, fc=CONCRETE, ec=CONCRETE_DARK, lw=0.8, zorder=3))
    for fx in [115, 121, 127, 133]:
        ax.plot([fx, fx], [12, 62 if fx < 131 else 51], color=CONCRETE_DARK, lw=0.65, alpha=0.65, zorder=4)
    arch = Polygon([(117, 10), (130, 10), (130, 32), (127.5, 36.5), (123.5, 38), (119.5, 36.5), (117, 32)],
                   fc=CONCRETE_LIGHT, ec=CONCRETE_DARK, lw=0.7, zorder=4)
    ax.add_patch(arch)

    # Thinner Deck @ ~29% height (Z = 51..55.2 mm)
    ax.add_patch(patches.Rectangle((6, 51.0), 108, 3.2, fc=ORANGE, ec=ORANGE_DARK, lw=0.75, zorder=4))
    ax.add_patch(patches.Rectangle((8, 54.0), 104, 1.3, fc=CONCRETE, ec=CONCRETE_DARK, lw=0.6, zorder=5))

    # Open-slotted Art Deco parapet railing
    ax.add_patch(patches.Rectangle((10, 57.6), 100, 1.1, fc=ORANGE, ec=ORANGE_DARK, lw=0.6, zorder=5))
    for rx in np.arange(11.5, 110.0, 4.2):
        ax.add_patch(patches.Rectangle((rx, 55.2), 1.2, 2.5, fc=ORANGE, ec=ORANGE_DARK, lw=0.4, zorder=5))

    # Deeper 1:1 aligned Vertical-Post + Diagonal Stiffening Truss (Z = 40.5..51.0, 10.5 mm deep)
    ax.add_patch(patches.Rectangle((10, 40.5), 100, 1.6, fc=ORANGE, ec=ORANGE_DARK, lw=0.6, zorder=4))
    ax.add_patch(patches.Rectangle((10, 49.4), 100, 1.6, fc=ORANGE, ec=ORANGE_DARK, lw=0.6, zorder=4))
    hxs = np.linspace(19.0, 107.0, 14)
    for idx, hx in enumerate(hxs):
        cz = cable_z_v2(hx)
        ax.add_patch(patches.Rectangle((hx - 0.9, 51.0), 1.8, cz - 51.0,
                                       fc=ORANGE, ec=ORANGE_DARK, lw=0.4, zorder=3))
        ax.add_patch(patches.Rectangle((hx - 0.9, 41.8), 1.8, 7.8,
                                       fc=ORANGE, ec=ORANGE_DARK, lw=0.4, zorder=4))
        if idx < len(hxs) - 1:
            nx_h = hxs[idx + 1]
            if idx % 2 == 0:
                ax.plot([hx, nx_h], [49.4, 42.1], color=ORANGE, lw=1.7, zorder=4)
            else:
                ax.plot([hx, nx_h], [42.1, 49.4], color=ORANGE, lw=1.7, zorder=4)

    # Rounded 4.8 mm main cable + raised cable-band collars
    xs2 = np.linspace(6.0, 118.0, 50)
    zs2 = np.array([cable_z_v2(x) for x in xs2])
    dx2 = np.gradient(xs2)
    dz2 = np.gradient(zs2)
    ln2 = np.hypot(dx2, dz2)
    nx2, nz2 = -dz2 / ln2, dx2 / ln2
    w2 = 2.4
    poly2 = list(zip(xs2 + w2 * nx2, zs2 + w2 * nz2)) + list(reversed(list(zip(xs2 - w2 * nx2, zs2 - w2 * nz2))))
    ax.add_patch(Polygon(poly2, fc=ORANGE, ec=ORANGE_DARK, lw=0.75, zorder=5))
    ax.plot(xs2 + 0.6 * nx2, zs2 + 0.6 * nz2, color=ORANGE_LIGHT, lw=1.1, zorder=6)

    for hx in hxs:
        cz = cable_z_v2(hx)
        t_idx = int(np.argmin(np.abs(xs2 - hx)))
        tx, tz = dx2[t_idx] / ln2[t_idx], dz2[t_idx] / ln2[t_idx]
        nx_c, nz_c = -tz, tx
        bw, bh = 1.6, 3.0
        band_pts = [
            (hx - bw * tx + bh * nx_c, cz - bw * tz + bh * nz_c),
            (hx + bw * tx + bh * nx_c, cz + bw * tz + bh * nz_c),
            (hx + bw * tx - bh * nx_c, cz + bw * tz - bh * nz_c),
            (hx - bw * tx - bh * nx_c, cz - bw * tz - bh * nz_c),
        ]
        ax.add_patch(Polygon(band_pts, fc=ORANGE_DARK, ec=INK, lw=0.45, zorder=6))

    # Hidden ballast M10 steel-nut cavities & bottom anti-slip pad pockets
    ax.add_patch(FancyBboxPatch((3.5, 2.5), 11.0, 9.5, boxstyle="round,pad=0.3",
                                fc="none", ec=BLUE_ACCENT, lw=1.1, ls="--", zorder=7))
    ax.add_patch(FancyBboxPatch((116.5, 2.5), 16.0, 9.5, boxstyle="round,pad=0.3",
                                fc="none", ec=BLUE_ACCENT, lw=1.1, ls="--", zorder=7))
    ax.add_patch(patches.Rectangle((1.5, 0.0), 15.0, 1.2, fc="none", ec=BLUE_ACCENT, lw=1.0, ls=":", zorder=7))
    ax.add_patch(patches.Rectangle((111.0, 0.0), 26.0, 1.2, fc="none", ec=BLUE_ACCENT, lw=1.0, ls=":", zorder=7))

    # ---- Front-Tower Portal Inset Comparison (Top-Right Open Bay: X=158..268, Z=106..184) ----
    ix0, iy0 = 160, 118
    ax.add_patch(FancyBboxPatch((ix0, iy0 - 15), 110, 77, boxstyle="round,pad=1.5",
                                fc="#F7F6F2", ec="#CFCAC0", lw=0.9, zorder=2))
    ax.text(ix0 + 55, iy0 + 58, "FRONT TOWER PORTAL COMPARISON",
            fontsize=7.6, fontweight="bold", color=INK, ha="center", va="top")

    # Small V1 front silhouette
    vx = ix0 + 18
    ax.add_patch(patches.Rectangle((vx, iy0 + 5), 4.5, 42, fc="#B95B4D", ec=ORANGE_DARK, lw=0.5, zorder=3))
    ax.add_patch(patches.Rectangle((vx + 18, iy0 + 5), 4.5, 42, fc="#B95B4D", ec=ORANGE_DARK, lw=0.5, zorder=3))
    for sz in [12, 24, 32.5, 40]:
        ax.add_patch(patches.Rectangle((vx + 4.5, iy0 + sz), 13.5, 2.4, fc="#B95B4D", ec=ORANGE_DARK, lw=0.4, zorder=3))
    ax.text(vx + 11.2, iy0 + 2, "V1: 64 mm\n3 upper struts", fontsize=6.6, color=MUTED, ha="center", va="top")

    # V2 front silhouette
    ux = ix0 + 68
    ax.add_patch(patches.Rectangle((ux, iy0 + 5), 4.0, 43, fc=ORANGE, ec=ORANGE_DARK, lw=0.6, zorder=4))
    ax.add_patch(patches.Rectangle((ux + 16.0, iy0 + 5), 4.0, 43, fc=ORANGE, ec=ORANGE_DARK, lw=0.6, zorder=4))
    ax.add_patch(patches.Rectangle((ux - 1.2, iy0 + 1.5), 6.2, 3.5, fc=CONCRETE, ec=CONCRETE_DARK, lw=0.5, zorder=4))
    ax.add_patch(patches.Rectangle((ux + 15.0, iy0 + 1.5), 6.2, 3.5, fc=CONCRETE, ec=CONCRETE_DARK, lw=0.5, zorder=4))
    for sz in [14.5, 23.5, 31.0, 37.5, 42.8]:
        ax.add_patch(patches.Rectangle((ux + 4.0, iy0 + sz), 12.0, 2.2, fc=ORANGE, ec=ORANGE_DARK, lw=0.4, zorder=4))
        for cx in [ux + 4.0, ux + 14.6]:
            ax.add_patch(patches.Rectangle((cx, iy0 + sz - 1.2), 1.4, 1.2, fc=ORANGE, ec="none", zorder=4))
    ax.plot([ux + 10.0, ux + 10.0], [iy0 + 14, iy0 + 45], color=ORANGE_DARK, lw=0.7, ls="--", zorder=5)
    ax.text(ux + 10.0, iy0 + 2, "V2: 59 mm\n4 Deco struts (0 seam)", fontsize=6.6, color=INK, fontweight="bold", ha="center", va="top")

    # ---- 6 Numbered Callouts (strictly non-overlapping, wide margins) ----
    callouts = [
        ("1", (10.5, 175), (28, 166),
         "1. Fluted Art Deco Tower & Crown\nStepped cellular flutes, 4 upper struts\nwith 45° haunches, sculpted cable saddle"),
        ("2", (54, cable_z_v2(54)), (48, 134),
         "2. 45° Beveled 5.0 mm Cable & 11 Hangers\nRaised cast-steel cable bands + sturdy\n2.0 mm (5-wall) vertical suspenders"),
        ("3", (88, 49.5), (156, 84),
         "3. 1:1 Stiffening Truss & Slotted Rail\nVertical truss posts aligned under every\nhanger (10.2 mm deep) + open parapet rail"),
        ("4", (134, 58), (156, 48),
         "4. Terraced Deco Anchorage Pylon\nFluted Z=68 mm pylon with 41.3° arched\nportal replacing boxy front pier"),
        ("5", (2, 52), (-78, 92),
         "5. 27% Deck & Stepped Pier Pedestals\nHigher deck opens space for 3-tier\nDeco pier pedestals & gusseted X-brace"),
        ("6", (15, 7), (26, 17),
         "6. Sealed Ballast Bay & 2.0 mm Foot\nTop-open 14×29×13.5 mm M8/M10 nut bay\nunder deck + unbroken 58×2.0 mm foot"),
    ]
    for num, xy, xyt, txt in callouts:
        ax.annotate(
            txt, xy=xy, xytext=xyt,
            fontsize=7.3, color=INK, va="center", ha="left",
            bbox=dict(boxstyle="round,pad=0.32", fc="#FFFDF8", ec="#C8C2B6", lw=0.8),
            arrowprops=dict(arrowstyle="-|>", color=ORANGE_DARK if num != "6" else BLUE_ACCENT, lw=1.0, shrinkA=2, shrinkB=2),
            zorder=9,
        )
    # Extra secondary dashed arrow from Callout 6 to anchorage pylon ballast pocket
    ax.annotate(
        "", xy=(117, 7), xytext=(105, 17),
        arrowprops=dict(arrowstyle="-|>", color=BLUE_ACCENT, lw=0.9, ls="--", shrinkA=2, shrinkB=2),
        zorder=9,
    )

    ax.plot([0, 0], [-6, 184], ls=":", color=INK, lw=0.9, alpha=0.55)
    ax.text(-32, -10.5, "2.0 mm Foot (-60 mm)", fontsize=7.3, color=MUTED, ha="center")
    ax.text(3, -10.5, "Flush Book Face (X=0)", fontsize=7.3, color=INK, ha="left")


def main():
    # Equal physical millimeter scale: ax1 width 256 (178 - (-78)), ax2 width 360 (278 - (-82))
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16.5, 7.6), gridspec_kw={"width_ratios": [256, 360]})
    fig.patch.set_facecolor(BG)
    plt.subplots_adjust(left=0.015, right=0.99, top=0.90, bottom=0.10, wspace=0.03)

    draw_v1(ax1)
    draw_v2(ax2)

    fig.suptitle(
        "GOLDEN GATE BRIDGE BOOKEND — ARCHITECTURAL REALISM UPGRADE (V1 CURRENT → V2 PROPOSED)",
        fontsize=14, fontweight="bold", color=INK, y=0.965,
    )

    legend_handles = [
        patches.Patch(facecolor=ORANGE, edgecolor=ORANGE_DARK, label="Matte Red PLA — Superstructure (Fluted Tower, Cable, Hangers, Truss & Rail)"),
        patches.Patch(facecolor=CONCRETE, edgecolor=CONCRETE_DARK, label="Matte Red PLA — Base, Pedestals, Deck Cap & Anchorage Pylon"),
        patches.Patch(facecolor="none", edgecolor=BLUE_ACCENT, linestyle="--", linewidth=1.2, label="Internal M8/M10 Nut Ballast Cavity & Anti-Slip Pad Zones"),
    ]
    fig.legend(
        handles=legend_handles,
        loc="lower center",
        ncol=3,
        frameon=True,
        facecolor="#FFFFFF",
        edgecolor="#DCD8CF",
        fontsize=8.3,
        bbox_to_anchor=(0.5, 0.012),
    )

    fig.savefig(OUT_PATH, dpi=180, facecolor=BG)
    print(f"Saved {OUT_PATH}")


if __name__ == "__main__":
    main()
