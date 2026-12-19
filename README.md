<div align="center">

# GOLDEN GATE BRIDGE BOOKENDS

**Parametric Industrial Design · Zero-Support DFAM · Standard `0.4 mm` FDM Ready**

*Two distinct structural interpretations of Irving Morrow’s Art Deco icon—engineered from the ground up in CadQuery for support-free 3D printing in Matte Red, effortless assembly, and quiet architectural presence on a shelf.*

[![CAD](https://img.shields.io/badge/Parametric%20CAD-CadQuery%202.x-1f2937?style=flat-square)](#parametric-cad--verification)
[![Formats](https://img.shields.io/badge/Formats-STEP%20%2B%20STL-C83E2B?style=flat-square)](#downloads--file-architecture)
[![Supports](https://img.shields.io/badge/Overhangs%20%3E45%C2%B0-0.00%20mm%C2%B2-0f766e?style=flat-square)](#two-editions-compared-architectural-vs-express)
[![Nozzle](https://img.shields.io/badge/Tuned%20For-0.4%20mm%20FDM%20Nozzle-4b5563?style=flat-square)](#recommended-print-settings)

[Architectural Edition](#the-architectural-edition) · [Express Edition](#the-express-edition) · [Two Editions Compared](#two-editions-compared-architectural-vs-express) · [Material & Finish](#material-texture--color-direction) · [Print & Assembly](#recommended-print-settings) · [Downloads](#downloads--file-architecture)

<br>

<img src="docs/images/arch_store_hero_books.jpg" alt="Golden Gate Bridge Bookends Architectural Edition on Travertine Plinth" width="100%">

*Golden Gate Bridge Bookends — **Architectural Edition** printed in single-color Matte Red PLA.*

</div>

---

## Design Brief & Industrial Design Thesis

Most 3D-printed bridge bookends fail for one of two predictable reasons: either they print upright as one monolithic silhouette—forcing dozens of ugly support scars under the roadway deck and weak cross-layer suspension cables—or they simplify the landmark until it reads like a flat laser-cut toy.

This project approaches the bookend as a **real architectural desk object** shaped around three competing engineering constraints:

1. **Continuous-Fiber Book-Holding Physics:** The load from a heavy row of hardcovers pushes horizontally at `X = 0` and tries to tip the tower outward. Rather than printing layers vertically across the bending axis, every load-bearing tower leg and slim `2.0 mm` under-book slide foot is oriented so **continuous XY extrusion strands** carry tension cleanly around the base.
2. **Zero-Support `0.4 mm` Nozzle Aesthetics:** Every geometry decision—from `40.8°–41.3°` gable pocket roofs to `2.0 mm` five-wall suspenders—was tuned specifically so any standard `0.4 mm` nozzle produces crisp, matte, mistake-free surfaces with **`0.0000 mm²` of unsupported overhangs (>45°)**.
3. **Two Purpose-Built Editions:** Rather than forcing one compromise, this collection offers **two distinct designs**:
   - **The Architectural Edition** — *6-Part Precision-Keyed Museum-Scale Model* (`~99 g`) built for maximum historical accuracy, seam-free Art Deco towers, open parapet filigree, and hidden steel ballast.
   - **The Express Edition** — *2-Part Fast-Print Minimalist Silhouette* (`~131 g`) engineered for minimum print time, rugged everyday durability, and foolproof 2-piece gluing.

---

## The Two Editions at a Glance

| Edition | Architecture | Assembled Size (w/ Foot) | Solid Volume / Est. Mass | Build Footprint | Best Suited For |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **[Architectural Edition](#the-architectural-edition)** | **6 modular parts** keyed by grain orientation | `192 × 59 × 180 mm` *(or `134 mm` no-foot)* | `166.3 cm³` (~`85–99 g`) | Single plate (`≥ 250 mm`) or individual parts | Collectors, architectural realism, hidden ballast weight, zero-seam towers |
| **[Express Edition](#the-express-edition)** | **2 mirrored halves** split on centerline `Y = 0` | `184 × 64 × 180 mm` *(or `124 mm` no-foot)* | `219.9 cm³` (~`115–131 g`) | Single plate (`≥ 250 mm`) or individual halves | Fastest print-to-shelf turnaround, rugged everyday handling, bold graphic profile |

---

## The Architectural Edition

*A high-detail structural study split along functional architectural boundaries so every sub-assembly prints flat in its strongest, cleanest orientation in single-color Matte Red.*

<table>
  <tr>
    <td width="50%">
      <img src="docs/images/arch_store_profile.jpg" alt="Architectural Edition Studio Profile on Smoked Walnut" width="100%">
      <p align="center"><sub><b>Sculpted Profile &amp; Fluting</b> — 4-tier cellular Art Deco tower legs, 4 progressive portal struts, 45° beveled main cable with raised cable-band collars, and terraced anchorage pylon.</sub></p>
    </td>
    <td width="50%">
      <img src="docs/images/arch_store_credenza.jpg" alt="Architectural Edition on Walnut Showroom Credenza" width="100%">
      <p align="center"><sub><b>In Context (Credenza Study)</b> — 11 slender 5-wall hangers align 1:1 with the vertical+diagonal stiffening truss and open parapet railing while the 2.0 mm feet disappear beneath the books.</sub></p>
    </td>
  </tr>
  <tr>
    <td width="50%">
      <img src="docs/images/arch_store_hero_books.jpg" alt="Architectural Edition Pair on Honed Travertine Plinth" width="100%">
      <p align="center"><sub><b>Flagship Shelf Staging</b> — Vertical tower flutes and stepped Deco buttresses catch soft directional daylight and diffuse uniform Matte Red finish across every plane.</sub></p>
    </td>
    <td width="50%">
      <img src="docs/images/arch_store_empty_pair.jpg" alt="Architectural Edition Pair Empty Facing Inward" width="100%">
      <p align="center"><sub><b>Standalone Architectural Pair</b> — Displayed open on honed limestone, showcasing the inward-facing 2.0 mm slide-on feet, 41.3° arched roadway portals, and gusseted below-deck X-bracing.</sub></p>
    </td>
  </tr>
</table>

### Exploded 6-Part Assembly Architecture

<p align="center">
  <img src="docs/images/arch_exploded_and_plate.png" alt="Architectural Edition Exploded 6-Part Assembly Architecture and Parts Inventory" width="100%">
  <br><sub><b>Plate 01:</b> Axial exploded assembly map showing all 6 interlocking components (0.20 mm radial keying clearance), parts inventory, and 4-step drop-slide-cap locking sequence.</sub>
</p>

### Why Every Architectural Edition Design Decision Was Made

| Component / Detail | Engineering &amp; Aesthetic Rationale | Printability &amp; Quality Payoff |
| :--- | :--- | :--- |
| **Back-Down `01_tower_body`** *(prints flat on book face `X = 0`)* | Eliminates any centerline glue seam across all 4 portal struts and X-bracing. Allows true **stepped cellular Deco fluting**, `45°` portal corner haunches, horizontal fascia bands, and a sculpted **3-tier cable-saddle crown**. | **Zero overhangs** (`max slope = 7.6°` on bottom dovetail flares); book face gets a dead-flat Textured PEI finish; vertical tower ribs mask FDM layer sheen. |
| **Outer-Face-Down `03/04_span_frame_L/R`** *(mirrored side trusses)* | On the real Golden Gate Bridge, every vertical suspender aligns directly over a stiffening-truss post. Splitting the side frames flat lets **11 × `2.0 mm` hangers**, **11 raised cable-band collars**, a **1:1 post-and-diagonal truss**, and an **aligned open parapet railing** print cleanly on the bed in XY. | `2.0 mm` width equals **5 solid perimeter lines** (`Arachne`), slashing retraction wisps; aligning railing posts 1:1 over hangers cuts travel hops in half; **`45°` half-octagonal cable crest** eliminates ugly stair-step rings at `0.16 mm` layers. |
| **Monolithic `02_tower_base`** *(prints bottom-down `Z = 0`)* | Lifting the roadway to `~27%` of tower height opens room for **3-stepped Art Deco pier pedestals** while keeping the **`58 × 2.0 mm` slide-on foot** unbroken across the full `58 mm` width (with a `1.0 mm` slide-on bevel &amp; `1.4 mm` root fillet). | `tower_body` drops into **vertical interlocking dovetail sockets** (`0.20 mm` radial clearance, `45°` top funnel); unbroken XY strands through the foot resist book-tipping torque cleanly. |
| **Terraced `05_anchorage_pylon` + Sealed Ballast Bay** | A vertically fluted `Z = 68 mm` Art Deco anchorage pylon with a recessed arched roadway portal. Inside sits an open **`14.0 × 29.0 × 13.5 mm` ballast bay** (fits `4 × M8` hex nuts, washers, coins, or steel shot). | Both the through-archway (`41.3°`) and the 4 horizontal span pockets (`40.8°–41.0°` pitched gable roofs) stay strictly under `45°`—yielding **`0.0000 mm²` overhang** with zero bridges or supports. |
| **Drop-In `06_roadway_deck`** *(caps assembly from above)* | Bridges continuously across the tower seat, full-length span truss ledges, and pylon saddle (`123.6 mm` total seat length), embossing raised pedestrian sidewalks, lane lines, and a **central zipper median barrier**. | Installs **last** via gravity (`-Z`), permanently sealing the internal steel ballast bay and locking all 6 parts into a rigid box-girder frame. |

---

## The Express Edition

*A bold, faster-printed graphic silhouette split into two mirrored halves for effortless five-minute assembly and rugged daily handling.*

<table>
  <tr>
    <td width="50%">
      <img src="docs/images/express_store_shelf.jpg" alt="Express Edition Matte Red on Limestone Shelf" width="100%">
      <p align="center"><sub><b>Clean Graphic Silhouette</b> — Bold 6.4 mm ribbon cables, 3.2 mm rugged hangers, and solid deck parapet frame books unmistakably from across a room.</sub></p>
    </td>
    <td width="50%">
      <img src="docs/images/express_store_profile.jpg" alt="Express Edition Profile Macro on Smoked Walnut" width="100%">
      <p align="center"><sub><b>Speed &amp; Toughness Tuned</b> — Simplified 3-strut tower and 8-bay zigzag Warren truss fly through a standard 0.20 mm slicer profile with zero stringing sensitivity.</sub></p>
    </td>
  </tr>
  <tr>
    <td width="50%">
      <img src="docs/images/express_store_empty_pair.jpg" alt="Express Edition Empty Pair on Limestone Shelf" width="100%">
      <p align="center"><sub><b>Symmetric Mirror Geometry</b> — Print the exact same pair of halves twice to build a matched set of bookends with zero mirroring required in the slicer.</sub></p>
    </td>
    <td width="50%">
      <img src="docs/images/express_store_flatlay.jpg" alt="Express Edition Open Halves Engineering Kit Flat-Lay" width="100%">
      <p align="center"><sub><b>2-Part Butterfly Kit</b> — Printed outer-face down (h = 0), exposing the 6 self-centering alignment features and closed internal anti-seep glue moats.</sub></p>
    </td>
  </tr>
</table>

### Self-Centering Alignment &amp; Anti-Glue-Seepage Engineering

<p align="center">
  <img src="docs/images/express_features_plate.png" alt="Express Edition Open Mating Faces and Macro Joinery Study" width="100%">
  <br><sub><b>Plate 03:</b> Open centerline mating halves (left) and macro joinery cutaway (right) detailing the 5 vented octagonal pegs, stadium mid-deck tenon, blind bottom glue traps, and closed anti-seep overflow moats ringed by flat sealing lands.</sub>
</p>

### Why Choose the Express Edition

- **Print-and-Glue Simplicity:** Only **2 mirrored solids** per bookend. Fewer retractions, chunky `3.2 mm` vertical hangers, a solid `3.4 mm` parapet wall, and `45°` cable chamfers make it the fastest, most knock-proof print in the collection.
- **6-Point Self-Centering Registration:** Five **octagonal vented pegs** (`Ø3.6–4.8 mm`, tapered lead-in noses) create 8 crisp alignment lines inside round chamfered blind sockets while leaving 8 crescent air/glue vents, paired with a **`12.0 × 2.8 mm` rounded stadium mid-deck tenon** to lock out twist.
- **3-Layer Anti-Glue-Seepage Protection:**
  1. **Closed perimeter glue-trap moats** (`0.8–1.0 mm` deep per half) recessed behind flat outer sealing rims (`1.05–1.45 mm` wide) catch squeeze-out before it reaches any exterior edge.
  2. **Axial blind-hole bottom traps** (`+0.80 mm` extra socket depth) eliminate hydraulic lock when clamping.
  3. **`0.35 mm × 45°` shadow-line exterior seam bevel** (`0.25 mm` on the foot) breaks capillary wicking and turns the centerline joint into an intentional architectural reveal.

---

## Two Editions Compared: Architectural vs. Express

<p align="center">
  <img src="docs/images/blueprint_express_vs_architectural.png" alt="Two Editions Compared: Architectural Edition vs Express Edition Orthographic Elevations" width="100%">
  <br><sub><b>Plate 02:</b> 1:1 true orthographic side elevations and front tower portals comparing the Architectural Edition (134 × 59 × 180 mm) and Express Edition (124 × 64 × 180 mm) at identical 180 mm height.</sub>
</p>

| Parameter | Architectural Edition | Express Edition | Design Trade-Off |
| :--- | :--- | :--- | :--- |
| **Tower Portal Struts** | **`4` progressive Deco struts** + fascia bands + `45°` haunches (`59 mm` width) | `3` bold above-deck bars (`64 mm` width) | Stepped narrowing openings accentuate forced vertical perspective vs. a wider, graphic three-bar stance. |
| **Tower Leg Surface** | **Stepped cellular flutes** + belt moldings + saddle spire; **no seam on tower** | Clean stepped rectangular profile with centerline seam on `Y = 0` | Back-down modular tower eliminates centerline seams vs. two-part simplicity with built-in alignment pegs. |
| **Main Cable &amp; Bands** | **`5.0 mm` `45°` half-octagonal cable** + **11 raised cast-steel cable bands** | `6.4 mm` smooth continuous chamfered ribbon cable | Scale cable collars add macro detail vs. thick continuous ribbons that print rapidly without fine retractions. |
| **Suspenders (Hangers)** | **`11 × 2.0 mm`** slender 5-wall rods | `9 × 3.2 mm` heavy-duty bars | Authentic airy proportion vs. maximum everyday impact resistance. |
| **Deck &amp; Stiffening Truss** | **Open hanger-aligned parapet railing**; **`11`-bay 1:1 vertical+diagonal truss** (`27%` height) | Solid `3.4 mm` parapet wall; `8`-bay zigzag Warren truss (`24%` height) | True 1:1 suspension post alignment and light pass-through vs. bold graphic solidity and faster toolpaths. |
| **Anchorage Pylon &amp; Ballast** | **Terraced fluted Deco pylon** (`Z = 68 mm`) + `41.3°` roadway arch + **M8/M10 ballast bay** | Compact stepped front pier with sloped cap | Adds authentic Art Deco massing and optional metal weighting vs. smaller overall shelf footprint. |
| **Print Mass &amp; Fit Tolerance** | **`166.3 cm³` (~`99 g`)**; `0.20 mm` radial, `0.60 mm` axial | `219.9 cm³` (~`131 g`); `0.20 mm` radial, `0.80 mm` axial | Hollowed modular framing saves filament while sharpening depth vs. dense two-piece mass. |

---

## Material, Texture &amp; Color Direction

<p align="center">
  <img src="docs/images/material_glossy_vs_matte.jpg" alt="Glossy Red PLA vs Matte Red PLA Material Study" width="100%">
  <br><sub><b>Direct Finish Comparison on Textured PEI:</b> Glossy Red PLA (left) creates uneven sheen between bed-textured walls and shiny top layers, whereas Matte Red PLA (right) unifies every surface into cast architectural steel.</sub>
</p>

- **Why Matte Red Wins on Textured PEI:** On any flat-printed bookend, the face touching a textured build sheet comes out pebbled matte while the upward-facing top reflects light off extruded toolpaths. **Matte PLA** (or **PLA-CF**) eliminates that gloss mismatch completely, masks `0.16 mm` layer steps on the beveled cables, and turns recessed flutes into crisp architectural shadows.
- **Recommended Red Filaments:**
  - **Closest to Real Golden Gate International Orange:** Matte Terracotta PLA (warm vermilion-red-orange).
  - **Vibrant Gallery Scarlet Red (Shown Above):** Matte Scarlet Red PLA or Burgundy PLA-CF for ultra-matte architectural stiffness.

---

## Recommended Print Settings

Both editions are verified watertight, manifold, and require **zero supports** and **zero brim** on any standard `0.4 mm` FDM printer with a clean Textured PEI sheet. Pre-nested single-plate layouts fit standard `≥ 250 × 250 mm` build volumes, and individual part files are included for smaller printers.

| Setting | Architectural Edition — High Detail | Express Edition — Fast Print |
| :--- | :--- | :--- |
| **Nozzle &amp; Build Surface** | `0.4 mm` Nozzle · Textured PEI | `0.4 mm` Nozzle · Textured PEI |
| **Layer Height** | **`0.16 mm` Optimal** *(or `0.20 mm` Standard)* | **`0.20 mm` Standard** |
| **Wall Generator** | **`Arachne`** *(ensures 5 solid lines in `2.0 mm` hangers &amp; `1.8 mm` rails)* | `Classic` or `Arachne` |
| **Wall Loops &amp; Top/Bottom** | **3–4 walls** · 5 top / 4 bottom shells | **4 walls** · 5 top / 5 bottom shells *(prints `2.0 mm` foot 100% solid)* |
| **Infill** | **15–20% Gyroid** *(bump base/pylon to 40% if skipping metal ballast)* | **25% Gyroid** |
| **Outer Wall Speed** | **`60–80 mm/s`** *(keeps tall hangers crisp &amp; wisp-free)* | `100–120 mm/s` |
| **Supports / Brim** | **Off / Off** (`0.0000 mm²` overhang >45°) | **Off / Off** (`0.0000 mm²` overhang >45°) |
| **Filament Prep** | Dry **Matte Red PLA** (`< 20% RH` to avoid micro-wisps in truss bays) | Standard or Matte Red PLA |

> **Tip for `STEP` vs. `STL`:** Import the **`.step`** files directly into any modern slicer (OrcaSlicer, PrusaSlicer, Bambu Studio, etc.)—they preserve exact NURBS curves along the parabolic cables and keep every solid cleanly selectable for per-object infill tuning.

---

## Assembly Guides

### Architectural Edition — 4-Step Dry-Fit, Ballast &amp; Lock

1. **Seat the Tower:** Press `01_tower_body` straight down (`-Z`) into the interlocking dovetail sockets of `02_tower_base` (or `02b_tower_base_nofoot`) until the lower leg shoulders sit flush on the pedestal caps.
2. **Mount Side Spans:** Slide the left and right key tenons of `03_span_frame_L` and `04_span_frame_R` horizontally (`-X`) into the front sockets of `tower_body`.
3. **Slide the Anchorage Pylon &amp; Add Optional Ballast:** Guide `05_anchorage_pylon` onto the right-hand cable and truss tenons until flush against the roadway fascia ends. Optionally drop **up to `4 × M8` hex nuts** (flat `2 × 2`), **`8–10 × M6` nuts/washers**, or **steel shot + hot glue** into the open `14.0 × 29.0 × 13.5 mm` bay at the top of `anchorage_pylon`.
4. **Glue &amp; Cap with the Deck:** Add a tiny dot of **gel CA (superglue)** inside each socket pocket (never on outer edges), re-seat steps 1–3, and drop **`06_roadway_deck` straight down (`-Z`)** onto the tower seat, span truss ledges, and pylon saddle—permanently sealing the ballast cavity and locking all 6 parts rigid.

### Express Edition — 3-Step Clean Moat Glue-Up

1. **Dry-Fit Both Halves:** Press `Half A (pegs)` onto `Half B (sockets)` to confirm the 5 octagonal pins and mid-deck tenon seat flush.
2. **Fill Internal Moats Only:** Apply a thin bead of **gel CA** or **2-part epoxy** strictly inside the recessed moat channels on the struts, plinth, deck, and pier. **Leave the outer sealing rims and the thin `2.0 mm` foot completely dry.**
3. **Clamp Straight Down:** Press straight together and hold for 10–15 minutes with painter’s tape or light spring clamps. Any excess adhesive stays trapped inside the internal moats and blind socket pockets.

---

## Downloads &amp; File Architecture

```text
golden-gate-bookends/
├── architectural-edition/          # Architectural Edition (6 Modular Parts, High-Detail)
│   ├── cad/make_bookend_v2.py      # Parametric generator + watertight/overhang/fit audit
│   ├── plates/                     # Ready-to-slice single-plate layouts (STEP + STL)
│   └── parts/                      # Individual printable parts (01..06 + no-foot swap)
├── express-edition/                # Express Edition (2 Centerline Halves, Fast Print)
│   ├── cad/make_bookend_split.py   # Parametric generator + moat/peg/fit audit
│   ├── plates/                     # Ready-to-slice single-plate layouts (foot & no-foot)
│   └── halves/                     # Individual Half A (pegs) & Half B (sockets)
├── scripts/                        # Blender CAD render & monograph plate scripts
└── docs/images/                    # Editorial photography & technical monograph plates
```

### Quick Download Links

#### Architectural Edition (6-Part Modular)
- **Single-Plate Set (All 6 Parts):** [`gg_v2_p2s_plate_all.step`](architectural-edition/plates/gg_v2_p2s_plate_all.step) · [`gg_v2_p2s_plate_all.stl`](architectural-edition/plates/gg_v2_p2s_plate_all.stl)
- **Optional No-Foot Base Swap:** [`gg_v2_tower_base_nofoot.step`](architectural-edition/plates/gg_v2_tower_base_nofoot.step) · [`gg_v2_tower_base_nofoot.stl`](architectural-edition/plates/gg_v2_tower_base_nofoot.stl)

#### Express Edition (2-Part Centerline Split)
- **Single-Plate With `2.0 mm` Slim Foot:** [`gg_bookend_p2s_plate.step`](express-edition/plates/gg_bookend_p2s_plate.step) · [`gg_bookend_p2s_plate.stl`](express-edition/plates/gg_bookend_p2s_plate.stl)
- **Single-Plate Without Foot:** [`gg_bookend_nofoot_p2s_plate.step`](express-edition/plates/gg_bookend_nofoot_p2s_plate.step) · [`gg_bookend_nofoot_p2s_plate.stl`](express-edition/plates/gg_bookend_nofoot_p2s_plate.stl)

---

## Parametric CAD &amp; Verification

Both editions are 100% script-generated in Python using **CadQuery** and automatically audited against **Trimesh** and **SciPy `cKDTree`** after export:

```bash
# Regenerate & audit Architectural Edition
python3 architectural-edition/cad/make_bookend_v2.py

# Regenerate & audit Express Edition
python3 express-edition/cad/make_bookend_split.py
```

Every run asserts:
- **OCCT &amp; Mesh Integrity:** `isValid() == True`, `is_watertight == True`, exact expected shell count.
- **Zero-Support Guarantee:** `overhang(>45°) area == 0.0000 mm²` on every individual printed solid above `Z = 0.25 mm`.
- **Boolean Assembly Fit:** `0.000000 mm³` solid overlap across all assembled pairs (including all 15 pairwise checks in the Architectural Edition).
- **Compact Nesting Clearance:** Single-plate sets fit cleanly within `248 × 248 mm` with `≥ 11.5 mm` minimum XY part separation.
