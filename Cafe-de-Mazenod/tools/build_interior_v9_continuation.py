"""Local furniture study based on the saved A2 Interior V9 scene."""
import argparse
import math
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_interiors_v9 import camera, configure_cycles, new_collection
from v9_continuation_layout import (BAR_FRONT, DISPLAY, DISPLAY_TRAVEL, GUEST_ROUTE,
    MAIN_TABLE, MODES, MODULE, P1_BENCH, P1_CHAIRS, P1_TABLE, P2_STOOLS, P2_TABLE,
    P3_CHAIR, P3_SIDE, SLAB, STOCK_TRAVEL, STORAGE, VIEWS, center, spans)
from v9_finishes import Pieces, bsdf, material, metric_uv, remove_matching

FILE_NAME = "Maison-de-Mazenod-V9-Continuation.blend"
MAT = {
    "oak": "Warm oak - sealed matte",
    "steel": "Matte black thin steel",
    "olive": "Textured contract upholstery",
    "paint": "Muted olive wall protection",
    "brass": "Muted aged brass accents",
    "glass": "Clear safety glazing - schematic",
    "led": "Concealed warm LED opal diffuser",
    "cream": "Cream linen accent",
}


def dims_box(pieces, name, rect, z, height, surface, bevel=.006):
    return pieces.box(name, (*center(rect), z), (*spans(rect), height), surface, bevel)


def place_label(pieces, name, text, xyz, size, surf, reverse=False):
    font = bpy.data.curves.new(name, "FONT")
    font.body, font.size, font.align_x, font.align_y = text, size, "CENTER", "CENTER"
    font.extrude = .00045
    font.materials.append(surf)
    obj = bpy.data.objects.new(name, font)
    pieces.collection.objects.link(obj)
    obj.location = xyz
    obj.rotation_euler = (math.pi/2, 0, math.pi if reverse else 0)
    return obj


def light(group, name, pos, size, power, pitch=0):
    data = bpy.data.lights.new(name, "AREA")
    data.shape, data.size, data.size_y = "RECTANGLE", *size
    data.energy, data.color = power, (1.0, .79, .58)
    obj = bpy.data.objects.new(name, data)
    group.objects.link(obj)
    obj.location = pos
    obj.rotation_euler[0] = pitch


def furniture_table(pieces, name, rect, height, mats, anchored=False):
    oak, steel = mats["oak"], mats["steel"]
    x0, y0, x1, y1 = rect
    dims_box(pieces, name+" protected-edge oak top", rect, height-.021, .042, oak, .012)
    for y in (y0+.059, y1-.059):
        pieces.box(name+" transverse welded tube", ((x0+x1)/2, y, height-.058),
                   (x1-x0-.066, .026, .026), steel)
    for x in (x0+.055, x1-.055):
        pieces.box(name+" longitudinal tube", (x, (y0+y1)/2, height-.058),
                   (.028, y1-y0-.080, .026), steel)
        for y in (y0+.058,) if anchored else (y0+.058, y1-.058):
            pieces.box(name+" steel leg", (x, y, (height-.06)/2),
                       (.031, .031, height-.06), steel)
        if anchored:
            pieces.box(name+" rear bracket into cabinet frame",
                       (x, y1-.091, height-.083), (.040, .185, .038), steel)
    if anchored:
        pieces.box(name+" continuous foot rail", ((x0+x1)/2, y0+.068, .286),
                   (x1-x0-.10, .032, .030), steel)


