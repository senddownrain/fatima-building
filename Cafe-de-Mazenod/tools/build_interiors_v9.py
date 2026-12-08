"""Finish the existing Café de Mazenod Variant A in two palettes."""
import argparse
import math
import random
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from v9_coffee import build_bar
from v9_finishes import (ModelCache, Pieces, bsdf, color, image_maps, material,
                         metric_uv, paint, remove_matching)

ARCHITECTURE = ("Floors", "Walls", "Ceilings", "Upper wall", "Stair", "Railings",
                "Openings", "Portal", "Provisional projections")
PALETTES = {
    "A1": ("French Stone & Oak", "E4D9C6", "414B31", "73725B", "D6C7AD"),
    "A2": ("Maison de Mazenod", "E8D9C1", "38442E", "544D36", "68775A"),
}
VIEW_NAMES = {
    "01-church-entry": "V5 01 Church entry",
    "02-retreat-entry": "V5 02 Retreat corridor entry",
    "03-portal": "V5 03 Portal",
    "04-parish-history": "V7 composed story wall",
    "05-bar": "V9 Coffee station front",
    "06-shop-library": "V5 07 Shop library",
    "07-tall-hall": "V9 Tall hall",
    "08-high-seating": "V8 high social counter",
    "09-youth": "V6 youth near low screen",
    "10-evening": "V5 03 Portal",
    "11-plan": "01 Plan",
    "12-bar-plan": "V9 Coffee station overhead",
}


def new_collection(name):
    collection = bpy.data.collections.new(name)
    bpy.data.collections["Furniture"].children.link(collection)
    return collection


def map_surfaces(assets, palette):
    _, plaster_tone, olive, gallery, dado = PALETTES[palette]
    materials = bpy.data.materials
    oak = materials["Warm oak - sealed matte"]
    upholstery = materials["Textured contract upholstery"]
    linen = materials["Cream linen accent"]
    plaster = materials["Warm mineral limewash"]
    wall = materials["Neutral warm plaster"]
    field = materials["Warm tobacco olive gallery backing"]
    black = materials["Matte black thin steel"]
    work = materials["Dark stone-look compact laminate"]
    stone = materials["Warm honed limestone-look tile accent"]
    portrait = materials["Washable warm greige wall protection"]
    wainscot = materials["Muted olive wall protection"]
    for mat, shade, rough in (
        (oak, "AD7950", .47), (upholstery, olive, .82), (linen, "DFCEB4", .87),
        (plaster, plaster_tone, .90), (wall, plaster_tone, .90),
        (field, gallery, .75), (work, "403B33", .35), (stone, "D8C6A7", .70),
        (portrait, "D4C0A2", .86), (wainscot, dado, .58),
    ):
        paint(mat, shade, rough)
    bsdf(upholstery).inputs["Sheen Weight"].default_value = .38
    bsdf(linen).inputs["Sheen Weight"].default_value = .28
    rules = {
        oak: ("oak_veneer_01", (.85, 1.80), True, .0005, .47),
        upholstery: ("Fabric030", (.17, .17), False, .0008, .48),
        linen: ("Fabric030", (.17, .17), False, .0006, .35),
        plaster: ("Plaster003", (1.7, 1.7), False, .0011, .30),
        wall: ("Plaster003", (1.7, 1.7), False, .0009, .28),
        stone: ("Tiles143", (2.05, 2.05), True, .0025, .78),
    }
    for mat, (asset, _, use_color, bump, normal) in rules.items():
        image_maps(mat, assets / asset, use_color=use_color, bump=bump, normal=normal)

    def apply_uv():
        bpy.context.view_layer.update()
        for obj in bpy.context.scene.objects:
            if obj.type != "MESH":
                continue
            surface = next((mat for mat in obj.data.materials if mat in rules), None)
            if surface:
                metric_uv(obj, rules[surface][1], grain=surface == oak,
                          world=surface == wall)

    return (oak, upholstery, linen, plaster, black, stone, work, wainscot), apply_uv


