"""
Render 3 photorealistic Cycles images directly from the exported STEP meshes
(step_assembled_a.stl and step_assembled_b.stl) in Matte Scarlet-Red PLA.

Outputs in ART_DIR:
  1. step_render_1_with_books.png
  2. step_render_2_without_books.png
  3. step_render_3_profile_closeup.png
"""

import math
import os
import sys
import bpy
from mathutils import Vector, Matrix

SCRATCH_DIR = os.path.dirname(os.path.abspath(__file__))
ART_DIR = os.path.dirname(SCRATCH_DIR)
STL_A = os.path.join(SCRATCH_DIR, "step_assembled_a.stl")
STL_B = os.path.join(SCRATCH_DIR, "step_assembled_b.stl")


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def scale_mesh_direct(obj, sx, sy, sz):
    obj.data.transform(Matrix.Diagonal((sx, sy, sz, 1.0)))
    obj.data.update()


def import_stl_object(filepath, name):
    before = set(bpy.data.objects.keys())
    if hasattr(bpy.ops.wm, "stl_import"):
        bpy.ops.wm.stl_import(filepath=filepath, global_scale=0.001)
    else:
        bpy.ops.import_mesh.stl(filepath=filepath, global_scale=0.001)
    after = set(bpy.data.objects.keys())
    new_names = list(after - before)
    assert len(new_names) == 1, f"Expected 1 imported object, got {new_names}"
    obj = bpy.data.objects[new_names[0]]
    obj.name = name
    obj.data.name = f"{name}_mesh"

    # Smooth shading + crisp edge split on sharp >35 deg CAD edges
    mesh = obj.data
    for poly in mesh.polygons:
        poly.use_smooth = True
    mod = obj.modifiers.new(name="EdgeSplit", type="EDGE_SPLIT")
    mod.split_angle = math.radians(35.0)
    mod.use_edge_angle = True
    return obj