def drawable(pieces, name, rect, front, bottom, height, mats, axis, travel, tray=False):
    """Create a real tray on a local sliding rig and leave it shut in the base scene."""
    collection = pieces.collection
    parent = bpy.data.objects.new(name+" [slide]", None)
    collection.objects.link(parent)
    parent.empty_display_size = .035
    parent["travel_m"] = travel
    parent["direction"] = "+Y toward shop" if axis == 1 else "-X toward seller"
    start = set(collection.objects)
    oak, steel = mats["oak"], mats["steel"]
    x0, y0, x1, y1 = rect
    dims_box(pieces, name+" bottom", rect, bottom+.012, .024, oak)
    for x in (x0+.009, x1-.009):
        pieces.box(name+" drawer side", (x, (y0+y1)/2, bottom+height*.49),
                   (.018, y1-y0, height*.95), oak)
    for y in (y0+.009, y1-.009):
        pieces.box(name+" drawer rail", ((x0+x1)/2, y, bottom+height*.49),
                   (x1-x0-.024, .018, height*.95), oak)
    if axis == 1:
        pieces.box(name+" oak front", ((x0+x1)/2, front, bottom+height*.52),
                   (x1-x0+.030, .021, height), oak)
        pieces.box(name+" black pull", ((x0+x1)/2, front+.021, bottom+height*.68),
                   (.19, .035, .022), steel)
    else:
        pieces.box(name+" oak front", (front, (y0+y1)/2, bottom+height*.52),
                   (.023, y1-y0+.025, height), oak)
        pieces.box(name+" black pull", (front-.022, (y0+y1)/2, bottom+height*.66),
                   (.036, .189, .023), steel)
    if tray:
        fabric = mats["olive"]
        dims_box(pieces, name+" fabric liner", (x0+.020, y0+.020, x1-.020, y1-.020),
                 bottom+.026, .005, fabric)
    for obj in set(collection.objects)-start:
        obj.parent = parent
    return parent


def cross(pieces, name, x, y, z, size, mat):
    pieces.box(name+" upright", (x, y, z+size/2), (.15*size, .015, size), mat)
    pieces.box(name+" crossbar", (x, y, z+size*.70), (.54*size, .015, .14*size), mat)