def build_furniture(assets, palette, materials):
    oak, upholstery, linen, plaster, black, stone, work, wainscot = materials
    coffee = bpy.data.collections["Coffee and service"]
    decor = bpy.data.collections["Decor and light"]
    library = bpy.data.collections["Open spiritual library and reading"]
    shop = bpy.data.collections["Mini shop - one cabinet and one display counter"]
    woodwork = Pieces(new_collection("V9 — French joinery and displays"))
    box, spin, tube = woodwork.box, woodwork.lathe, woodwork.tube
    brass = bpy.data.materials["Muted aged brass accents"]
    porcelain = material("Off-white glazed stoneware", "E2D6BF", .26)
    leather = bpy.data.materials["Cognac accent cushion"]
    paint(leather, "936341", .55)
    remove_matching(decor, ("Lantern", "Amber lantern", "Warm wall lantern", "French lantern",
                            "Reversible cream portal", "Portal child-resistant dado"))
    build_bar(coffee, oak, black, stone if palette == "A1" else plaster, work, porcelain)
    if palette == "A1":
        box("Portal honed natural limestone finish", (-.364, 4.025, 1.49),
            (.021, 5.19, 2.40), stone, .002)
    else:
        box("Portal warm mineral plaster field", (-.365, 4.025, 1.95),
            (.018, 5.19, 1.48), plaster, 0)
        box("Local tongue-and-groove olive lining substrate", (-.363, 4.025, .695),
            (.023, 5.19, 1.35), wainscot, 0)
        for i in range(52):
            box("Painted vertical timber lining board", (-.343, 1.48 + i*.100, .694),
                (.023, .0965, 1.335), wainscot, .003)
        box("Oak cap to olive lining", (-.311, 4.025, 1.369),
            (.062, 5.19, .035), oak, .003)
        bpy.data.objects["Portal dado top trim"].hide_render = True
        bpy.data.objects["Portal dado top trim"].hide_set(True)
        # An oak return backs the open shelves; its depth stays inside existing furniture.
        for i in range(11):
            box("Natural oak library lining", (.042, 10.909+i*.071, .78),
                (.035, .066, 1.34), oak, .003)

    for obj in decor.objects:
        if obj.name.startswith("Portal black spun metal shade"):
            x, y, z = obj.location
            spin("Thin warm brass edge to French shade", (x, y, z-.087),
                 ((.195, 0), (.200, .001), (.200, .006), (.195, .009)), brass, sides=48)

    # Existing cabinet, recessed glass and movable display remain at their V8 coordinates.
    # Separate lower drawer fronts and a full seller-side pull make the unit legible.
    for z in (.239, .478):
        box("Seller-side lower oak drawer front", (1.481, 9.82, z), (.025, 1.103, .218), oak)
        box("Front-facing recessed oak drawer panel", (2.077, 9.82, z), (.026, 1.104, .218), oak)
    for z in (.46, .84, 1.24, 1.64):
        box("Display cabinet fine black shelf lip", (.486, 9.38, z), (.021, 1.05, .016), black, .002)
    for y in (10.879, 11.641):
        box("Library upright in thin dark steel", (.437, y, .782), (.025, .025, 1.430), black)
    # Use the cabinet end and a low planted bowl for the open stair threshold.
    # The V8 full-height alternative remains available but hidden in both concepts.
    for obj in shop.objects:
        if obj.name.startswith("Display base storage"):
            obj.name = "V9 display carcass with recessed seller-side drawers"
    for i, y in enumerate((2.31, 3.73, 5.15)):
        tube("Banquette seat piping", [(.416, y-.34, .476),
             (.435, y, .476), (.416, y+.34, .476)], .003, upholstery)
        vase_x = .97
        brown = material(f"Mottled matte stoneware vase {i+1}", ("AE9D80", "8A4F38", "ADA294")[i], .50)
        spin("Small French café bud vase", (vase_x, y+.07, .773),
             ((.001, 0), (.032, 0), (.045, .032), (.034, .068),
              (.018, .087), (.016, .087), (.015, .062)), brown)
        for a in range(5):
            tip = (vase_x+.041*math.cos(a*2.4), y+.07+.033*math.sin(a*2.4), .914+.014*(a%3))
            tube("Vase clipped green stem", [(vase_x, y+.07, .818), tip], .0024,
                 bpy.data.materials["Deep foliage"])
            spin("Cream dried flower head", tip, ((.001, -.003), (.009, .003), (.008, .008), (.001, .011)),
                 porcelain, sides=10)

    chair_prefix = ("Bistro upholstered seat", "Splayed oak chair leg",
                    "Bentwood chair back upright", "Bentwood back rail", "Chair padded lumbar back")
    for name in ("Movable seating", "Daily tables removed for youth mode"):
        group = bpy.data.collections[name]
        chair_positions = [(obj.location.copy(), obj.rotation_euler.z) for obj in group.objects
                           if obj.name.startswith("Bistro upholstered seat")]
        chair_parts = Pieces(group)
        wood = material("Dark stained bent oak chair frame", "6F4A2F", .39)
        for pos, angle in chair_positions:
            c, s = math.cos(angle), math.sin(angle)

            def at(x, y, z):
                return (pos.x+c*x-s*y, pos.y+s*x+c*y, z)

            def bent(label, points, radius):
                chair_parts.tube(label, [at(*point) for point in points], radius, wood)

            for side in (-1, 1):
                bent("Tapered bentwood café chair front leg",
                     [(side*.159,-.146,.46), (side*.159,-.152,.31),
                      (side*.177,-.168,.021)], .017)
                bent("Café chair rear continuous steam-bent upright",
                     [(side*.186,.194,.019), (side*.159,.151,.44),
                      (side*.166,.177,.63), (side*.179,.198,.77)], .017)
                bent("Bentwood side stretcher",
                     [(side*.171,-.144,.20), (side*.157,.010,.185), (side*.169,.163,.194)], .010)
            bent("Curved French café chair crest",
                 [(-.178,.198,.77), (-.117,.244,.837), (0,.258,.85),
                  (.117,.244,.837), (.178,.198,.77)], .021)
            bent("Inner curved bentwood back loop",
                 [(-.144,.179,.69), (-.085,.222,.640), (0,.238,.623),
                  (.085,.222,.640), (.144,.179,.69)], .014)
            chair_parts.lathe("Bentwood café seat frame", at(0,0,.423),
                              ((.001,0), (.184,0), (.201,.013), (.192,.038), (.001,.039)), wood)
            chair_parts.lathe("Deep-olive bistro seat pad", at(0,0,.457),
                              ((.001,0), (.184,0), (.186,.014), (.168,.028), (.001,.033)), upholstery)
        remove_matching(group, chair_prefix)

    reading = ModelCache(assets, library)
    reading.place("mid_century_lounge_chair", "Compact reading armchair • Poly Haven",
                  (1.92, 11.76, 0), (.73, .72, .96), math.pi/2)
    remove_matching(library, ("Lounge", "Reading chair visible", "Reading chair frame",
                             "Reading lumbar cognac cushion"))
    pillow = box("Cognac reading cushion", (1.89, 11.80, .59), (.085, .34, .24), leather, .041)
    pillow.rotation_euler.y = -.20

    vegetation = bpy.data.collections["Artificial plants and natural details"]
    remove_matching(vegetation, ("Tall hall sculptural", "Portal end soft",
                                "Coffee small artificial", "Quiet archive wall", "Shop edge foliage",
                                "Library low cabinet foliage", "Reading shelf small plant"))
    models = ModelCache(assets, vegetation)
    for asset, name, center, size, angle in (
        ("potted_plant_02", "Tall hall broadleaf planter", (5.01, 9.93, 0), (.86, .86, 1.49), -.4),
        ("potted_plant_04", "Plant beside parish history", (5.32, 5.61, 0), (.49, .60, .98), .5),
        ("potted_plant_02", "Portal end potted greenery", (.35, 6.85, 0), (.52, .48, .81), 1.2),
        ("potted_plant_02", "Low plant at portal approach", (.21, 1.05, 0), (.33, .35, .59), -.6),
        ("potted_plant_04", "Plant near shop threshold", (.40, 7.79, 0), (.48, .52, .99), .0),
        ("potted_plant_02", "Low library cabinet greenery", (.23, 12.06, .62), (.31, .33, .42), -.9),
        ("potted_plant_04", "Upper backbar greenery", (5.46, 7.41, 2.005), (.30, .32, .31), 2.),
    ):
        models.place(asset, name + " • Poly Haven", center, size, angle)
    vines = Pieces(vegetation)
    rng = random.Random(174)
    dark_leaf = bpy.data.materials["Deep foliage"]
    light_leaf = bpy.data.materials["Olive foliage"]
    for x, y, z, length in ((5.315, 7.43, 2.10, .60), (.375, 10.68, 1.24, .33)):
        for n in range(5):
            points = [(x-.05*math.sin(k*.68+n), y+n*.019+math.sin(k+n)*.038,
                       z-k*length/8) for k in range(9)]
            vines.tube("Trailing pothos stem", points[::2], .0023, dark_leaf)
            for k, (xx, yy, zz) in enumerate(points[1:]):
                size = rng.uniform(.033, .061)
                direction = (-1)**(n+k)
                pts = [(xx, yy, zz), (xx-.033, yy+direction*size*.65, zz+.008),
                       (xx-.010, yy+direction*size, zz-.025),
                       (xx+.015, yy+direction*size*.39, zz-.022),
                       (xx-.007, yy+direction*size*.40, zz-.009)]
                leaf = vines.mesh("Trailing handmade pothos leaf", pts,
                                  [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)],
                                  dark_leaf if k%3 else light_leaf)
                for face in leaf.data.polygons:
                    face.use_smooth = True