def make_matte_red_pla():
    mat = bpy.data.materials.new("Matte_Red_PLA")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    # Rich Golden Gate Scarlet-Red Matte PLA (linear RGB -> deep saturated matte red under AgX)
    bsdf.inputs["Base Color"].default_value = (0.36, 0.016, 0.011, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.74
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.25
    elif "Specular" in bsdf.inputs:
        bsdf.inputs["Specular"].default_value = 0.25

    # Subtle micro-grain bump (mimics Textured PEI + matte pigment diffusion)
    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 550.0
    noise.inputs["Detail"].default_value = 6.0
    noise.inputs["Roughness"].default_value = 0.65

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.035
    bump.inputs["Distance"].default_value = 0.00015

    nt.links.new(tex_coord.outputs["Object"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_oak_material():
    mat = bpy.data.materials.new("Natural_Oak")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.45

    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.2, 14.0, 14.0)

    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 3.5
    noise.inputs["Detail"].default_value = 8.0
    noise.inputs["Roughness"].default_value = 0.65
    noise.inputs["Distortion"].default_value = 0.8

    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.wave_type = "BANDS"
    wave.bands_direction = "Y"
    wave.inputs["Scale"].default_value = 1.6
    wave.inputs["Distortion"].default_value = 11.0
    wave.inputs["Detail"].default_value = 5.0

    mix_val = nt.nodes.new("ShaderNodeMix")
    mix_val.data_type = "FLOAT"
    mix_val.inputs["Factor"].default_value = 0.82

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.25
    ramp.color_ramp.elements[0].color = (0.20, 0.11, 0.048, 1.0)
    ramp.color_ramp.elements[1].position = 0.78
    ramp.color_ramp.elements[1].color = (0.36, 0.215, 0.095, 1.0)

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.025
    bump.inputs["Distance"].default_value = 0.0004

    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], noise.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], wave.inputs["Vector"])
    nt.links.new(wave.outputs["Fac"], mix_val.inputs["A"])
    nt.links.new(noise.outputs["Fac"], mix_val.inputs["B"])
    nt.links.new(mix_val.outputs["Result"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(mix_val.outputs["Result"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_plaster_material():
    mat = bpy.data.materials.new("Warm_Plaster")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.56, 0.52, 0.46, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.90

    tc = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 120.0
    noise.inputs["Detail"].default_value = 5.0
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.025
    bump.inputs["Distance"].default_value = 0.0005

    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_linen_material(name, rgb):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (*rgb, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.88
    if "Sheen Weight" in bsdf.inputs:
        bsdf.inputs["Sheen Weight"].default_value = 0.25

    tc = nt.nodes.new("ShaderNodeTexCoord")
    wx = nt.nodes.new("ShaderNodeTexWave")
    wx.bands_direction = "X"
    wx.inputs["Scale"].default_value = 260.0
    wy = nt.nodes.new("ShaderNodeTexWave")
    wy.bands_direction = "Y"
    wy.inputs["Scale"].default_value = 260.0
    add = nt.nodes.new("ShaderNodeMath")
    add.operation = "ADD"
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.04
    bump.inputs["Distance"].default_value = 0.0002

    nt.links.new(tc.outputs["Object"], wx.inputs["Vector"])
    nt.links.new(tc.outputs["Object"], wy.inputs["Vector"])
    nt.links.new(wx.outputs["Fac"], add.inputs[0])
    nt.links.new(wy.outputs["Fac"], add.inputs[1])
    nt.links.new(add.outputs["Value"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def add_bookend(name, loc_x, rot_z_deg, mat):
    parent = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(parent)

    obj_a = import_stl_object(STL_A, f"{name}_A")
    obj_b = import_stl_object(STL_B, f"{name}_B")
    for obj in (obj_a, obj_b):
        obj.data.materials.append(mat)
        obj.parent = parent

    parent.location = (loc_x, 0.0, 0.0)
    parent.rotation_euler = (0.0, 0.0, math.radians(rot_z_deg))
    return parent


def build_shelf_and_wall():
    oak = make_oak_material()
    plaster = make_plaster_material()

    # Main oak shelf: top face at Z = 0.0, front edge at Y = -0.15, back at Y = +0.16
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.005, -0.016))
    shelf = bpy.context.active_object
    shelf.name = "OakShelf"
    scale_mesh_direct(shelf, 1.20, 0.31, 0.032)
    bev = shelf.modifiers.new("Bevel", "BEVEL")
    bev.width = 0.0025
    bev.segments = 2
    shelf.data.materials.append(oak)

    # Back plaster wall at Y = +0.16
    bpy.ops.mesh.primitive_plane_add(size=1.8, location=(0.0, 0.16, 0.25), rotation=(math.radians(90.0), 0.0, 0.0))
    wall = bpy.context.active_object
    wall.name = "PlasterWall"
    wall.data.materials.append(plaster)


def create_single_book(name, x_center, width, depth, height, z_base, cover_mat, pages_mat):
    parent = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(parent)
    y_center = 0.018  # spans approx [-0.056, +0.092] cleanly around bookends [-0.032, +0.032]

    board_t = 0.0024
    overhang_z = 0.0032
    overhang_y = 0.0040

    # Left & Right hardcover boards
    for side, dx in [("L", -width / 2.0 + board_t / 2.0), ("R", width / 2.0 - board_t / 2.0)]:
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(x_center + dx, y_center, z_base + height / 2.0))
        b = bpy.context.active_object
        scale_mesh_direct(b, board_t, depth, height)
        bv = b.modifiers.new("Bevel", "BEVEL")
        bv.width = 0.0005
        bv.segments = 2
        b.data.materials.append(cover_mat)
        b.parent = parent

    # Rounded front spine connecting left & right boards at Y = y_center - depth/2
    spine_r = width / 2.0
    y_spine = y_center - depth / 2.0 + 0.001
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=24,
        radius=spine_r,
        depth=height,
        location=(x_center, y_spine, z_base + height / 2.0),
    )
    sp = bpy.context.active_object
    scale_mesh_direct(sp, 1.0, 0.28, 1.0)  # gentle convex spine curve
    for p in sp.data.polygons:
        p.use_smooth = True
    sp.data.materials.append(cover_mat)
    sp.parent = parent

    # Cream page block inset inside boards
    page_w = width - 2.0 * board_t
    page_d = depth - overhang_y
    page_h = height - 2.0 * overhang_z
    bpy.ops.mesh.primitive_cube_add(
        size=1.0,
        location=(x_center, y_center + overhang_y * 0.45, z_base + height / 2.0),
    )
    pg = bpy.context.active_object
    scale_mesh_direct(pg, page_w, page_d, page_h)
    pg.data.materials.append(pages_mat)
    pg.parent = parent
    return parent


def build_books_row():
    # 7 realistic hardcover books spanning X in [-0.1106, +0.1106] (total 221.2 mm)
    # Fits cleanly inside left & right towers at X = +-0.1120 (clear of 1.2 mm root fillets)
    specs = [
        (0.0320, 0.148, 0.214, (0.58, 0.53, 0.43)),  # warm cream
        (0.0300, 0.144, 0.207, (0.42, 0.35, 0.25)),  # warm oatmeal
        (0.0330, 0.150, 0.220, (0.14, 0.17, 0.20)),  # slate gray
        (0.0340, 0.152, 0.226, (0.042, 0.045, 0.055)),  # deep charcoal
        (0.0310, 0.147, 0.217, (0.052, 0.080, 0.145)),  # muted navy
        (0.0300, 0.145, 0.209, (0.32, 0.21, 0.11)),  # camel tan
        (0.0312, 0.149, 0.218, (0.54, 0.48, 0.38)),  # warm ivory
    ]
    pages_mat = make_linen_material("PageBlock", (0.68, 0.63, 0.52))

    total_w = sum(s[0] for s in specs)
    x_cur = -total_w / 2.0
    books = []
    for i, (w, d, h, rgb) in enumerate(specs):
        x0, x1 = x_cur, x_cur + w
        # Left foot spans [-0.112, -0.052]; right foot spans [+0.052, +0.112]
        on_foot = (x0 < -0.052) or (x1 > 0.052)
        z_base = 0.00205 if on_foot else 0.0
        cmat = make_linen_material(f"BookLinen_{i}", rgb)
        books.append(create_single_book(f"Book_{i}", x_cur + w / 2.0, w - 0.0003, d, h, z_base, cmat, pages_mat))
        x_cur += w
    return books


def setup_lighting_and_render(scene):
    # World ambient
    world = bpy.data.worlds.new("StudioWorld")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.52, 0.49, 0.45, 1.0)
        bg.inputs["Strength"].default_value = 0.16

    def add_area_light(name, loc, target, energy, size_x, size_y, color):
        ldata = bpy.data.lights.new(name=name, type="AREA")
        ldata.energy = energy
        ldata.shape = "RECTANGLE"
        ldata.size = size_x
        ldata.size_y = size_y
        ldata.color = color
        lobj = bpy.data.objects.new(name=name, object_data=ldata)
        scene.collection.objects.link(lobj)
        lobj.location = loc
        direction = Vector(target) - Vector(loc)
        lobj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
        return lobj

    # Upper front-left soft daylight window key
    add_area_light("KeyLight", (-0.65, -0.85, 0.65), (0.0, 0.0, 0.08), 26.0, 0.55, 0.45, (1.0, 0.96, 0.90))
    # Front-right soft sky fill (reveals X-brace, portals & truss cutouts)
    add_area_light("FillLight", (0.70, -0.75, 0.35), (0.0, 0.0, 0.08), 9.0, 0.65, 0.50, (0.90, 0.95, 1.0))
    # Subtle top-back rim light
    add_area_light("RimLight", (0.10, 0.05, 0.72), (0.0, 0.0, 0.08), 7.0, 0.75, 0.30, (1.0, 0.98, 0.95))

    # Cycles setup
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 48
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.022
    scene.cycles.max_bounces = 4
    scene.cycles.diffuse_bounces = 2
    scene.cycles.glossy_bounces = 2
    scene.cycles.sample_clamp_direct = 10.0
    scene.cycles.sample_clamp_indirect = 3.0
    scene.cycles.use_denoising = False

    # Color management
    try:
        scene.view_settings.view_transform = "AgX"
        scene.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        scene.view_settings.view_transform = "Filmic"
        scene.view_settings.look = "None"
    scene.view_settings.exposure = -0.35

    scene.render.resolution_x = 1280
    scene.render.resolution_y = 720
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"


def point_camera(cam_obj, loc, target, lens_mm):
    cam_obj.location = loc
    direction = Vector(target) - Vector(loc)
    cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    cam_obj.data.lens = lens_mm
    cam_obj.data.sensor_width = 36.0
    cam_obj.data.clip_start = 0.01
    cam_obj.data.clip_end = 10.0


def set_hierarchy_visible(obj, visible):
    obj.hide_render = not visible
    for c in obj.children:
        set_hierarchy_visible(c, visible)


def parse_frames():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if "--frame" in argv:
        idx = argv.index("--frame")
        return [int(argv[idx + 1])]
    return [1, 2, 3]


def main():
    frames = parse_frames()
    clear_scene()
    scene = bpy.context.scene
    setup_lighting_and_render(scene)
    build_shelf_and_wall()

    red_mat = make_matte_red_pla()
    bookend_L = add_bookend("Bookend_L", -0.112, 180.0, red_mat)
    bookend_R = add_bookend("Bookend_R", +0.112, 0.0, red_mat)
    books = build_books_row()

    cam_data = bpy.data.cameras.new("Camera")
    cam_obj = bpy.data.objects.new("Camera", cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    if 1 in frames:
        # --- Render 1: Full Pair Holding Books on Shelf ---
        set_hierarchy_visible(bookend_L, True)
        set_hierarchy_visible(bookend_R, True)
        for bk in books:
            set_hierarchy_visible(bk, True)
        bookend_L.location = (-0.112, 0.0, 0.0)
        bookend_R.location = (+0.112, 0.0, 0.0)
        point_camera(cam_obj, loc=(0.215, -0.785, 0.155), target=(0.000, 0.010, 0.105), lens_mm=50.0)
        scene.render.filepath = os.path.join(ART_DIR, "step_render_1_with_books.png")
        bpy.ops.render.render(write_still=True)

    if 2 in frames:
        # --- Render 2: Exact Same Pair Without Books on Shelf ---
        set_hierarchy_visible(bookend_L, True)
        set_hierarchy_visible(bookend_R, True)
        for bk in books:
            set_hierarchy_visible(bk, False)
        bookend_L.location = (-0.098, 0.0, 0.0)
        bookend_R.location = (+0.098, 0.0, 0.0)
        point_camera(cam_obj, loc=(0.205, -0.730, 0.172), target=(0.000, 0.000, 0.082), lens_mm=50.0)
        scene.render.filepath = os.path.join(ART_DIR, "step_render_2_without_books.png")
        bpy.ops.render.render(write_still=True)

    if 3 in frames:
        # --- Render 3: Close-Up Profile & Detail View of Single STEP Bookend ---
        set_hierarchy_visible(bookend_L, False)
        set_hierarchy_visible(bookend_R, True)
        for bk in books:
            set_hierarchy_visible(bk, False)
        bookend_R.location = (-0.025, 0.0, 0.0)
        point_camera(cam_obj, loc=(0.135, -0.545, 0.092), target=(0.007, 0.000, 0.086), lens_mm=50.0)
        scene.render.filepath = os.path.join(ART_DIR, "step_render_3_profile_closeup.png")
        bpy.ops.render.render(write_still=True)

    print(f"Blender Cycles STEP render(s) complete for frames={frames}.")


if __name__ == "__main__":
    main()