def partition(mats):
    collection = new_collection("V9 Continuation | two-sided oak shop partition")
    p = Pieces(collection)
    oak, black, olive = mats["oak"], mats["steel"], mats["paint"]
    brass, cream, glass = mats["brass"], mats["cream"], mats["glass"]
    assert MODULE[2] <= BAR_FRONT[0]-.9 and math.isclose(GUEST_ROUTE, 1.70)
    y = 8.57
    for x, height in ((.60, 2.20), (1.30, 2.20), (1.43, 2.90), (1.82, 2.90)):
        if height > 2.20:
            assert x-.05 > SLAB[0] and SLAB[1]+.05 < y < SLAB[3]-.05
        p.box("Partition square steel upright", (x, y, height/2), (.034, .034, height), black, .003)
        p.box("Demountable floor base plate", (x, y, .009), (.079, .091, .018), black, .003)
        if height > 2.20:
            p.box("Slab anchor allowance", (x, y, 2.885), (.094, .094, .030), black, .003)
    for z in (.85, 2.19):
        p.box("Partition black cross rail", (1.21, y, z), (1.25, .040, .037), black)
    p.box("Top header aligned to actual slab", (1.625, y, 2.89), (.41, .042, .020), black, .003)
    p.tube("Upper side diagonal brace in slab bay", [(1.434, y, 2.22), (1.82, y, 2.62)], .011, black)
    dims_box(p, "Shop cabinet continuous shared oak top", MODULE, .884, .044, oak, .010)
    dims_box(p, "Storage recessed black plinth", (.61, 8.39, 1.79, 8.72), .062, .105, black)
    p.box("Café side fitted oak panel", (1.20, 8.369, .46), (1.20, .033, .765), oak)
    for x in (.603, 1.446, 1.795):
        p.box("Oiled oak cabinet end gable", (x, 8.55, .474), (.031, .380, .793), oak)
    p.box("Fixed infill at corridor-side riser", (1.620, 8.75, .474), (.310, .031, .767), oak)
    x0, y0, x1, y1 = STORAGE
    for i, z in enumerate((.13, .354, .577), 1):
        drawable(p, f"Stock drawer {i}", (x0+.027,y0+.023,x1-.025,y1-.043),
                 y1-.015, z, .205, mats, 1, STOCK_TRAVEL)
    for z in (1.243, 1.613, 1.985, 2.180):
        p.box("Double-sided oak merchandising shelf", (1.197, 8.548, z),
              (1.158, .322, .032), oak)
        p.box("Café side shelf rim", (1.197, 8.398, z+.013), (1.158, .028, .047), oak)
        p.box("Black recessed LED channel", (1.198, 8.52, z-.026),
              (1.128, .027, .017), black, .002)
        p.box("Warm opal lens below oak edge", (1.198, 8.52, z-.038),
              (1.09, .016, .006), mats["led"], .001)
        light(collection, "Shop shelf warm concealed light", (1.197, 8.545, z-.047),
              (1.02, .057), 4.9, .18)
    # Opaque blocking only within the central goods-and-hooks bay.
    p.box("Olive backing in one merchandising bay", (.903, 8.469, 1.443),
          (.489, .028, .368), olive, .004)
    p.tube("Removable black rail for religious articles", [(.69, 8.641, 1.542),
           (1.15, 8.641, 1.542)], .008, black)
    for i in range(5):
        x = .727+i*.093
        p.tube("Removable hook", [(x,8.639,1.551),(x,8.67,1.536),(x,8.662,1.508)], .003, brass)
        points = [(x,8.666,1.514),(x-.025,8.672,1.471),(x-.020,8.672,1.418),
                  (x,8.674,1.392),(x+.020,8.672,1.418),(x+.025,8.672,1.471),(x,8.666,1.514)]
        p.tube("Sample rosary loop", points, .0027, oak)
        for bx, by, bz in points[1:-1]:
            p.lathe("Wooden rosary bead", (bx,by,bz), ((.001,-.004),(.006,-.002),(.006,.003),(.001,.005)), brass, 8)
        cross(p, "Unbranded pendant cross", x, 8.675, 1.331, .054, brass)
    for x, height in ((.727,.226),(.925,.173),(1.122,.209)):
        cross(p, "Plain display cross sample", x, 8.59, 1.629, height, oak)
    for i, x in enumerate((1.275, 1.417, 1.565)):
        p.box("Icon display blank with neutral insert", (x,8.565,1.731+i*.009), (.116,.037,.164+i*.018), oak)
        p.box("Replaceable unprinted icon insert", (x,8.587,1.731+i*.009), (.094,.009,.140+i*.018), cream)
    for i, x in enumerate((.715,.809,.885,.975)):
        p.box("Religious book sample cloth cover", (x,8.586,1.266+.092), (.066,.153,.184), (olive,oak,cream,black)[i])
    p.box("Glazed small goods cabinet rear", (1.598,8.431,1.432), (.344,.018,.333), oak)
    p.box("Lockable display glass", (1.598,8.708,1.427), (.320,.007,.302), glass, .001)
    for x in (1.425,1.772):
        p.box("Glazed door black stile", (x,8.71,1.430), (.021,.027,.337), black, .002)
    for z in (1.260,1.598):
        p.box("Glazed door black rail", (1.598,8.710,z), (.366,.027,.021), black, .002)
    p.box("Glazed case lock plate", (1.74,8.731,1.429), (.023,.015,.029), brass)
    for x in (1.480, 1.58, 1.687):
        p.box("Medallion on removable ivory tray", (x, 8.615, 1.277),
              (.059,.062,.025), cream)
        p.lathe("Brass medallion sample", (x,8.618,1.293),
                ((.001,0),(.020,0),(.022,.003),(.018,.006),(.001,.006)), brass, 16)
    p.box("Shop identity oak frieze", (1.201,8.619,2.088), (1.145,.090,.143), oak, .005)
    place_label(p, "Shop face inscription", "BOUTIQUE PAROISSIALE", (1.201,8.667,2.084), .069, black, True)
    place_label(p, "Café face inscription", "Maison de Mazenod", (1.201,8.571,2.084), .062, black)
    p.box("Recessed olive folio on café side", (1.233,8.418,1.064), (.536,.021,.263), olive)
    return collection