def heater(black):
    pieces = Pieces(new_collection("V9 — high zone heater allowance"))
    shell = material("FLOWAIR heater graphite EPP", "34383A", .61)
    box = pieces.box
    box("LEO L3 allowance – service casing", (5.46, 10.38, 5.11), (.30, .73, .70), shell, .037)
    box("LEO L3 air discharge grille backing", (5.301, 10.38, 5.11), (.02, .651, .591), black)
    for i in range(9):
        vane = box("Open directional air guide", (5.279, 10.38, 4.861+i*.062),
                   (.060, .650, .017), shell, .002)
        vane.rotation_euler.y = -.11
    for y in (10.14, 10.62):
        box("Heater service bracket", (5.651, y, 5.11), (.122, .036, .43), black)


def light_scene(palette):
    scene = bpy.context.scene
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.view_settings.exposure = .09 if palette == "A1" else .13
    scene.world.node_tree.nodes["Background"].inputs[1].default_value = .32
    pack = new_collection("V9 — ambient daylight and diffuse pulls")

    def area(name, pos, target, size_x, size_y, power, rgb):
        data = bpy.data.lights.new(name, "AREA")
        data.energy, data.shape, data.size, data.size_y = power, "RECTANGLE", size_x, size_y
        data.color = rgb
        ob = bpy.data.objects.new(name, data)
        pack.objects.link(ob)
        ob.location = pos
        ob.rotation_euler = (Vector(target)-ob.location).to_track_quat("-Z", "Y").to_euler()
        return ob

    # Glazing remains in the V8 arched opening. A luminous overcast pane and a
    # soft area source inside it reproduce the daylight entering the stair hall.
    glazing = bpy.data.materials["Schematic glazing"]
    paint(glazing, "C5D0DC", .19)
    bsdf(glazing).inputs["Emission Color"].default_value = (.58, .72, .93, 1)
    bsdf(glazing).inputs["Emission Strength"].default_value = .86
    pane = bpy.data.objects["Arched window pane"]
    points = [pane.matrix_world @ Vector(corner) for corner in pane.bound_box]
    center_y = sum(p.y for p in points) / 8
    center_z = sum(p.z for p in points) / 8
    area("Daylight | arched stair window", (.075, center_y, center_z),
         (3.5, center_y-.82, center_z-1.6), .70, 1.58, 510, (.72, .82, 1.0))
    area("Daylight | retreat corridor bounce", (4.72, -1.90, 2.22),
         (3.4, 3.1, 1.3), 1.13, .80, 105, (.83, .91, 1.0))
    base = bpy.data.collections["Lights"]
    for ob in base.objects:
        ob.data.energy *= {"Hall soft light": .28, "Stair side fill": .35,
                           "Low soft light": .66, "Low hall edge fill": .60,
                           "Exterior fill": .40}[ob.name]
        ob.data.color = (.91, .94, 1.0)
    area("Bounce | warm plaster ceiling", (2.71, 3.78, 2.72), (1.17, 3.78, .62),
         2.1, 3.8, 92, (1.0, .90, .77))
    area("Bar | diffuse local fill", (4.17, 5.83, 2.57), (5.30, 6.81, .94),
         1.63, .78, 68, (1.0, .83, .65))
    for ob in bpy.data.collections["Integrated light and tactile detail"].objects:
        if ob.name.startswith("Backbar concealed shelf LED"):
            ob.location.z += .16
            ob.location.x += .077
            if ob.type == "LIGHT":
                ob.rotation_euler.y = math.radians(10)
    for ob in bpy.data.collections["Decor and light"].objects:
        if ob.type != "LIGHT":
            continue
        if ob.name.startswith("Banquette pool"):
            ob.data.energy *= .50
        elif ob.name.startswith("Track warm"):
            ob.data.energy *= .78
        elif ob.name.startswith("Portal table intimate"):
            ob.data.energy *= 1.14
            ob.data.color = (1.0, .78, .57)