def retrofit_display(mats):
    source = bpy.data.collections["Mini shop - one cabinet and one display counter"]
    p = Pieces(new_collection("V9 Continuation | operable original glass counter"))
    upper_contents = [obj for obj in source.objects if obj.name.startswith(
        ("Rosary / medal display card", "Devotional medal"))]
    remove_matching(source, ("V9 display carcass", "Display tray bottom", "Seller side exhibition drawer",
                             "Seller-side lower oak drawer front", "Drawer pull - seller side"))
    p.box("Original counter side spine", (2.048,9.82,.398), (.037,1.13,.718), mats["oak"])
    p.box("Original counter recessed support deck", (1.779,9.82,.061), (.57,1.10,.051), mats["steel"])
    for i, z in enumerate((.120, .358, .767), 1):
        h = .217 if i < 3 else .158
        rig = drawable(p, f"Glass counter drawer {i}", (1.516,9.28,2.02,10.36),
                       1.487, z, h, mats, 0, DISPLAY_TRAVEL, tray=i==3)
        if i==3:
            for obj in upper_contents:
                obj.parent = rig
    for y in (9.251,10.389):
        p.box("Original counter stabilizing oak end", (1.779,y,.405),
              (.570,.028,.734), mats["oak"])


def chairs(group, positions, mats, high=False):
    p = Pieces(group)
    oak, seat, steel = mats["oak"], mats["olive"], mats["steel"]
    for x,y in positions:
        z = .745 if high else .457
        p.lathe("Olive chair seat", (x,y,z),
                ((.001,0),(.193,0),(.204,.013),(.195,.033),(.001,.034)), seat)
        for dx in (-.150,.150):
            for dy in (-.126,.132):
                p.tube("Compact chair leg", [(x+dx*1.16,y+dy*1.14,.024),
                       (x+dx,y+dy,z)], .015, steel if high else oak)
            p.tube("Upright to curved back", [(x+dx,y-.132,z),
                   (x+dx,y-.182,z+.29)], .016, steel if high else oak)
        dy=-.183
        p.tube("Curved chair back", [(x-.160,y+dy,z+.26),(x,y+dy*1.12,z+.304),
               (x+.160,y+dy,z+.26)], .024, oak)
        if high:
            p.tube("Stool foot rail", [(x-.173,y+.128,.275),(x+.173,y+.128,.275)], .016, steel)


def seat_options(m):
    p1,p2,p3 = (new_collection(f"V9 Continuation | {mode}") for mode in MODES)
    p = Pieces(p1)
    dims_box(p, "Compact banquette oak base", P1_BENCH, .2, .30, m["oak"], .025)
    for x in (.88,1.49):
        p.box("Two separate tailored olive bench cushions", (x,8.047,.438),
              (.597,.482,.119), m["olive"], .044)
        p.box("Olive back cushion below shop display", (x,8.287,.677),
              (.597,.110,.466), m["olive"], .038)
    furniture_table(p, "P1 square bistro table", P1_TABLE, .754, m)
    chairs(p1,P1_CHAIRS,m)
    p.lathe("Oat glazed bud vase", (1.10,7.46,.754),
            ((.001,0),(.031,0),(.044,.045),(.026,.078),(.014,.092),(.012,.065)),m["cream"])

    p = Pieces(p2)
    furniture_table(p,"P2 high table perpendicular to room wall",P2_TABLE,1.064,m,anchored=True)
    chairs(p2,P2_STOOLS,m,high=True)

    p = Pieces(p3)
    target = center(P3_CHAIR)
    source = bpy.data.collections["Open spiritual library and reading"]
    chair_obj = next(obj for obj in source.objects if obj.name.startswith("Compact reading armchair"))
    # Rotate the existing chair's +X seating direction toward the café (-Y).
    shift = Matrix.Translation((*target,0)) @ Matrix.Rotation(-math.pi/2,4,"Z") @ Matrix.Translation((-1.92,-11.76,0))
    for obj in (chair_obj,bpy.data.objects["Cognac reading cushion"]):
        instance = obj.copy()
        p3.objects.link(instance)
        instance.name = "Existing reading armchair moved into P3"
        instance.matrix_world = shift @ obj.matrix_world
        obj["continuation_hide_in_p3"] = True
    x,y=center(P3_SIDE)
    p.lathe("P3 round accessory side table", (x,y,.46), ((.001,0),(.163,0),(.177,.018),(.001,.022)),m["oak"])
    p.lathe("P3 black side-table pedestal", (x,y,0), ((.001,0),(.139,0),(.138,.025),(.032,.050),
            (.026,.442),(.001,.465)),m["steel"])
    light(p3,"P3 pocket side reading light", (x,y,2.05), (.41,.25), 13)


def common_tables(mats):
    groups = ("Movable seating","Daily tables removed for youth mode")
    for name in groups:
        group=bpy.data.collections[name]
        tops=[(obj.location.x,obj.location.y) for obj in group.objects if obj.name.startswith(
            ("Sofa cafe tabletop","Square cafe tabletop"))]
        remove_matching(group,("Sofa cafe tabletop","Sofa cafe pedestal","Sofa cafe base",
                              "Square cafe tabletop","Cafe pedestal","Cafe base"))
        p=Pieces(group)
        for x,y in tops:
            h=MAIN_TABLE/2
            furniture_table(p,"Modular 750 mm square café table",(x-h,y-h,x+h,y+h),.773,mats)


def alternate_screen(m):
    pack=new_collection("V9 Continuation | Screen opposite portal - study only")
    p=Pieces(pack)
    p.box("Study retractable screen above parish gallery", (5.35,3.42,2.72), (.14,2.47,.10),m["steel"])
    p.box("Study deployed 16:9 screen", (5.335,3.42,1.88), (.017,2.30,1.294),m["cream"])
    p.box("Study projector position rotated toward gallery", (1.82,3.42,2.63), (.25,.32,.13),m["cream"])
    pack["use"] = "Select this collection to compare sight lines; original screen remains the daily installation."
    pack.hide_render = pack.hide_viewport = True


def set_mode(mode):
    for key in MODES:
        group=bpy.data.collections[f"V9 Continuation | {key}"]
        group.hide_render=group.hide_viewport=key != mode
    high=bpy.data.collections["Permanent high wall social counter"]
    high.hide_render=high.hide_viewport=mode=="P2"
    for obj in bpy.context.scene.objects:
        if obj.get("continuation_hide_in_p3"):
            obj.hide_render=mode=="P3"
            obj.hide_set(mode=="P3")
    bpy.context.scene["continuation_default"] = mode