def camera(name, pos, target, lens=None, ortho=None):
    data = bpy.data.cameras.new(name)
    cam = bpy.data.objects.new(name, data)
    bpy.data.collections["Cameras"].objects.link(cam)
    cam.location = pos
    cam.rotation_euler = (Vector(target) - cam.location).to_track_quat("-Z", "Y").to_euler()
    if ortho:
        data.type, data.ortho_scale = "ORTHO", ortho
    else:
        data.lens = lens
    return cam


def tall_hall_camera():
    return camera("V9 Tall hall", (1.55, 8.86, 1.70), (3.48, 12.12, 2.91), lens=14.5)


def configure_cycles(samples, requested="AUTO", time_limit=0.0):
    from _cycles import with_openimagedenoise

    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    backends = ("OPTIX", "CUDA", "HIP", "ONEAPI", "METAL") if requested == "AUTO" else (requested,)
    for backend in backends:
        if backend == "CPU":
            break
        try:
            prefs.compute_device_type = backend
            prefs.refresh_devices()
        except (TypeError, RuntimeError):
            continue
        available = [dev for dev in prefs.devices if dev.type == backend]
        if available:
            for dev in prefs.devices:
                dev.use = dev in available
            scene.cycles.device = "GPU"
            print(f"V9 Cycles {backend}: {[d.name for d in available]}", flush=True)
            break
    if scene.cycles.device == "CPU":
        if requested not in ("AUTO", "CPU"):
            raise RuntimeError(f"No {requested} device detected")
        print("V9 Cycles CPU", flush=True)
    scene.cycles.samples = samples
    scene.cycles.time_limit = time_limit
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = .065
    scene.cycles.adaptive_min_samples = 4
    scene.cycles.use_denoising = bool(with_openimagedenoise)
    if with_openimagedenoise:
        scene.cycles.denoiser = "OPENIMAGEDENOISE"
        scene.cycles.denoising_use_gpu = False
        scene.cycles.denoising_input_passes = "RGB_ALBEDO_NORMAL"
        scene.cycles.denoising_prefilter = "ACCURATE"
    scene.cycles.max_bounces = 6
    scene.cycles.diffuse_bounces = 3
    scene.cycles.glossy_bounces = 3
    scene.cycles.transmission_bounces = 5
    scene.cycles.transparent_max_bounces = 8
    scene.cycles.sample_clamp_indirect = 4.0
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.image_settings.compression = 22
    scene.render.resolution_x, scene.render.resolution_y = 1920, 1080
    scene.render.resolution_percentage = 100
    scene.render.use_persistent_data = True
    print(f"V9 OIDN enabled: {scene.cycles.use_denoising}; max samples: {samples}; "
          f"sampling time limit: {time_limit:g}s", flush=True)


def build(palette, assets):
    scene = bpy.context.scene
    assert scene["stage2_variant"] == "A", "A Variant A base from V8 is required"
    materials, apply_uv = map_surfaces(assets, palette)
    build_furniture(assets, palette, materials)
    heater(materials[4])
    apply_uv()
    light_scene(palette)
    scene["interior_revision"] = f"V9 {palette} — {PALETTES[palette][0]}"
    scene["architecture_basis"] = "Variant A V8 a61b6be, provisional 16-riser model"
    scene["shop_zoning"] = "Open stair threshold, steel oak cabinet end and planted edge"
    tall_hall_camera()
    camera("V9 Coffee station front", (4.32, 4.91, 1.70), (5.03, 6.77, 1.32), lens=20)
    camera("V9 Coffee station overhead", (4.63, 6.77, 5.1), (4.63, 6.77, .05), ortho=3.90)
    scene.camera = bpy.data.objects[VIEW_NAMES["01-church-entry"]]


def show(name, enabled):
    group = bpy.data.collections[name]
    group.hide_render = not enabled
    group.hide_viewport = not enabled


def render(view, path, scale=100):
    scene = bpy.context.scene
    plan = view in ("11-plan", "12-bar-plan")
    evening = view == "10-evening"
    youth = view == "09-youth"
    scene.camera = bpy.data.objects[VIEW_NAMES[view]]
    scene.render.resolution_x, scene.render.resolution_y = ((1080, 1920)
        if view == "11-plan" else (1920, 1080))
    scene.render.resolution_percentage = scale
    scene.render.filepath = str(path)
    temporary_objects = list(bpy.data.collections["Ceilings"].objects)
    temporary_objects += list(bpy.data.collections["Upper wall"].objects)
    temporary_objects += [ob for ob in bpy.data.collections["Stair finishes and acoustics"].objects
                          if "ceiling joint" in ob.name.lower()]
    if view == "12-bar-plan":
        scene.camera.data.ortho_scale = 3.90
        temporary_objects += [ob for ob in bpy.data.collections["Decor and light"].objects
                              if ob.type != "LIGHT" and ob.location.z > 2.0]
        temporary_objects += [ob for ob in bpy.data.collections["Coffee and service"].objects
                              if any(part in ob.name for part in ("shelf", "menu", "graphite", "apron", "Wheel-thrown",
                                                                 "pitcher")) and ob.location.z > 1.40]
        temporary_objects += [ob for ob in bpy.data.collections["Integrated light and tactile detail"].objects
                              if ob.type != "LIGHT" and ob.name.startswith("Backbar concealed")]
        temporary_objects += [ob for ob in bpy.data.collections["Artificial plants and natural details"].objects
                              if ob.name.startswith(("Upper backbar greenery", "Trailing handmade",
                                                    "Trailing pothos"))]
    original_hides = {ob: ob.hide_render for ob in temporary_objects}
    light_powers = {ob: ob.data.energy for ob in scene.objects if ob.type == "LIGHT"}
    pane = bsdf(bpy.data.materials["Schematic glazing"]).inputs["Emission Strength"]
    pane_power = pane.default_value
    exposure = scene.view_settings.exposure
    sky = scene.world.node_tree.nodes["Background"].inputs[1]
    sky_power = sky.default_value
    screen = bpy.data.objects["Screen deployed - optional cinema mode"]
    try:
        if plan:
            for ob in temporary_objects:
                ob.hide_render = True
        show("Daily tables removed for youth mode", not youth)
        show("Optional youth and cinema", youth)
        screen.hide_render = not youth
        screen.hide_set(not youth)
        if evening:
            for ob, power in light_powers.items():
                if ob.name.startswith(("Daylight", "Bounce")) or bpy.data.collections["Lights"] in ob.users_collection:
                    ob.data.energy = power*.12
                elif ob.name.startswith("Track warm"):
                    ob.data.energy = power*.14
            sky.default_value = .045
            pane.default_value = .09
            scene.view_settings.exposure = exposure - .15
        print(f"V9 rendering {view} to {path}", flush=True)
        if "FINISHED" not in bpy.ops.render.render(write_still=True) or not path.is_file():
            raise RuntimeError(f"Missing render {path}")
    finally:
        for ob, hidden in original_hides.items():
            ob.hide_render = hidden
        for ob, power in light_powers.items():
            ob.data.energy = power
        pane.default_value = pane_power
        sky.default_value = sky_power
        scene.view_settings.exposure = exposure
        show("Daily tables removed for youth mode", True)
        show("Optional youth and cinema", False)
        screen.hide_render = True
        screen.hide_set(True)