def build():
    scene=bpy.context.scene
    assert "V9 A2" in scene["interior_revision"] and scene["stage2_variant"]=="A"
    m={key:bpy.data.materials[name] for key,name in MAT.items()}
    partition(m)
    retrofit_display(m)
    common_tables(m)
    seat_options(m)
    alternate_screen(m)
    for obj in bpy.data.collections["Artificial plants and natural details"].objects:
        if obj.name.startswith("Portal end potted greenery"):
            obj.location.x -= .17
            obj.location.y += .26
        elif obj.name.startswith("Plant near shop threshold"):
            obj.location.x -= .11
            obj.location.y += .33
    bpy.context.view_layer.update()
    for group in bpy.data.collections:
        if group.name.startswith("V9 Continuation |") or group.name in (
                "Movable seating","Daily tables removed for youth mode"):
            for obj in group.objects:
                if obj.type=="MESH" and obj.data.materials:
                    mat=obj.data.materials[0]
                    if mat==m["oak"] and obj.data.users==1:
                        metric_uv(obj,(.85,1.80),grain=True)
                    elif mat in (m["olive"],m["cream"]) and obj.data.users==1:
                        metric_uv(obj,(.17,.17))
    camera("Continuation cafe", (2.62,5.53,1.60), (1.105,8.03,1.13),lens=21)
    camera("Continuation shop", (3.18,10.35,1.67), (1.21,8.58,1.20),lens=23)
    camera("Continuation overview", (3.35,6.43,1.68), (.53,7.64,1.25),lens=14.5)
    camera("Continuation detail", (2.72,9.67,1.60), (1.10,8.57,1.31),lens=29)
    camera("Continuation plan", (1.88,8.45,17), (1.88,8.45,0),ortho=5.9)
    scene["continuation_study"] = "A2 Maison de Mazenod; one cabinet, three local seating modes"
    set_mode("P1")
    scene.camera=bpy.data.objects["Continuation cafe"]


def view(mode, kind, output, smoke=False):
    set_mode(mode)
    scene=bpy.context.scene
    scene.camera=bpy.data.objects[f"Continuation {kind}"]
    if kind=="plan":
        hide=list(bpy.data.collections["Ceilings"].objects)+list(bpy.data.collections["Upper wall"].objects)
        hide += [obj for obj in scene.objects if "ceiling joint" in obj.name.lower()]
        hide += [obj for obj in bpy.data.collections["V9 Continuation | two-sided oak shop partition"].objects
                 if obj.type!="LIGHT" and (obj.location.z>1.16 or "upright" in obj.name)]
        for obj in hide:
            obj.hide_render=True
    elif kind=="detail":
        bpy.data.objects["Stock drawer 2 [slide]"].location.y=STOCK_TRAVEL
    scene.render.resolution_x,scene.render.resolution_y=(1440,1000) if kind=="plan" else (1440,900)
    scene.render.resolution_percentage=33 if smoke else 100
    name="smoke" if smoke else f"{mode}-{kind}"
    scene.render.filepath=str(output/(name+".png"))
    print(f"Continuation rendering {name}",flush=True)
    bpy.ops.render.render(write_still=True)
    if kind=="plan":
        for obj in hide:
            obj.hide_render=False
    if kind=="detail":
        bpy.data.objects["Stock drawer 2 [slide]"].location.y=0


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--output",type=Path,required=True)
    cli.add_argument("--build",action="store_true")
    cli.add_argument("--smoke",action="store_true")
    cli.add_argument("--samples",type=int,default=10)
    cli.add_argument("--time-limit",type=float,default=44.)
    cli.add_argument("--only",nargs="+",help="Render a subset, for example P1-cafe P2-shop")
    args=cli.parse_args(sys.argv[sys.argv.index("--")+1:])
    dest=args.output.resolve()
    dest.mkdir(parents=True,exist_ok=True)
    if args.build:
        build()
        configure_cycles(args.samples,"AUTO")
        bpy.context.preferences.filepaths.save_version=0
        bpy.ops.wm.save_as_mainfile(filepath=str(dest/FILE_NAME),compress=True)
    if args.smoke:
        configure_cycles(6,"AUTO")
        view("P1","cafe",dest,smoke=True)
    elif not args.build:
        configure_cycles(args.samples,"AUTO",args.time_limit)
        requested=args.only or [f"{mode}-{side}" for mode in MODES for side in ("cafe","shop")]+[
            "P1-overview","P1-detail","P1-plan"]
        for name in requested:
            mode,kind=name.split("-",1)
            if mode not in MODES or kind not in VIEWS:
                cli.error(f"Unknown frame {name}")
            if not (dest/(name+".png")).is_file():
                view(mode,kind,dest)


if __name__=="__main__":
    main()