def export_glb(path):
    # glTF supports tangent normals. Substitute those during export and retain the
    # supplementary height-based bump in the editable Cycles scenes.
    for mat in bpy.data.materials:
        if "v9_normal_node" in mat:
            tree = mat.node_tree
            tree.links.new(tree.nodes[mat["v9_normal_node"]].outputs["Normal"], bsdf(mat).inputs["Normal"])
    # Preserve the floor pattern in viewers that cannot evaluate Blender's V8
    # procedural tile shader. The BLEND was saved with the original shader.
    floor = bpy.data.materials["Floor tile"]
    tiles = floor.node_tree.nodes.get("Brick Texture")
    joint = tuple(tiles.inputs["Mortar"].default_value)
    colors = [tuple(tiles.inputs[name].default_value) for name in ("Color1", "Color2")]
    tile_image = bpy.data.images.new("V8 floor tile grid for glTF", 384, 384, alpha=False)
    pixels = []
    for y in range(384):
        for x in range(384):
            grout = min(x % 192, y % 192, 191-x % 192, 191-y % 192) < 1
            pixels.extend(joint if grout else colors[(x // 192 + y // 192) % 2])
    tile_image.pixels.foreach_set(pixels)
    tile_image.pack()
    tile_node = floor.node_tree.nodes.new("ShaderNodeTexImage")
    tile_node.image = tile_image
    floor.node_tree.links.new(tile_node.outputs["Color"], bsdf(floor).inputs["Base Color"])
    for obj in bpy.data.collections["Floors"].objects:
        metric_uv(obj, (1.20, 1.20), world=True)
    bpy.ops.export_scene.gltf(filepath=str(path), export_format="GLB", use_renderable=True,
                              use_visible=True, export_apply=True, export_cameras=False,
                              export_lights=False)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--palette", choices=PALETTES)
    p.add_argument("--assets", type=Path)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--device", default="AUTO", choices=("AUTO", "CPU", "CUDA", "OPTIX", "HIP", "ONEAPI", "METAL"))
    p.add_argument("--samples", type=int, default=20)
    p.add_argument("--time-limit", type=float, default=0.0,
                   help="Cycles sampling seconds per view (0 means unlimited)")
    p.add_argument("--scene-only", action="store_true")
    p.add_argument("--defer-glb", action="store_true")
    p.add_argument("--export-only", action="store_true")
    p.add_argument("--smoke", action="store_true")
    p.add_argument("--views", nargs="+", choices=VIEW_NAMES)
    p.add_argument("--skip-existing", action="store_true")
    args = p.parse_args(sys.argv[sys.argv.index("--") + 1:])
    dest = args.output.resolve()
    dest.mkdir(parents=True, exist_ok=True)
    if args.palette:
        if args.assets is None or not args.assets.is_dir():
            p.error("--palette needs --assets")
        build(args.palette, args.assets.resolve())
    if args.export_only:
        export_glb(dest / "interior.glb")
        return
    configure_cycles(8 if args.smoke else args.samples, args.device,
                     0.0 if args.smoke else args.time_limit)
    if args.smoke:
        render("03-portal", dest / "smoke.png", 30)
    elif args.scene_only:
        bpy.context.preferences.filepaths.save_version = 0
        bpy.ops.file.pack_all()
        bpy.ops.wm.save_as_mainfile(filepath=str(dest / "interior.blend"), compress=True)
        if not args.defer_glb:
            export_glb(dest / "interior.glb")
    else:
        for view in args.views or VIEW_NAMES:
            path = dest / (view + ".png")
            if not (args.skip_existing and path.is_file() and path.stat().st_size):
                render(view, path)


if __name__ == "__main__":
    main()
