"""Build the V0.8 hall from the pinned V0.7 generator, or render its packed blend."""
import argparse
import ast
import json
import math
import random
import sys
import time
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

TOOLS = Path(__file__).resolve().parent
PROJECT = TOOLS.parent
sys.path.insert(0, str(TOOLS))

from hall_v08_surfaces import (botany, bump, dressed_stone, lathe, limestone, mapping,
                               mesh_object, mix, noise, paint, ramp, timber)

VIEWS = {
    "C1-day": ("C1", "Day"),
    "C1-evening": ("C1", "Evening"),
    "C2-day": ("C2", "Day"),
    "C3-gallery": ("C3", "Evening"),
    "C4-portal": ("C4", "Evening"),
    "C5-family": ("C5", "Evening"),
    "workshop-detail": ("C6", "Day"),
    "workshop-activity": ("C8", "Activity"),
    "material-detail": ("C9", "Evening"),
}
MAIN = {"C1-day", "C1-evening", "C2-day"}
ASSETS = PROJECT / "assets" / "v08"


def arguments():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=PROJECT / "output" / "v08")
    parser.add_argument("--model", type=Path, help="Render an existing V0.8 blend")
    parser.add_argument("--views", nargs="+", choices=list(VIEWS), default=list(VIEWS))
    parser.add_argument("--profile", choices=["smoke", "preview", "final", "build"], default="final")
    parser.add_argument("--device", choices=["auto", "cpu"], default="auto")
    parser.add_argument("--threads", type=int, default=0, help="0 uses Blender's automatic thread count")
    return parser.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])


def fast_box(name, x, y, z, dx, dy, dz, material, bev=0, rot=0):
    if min(dx,dy,dz) <= 0:
        return None
    vertices = [(sx*dx/2,sy*dy/2,sz*dz/2)
                for sz in (-1,1) for sx,sy in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    faces = [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
    obj = mesh_object(name, vertices, faces, [material])
    obj.location = (x,y,z)
    obj.rotation_euler.z = rot
    if bev:
        edge = obj.modifiers.new("Soft edges", "BEVEL")
        edge.width = min(bev,min(dx,dy,dz)/3)
        edge.segments = 2
    return obj


def fast_cylinder(name, x, y, z, radius, height, material):
    sides = 24
    vertices = [(radius*math.cos(i*math.tau/sides),radius*math.sin(i*math.tau/sides),side*height/2)
                for side in (-1,1) for i in range(sides)]
    faces = [tuple(reversed(range(sides))),tuple(range(sides,2*sides))]
    faces.extend((i,(i+1)%sides,(i+1)%sides+sides,i+sides) for i in range(sides))
    obj = mesh_object(name, vertices, faces, [material])
    obj.location = (x,y,z)
    for poly in list(obj.data.polygons)[2:]:
        poly.use_smooth = True
    return obj


def build_base(output):
    """Reuse the V0.7 geometry, assets and cameras through its pre-render phase."""
    script = TOOLS / "render_hall_v07.py"
    source = script.read_text(encoding="utf-8")
    boundary = "s.camera=cams['C1'];lighting('day')"
    if source.count(boundary) != 1:
        raise RuntimeError("The V0.7 generation/render boundary has changed")
    tree = ast.parse(source.split(boundary)[0], filename=str(script))
    # Avoid thousands of context updates during V0.7 box and cylinder creation.
    tree.body = [node for node in tree.body if not (isinstance(node, ast.FunctionDef)
                                                   and node.name in {"box", "cyl"})]
    ns = {"__file__": str(script), "box": fast_box, "cyl": fast_cylinder}
    original_args = sys.argv
    try:
        sys.argv = ["blender", "--", "--output", str(output), "--preview"]
        exec(compile(tree, str(script), "exec"), ns)
    finally:
        sys.argv = original_args
    print("V0.7 geometry complete", flush=True)
    return ns


def remove_prefix(*prefix):
    for obj in list(bpy.data.objects):
        if obj.name.startswith(prefix):
            bpy.data.objects.remove(obj, do_unlink=True)


def sign_text(name, body, location, size, rotation, material, font):
    data = bpy.data.curves.new(name, "FONT")
    data.font = font
    data.body = body
    data.align_x = data.align_y = "CENTER"
    data.size = size
    data.extrude = .00028
    data.materials.append(material)
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    obj.location = location
    obj.rotation_euler = rotation
    return obj


def finishes(base):
    W, L = base["W"], base["L"]
    P, D, H, HH = (base[k] for k in ("P","D","H","HH"))
    box, mat = fast_box, base["mat"]
    for key, color in {"oak":(.177,.090,.042), "chairmat":(.155,.078,.035),
                       "tablewood":(.188,.094,.043), "veneer":(.175,.082,.038)}.items():
        timber(base[key], color, 0 if key == "tablewood" else 2)
    oak = base["oak"]
    horizontal = oak.copy()
    horizontal.name = "Oak / horizontal grain"
    timber(horizontal, (.172,.088,.040), 0)
    reveal = oak.copy()
    reveal.name = "Oak / grain along portal return"
    timber(reveal, (.154,.076,.031), 1)
    crossgrain = base["chairmat"].copy()
    crossgrain.name = "Existing chairs / horizontal grain"
    timber(crossgrain, (.159,.080,.036), 0)
    for obj in bpy.data.objects:
        if obj.name.startswith(("Chair solid rectangular", "Chair narrow horizontal", "Chair broad top",
                                "Chair low front", "Chair low rear")):
            obj.data.materials[0] = crossgrain
        if obj.name.startswith("Chair low side"):
            obj.data.materials[0] = reveal
        if obj.name.startswith(("P1 timber soffit", "Portal timber header", "Workshop timber title",
                                "Rounded display ledge", "Window frame")) and obj.data.materials[0] == oak:
            obj.data.materials[0] = horizontal
        if obj.name.startswith("P1 timber inner reveal"):
            obj.data.materials[0] = oak
        if obj.name.startswith(("Rounded impact top cap", "Washable base trim", "Protected planter shelf")):
            if obj.data.materials[0] == oak:
                obj.data.materials[0] = reveal if obj.dimensions.y > obj.dimensions.x else horizontal

    paint(base["dark"], (.029,.033,.031), .40)
    paint(base["sage"], (.095,.126,.069), .53)
    paint(base["olive"], (.103,.128,.073), .48)
    paint(base["chalk"], (.045,.079,.049), .75)
    for key, tint in [("stone",(.58,.50,.386)),("smoothstone",(.58,.529,.438))]:
        limestone(base[key], tint, key == "smoothstone")
    paint(base["joint"], (.31,.274,.221), .89)
    pale = base["white"]
    paint(pale, (.76,.72,.64), .81)

    floor = base["floor"].node_tree
    brick = next(n for n in floor.nodes if n.type=="TEX_BRICK")
    brick.inputs["Color1"].default_value = (.196,.179,.154,1)
    brick.inputs["Color2"].default_value = (.276,.251,.211,1)
    brick.inputs["Mortar"].default_value = (.093,.082,.067,1)
    brick.inputs["Mortar Size"].default_value = .0040
    pos = next(n for n in floor.nodes if n.type=="NEW_GEOMETRY").outputs["Position"]
    drift = noise(floor.nodes,floor.links,pos,16,3)
    patch = ramp(floor.nodes,floor.links,drift,[(.14,(.52,.55,.57)),(.82,(1.07,1.07,1.05))])
    bs = floor.nodes.get("Principled BSDF")
    floor.links.new(mix(floor.nodes,floor.links,brick.outputs["Color"],patch,.63),bs.inputs["Base Color"])
    floor.links.new(ramp(floor.nodes,floor.links,drift,[(.12,(.39,)*3),(.77,(.62,)*3)]),bs.inputs["Roughness"])

    remove_prefix("P1 full stone lintel", "P1 upper jamb", "P1 smooth limestone lower jamb",
                  "Crucifix limestone architectural field", "Main ceiling flush acoustic",
                  "Family acoustic island absorber", "Family island timber slat")
    def ashlar(name, axis, u0, u1, z0, z1, fixed, sign, seed, upright=False):
        rng = random.Random(seed)
        if axis=="x":
            box(name+" / recessed lime mortar",fixed,(u0+u1)/2,(z0+z1)/2,.010,u1-u0,z1-z0,base["joint"])
        else:
            box(name+" / recessed lime mortar",(u0+u1)/2,fixed,(z0+z1)/2,u1-u0,.010,z1-z0,base["joint"])
        z = z0
        while z < z1-.006:
            top = min(z+rng.uniform(.115,.204),z1)
            if z1-top < .105:
                top = z1
            u = u0
            while u < u1-.01:
                end = u1 if upright else min(u+rng.uniform(.27,.79),u1)
                if u1-end<.15:
                    end = u1
                dressed_stone(name+" / dressed block",axis,u,end,z,top,fixed,sign,rng,base["stone"])
                u = end
            z = top

    for side, yy, top, direction in [("Hall",P-.009,H,-1),("Family",P+D+.009,HH,1)]:
        ashlar(side+" portal lintel","y",.002,W-.002,2.351,top,yy,direction,290+direction)
        for i,(l,r) in enumerate([(0,.25),(W-.27,W)]):
            ashlar(side+" portal upright","y",l,r,.023,2.35,yy,direction,514+i+direction,True)
    ashlar("Crucifix limestone field","x",3.26,4.14,1.16,2.54,W-.007,-1,923)
    for obj in bpy.data.objects:
        if obj.name.startswith(("Crucifix upright","Crucifix horizontal")):
            obj.location.x -= .013

    # Existing laminated slab is preserved. Shallow routed joints pick out glued boards.
    line = mat("Subtle glued board joints","63492F",.51)
    for grp in base["table_assets"]:
        top = grp[0]
        for offset in (-.26,-.118,.048,.207):
            box("Tabletop / fine board seam",top.location.x,top.location.y+offset,.7576,
                top.dimensions.x-.035,.00085,.00035,line)
    # Dark frames and window glazing remain physically separate.
    for obj in bpy.data.objects:
        if obj.name.startswith("Clear window glazing"):
            obj.data.materials[0].node_tree.nodes.get("Principled BSDF").inputs["Roughness"].default_value=.075
    return horizontal


def doors(base, horizontal):
    """Detail both original door leaves within their V0.7 openings."""
    box, mat = fast_box, base["mat"]
    W, entry, y = base["W"], base["ENTRY"], base["DOOR_Y"]
    oak=base["oak"]
    remove_prefix("Entrance door leaf","Entrance door glass","Entrance glazing",
                  "Kitchen glazed leaf","Kitchen glass panel","Kitchen glazing")
    frosted=mat("Door / rolled translucent glass","ADB2A6",.39)
    tree=frosted.node_tree
    bs=tree.nodes.get("Principled BSDF")
    bs.inputs["Transmission Weight"].default_value=.60
    bs.inputs["IOR"].default_value=1.48
    coords=tree.nodes.new("ShaderNodeTexCoord")
    relief=noise(tree.nodes,tree.links,coords.outputs["Object"],145,2)
    tree.links.new(bump(tree.nodes,tree.links,relief,.61,.0016),bs.inputs["Normal"])
    bronze=mat("Door / aged brass hardware","6F5638",.32)
    bronze.node_tree.nodes.get("Principled BSDF").inputs["Metallic"].default_value=.76

    def leaf(name,u,v,width,rotation,handle):
        half=width/2
        def part(label,a,z,dx,dy,dz,material,bevel=.004,depth=0):
            x,y=(u+a,v-depth) if rotation==0 else (u+depth,v+a)
            return box(name+" / "+label,x,y,z,dx,dy,dz,material,bevel,rotation)
        for offset in (-half+.039,half-.039):
            part("oak stile",offset,1.03,.078,.053,2.035,oak,.005)
        part("lower oak panel",0,.353,width-.121,.037,.682,oak)
        part("raised inset panel",0,.355,width-.186,.010,.496,oak,.004,.023 if rotation else -.023)
        for z,h in ((.09,.127),(.682,.109),(1.998,.090)):
            part("oak transom rail",0,z,width-.130,.053,h,horizontal)
        part("rolled glass lite",0,1.344,width-.151,.010,1.235,frosted,.002)
        for z in (1.109,1.412,1.713):
            part("wood division",0,z,width-.133,.031,.029,horizontal,.003)
        part("wood muntin",0,1.344,.029,.031,1.226,oak,.002)
        plate_depth=.035 if rotation else -.035
        part("brass handle plate",handle,1.003,.039,.013,.105,bronze,.008,plate_depth)
        part("brass lever",handle-.026,1.021,.067,.019,.018,bronze,.006,plate_depth*1.40)

    leaf("Entrance left glazed oak leaf",W/2-entry/4,-.014,entry/2-.021,0,.306)
    leaf("Entrance right glazed oak leaf",W/2+entry/4,-.014,entry/2-.021,0,-.306)
    leaf("Kitchen glazed oak leaf",.009,y,base["DOOR_W"]-.025,math.pi/2,.345)
    back=mat("Existing adjoining rooms / schematic neutral","6F6C60",.89)
    box("Kitchen / neutral beyond existing glass",-.26,y,1.10,.035,1.06,2.14,back)
    box("Entrance / neutral beyond existing glass",W/2,-.37,1.31,1.78,.05,2.65,back)


def acoustic(base, horizontal):
    HH,H,W = base["HH"],base["H"],base["W"]
    box, felt = fast_box, base["felt"]
    paint(felt,(.042,.035,.028),.95)
    area = sum(obj.dimensions.y*obj.dimensions.z for obj in bpy.data.objects
               if obj.name.startswith("Integrated acoustic felt backing"))
    # Two inlaid high-zone wings flank a shared pendant raceway.
    for y in (7.19,8.67):
        dx,dy = 3.92,.98
        box("Acoustic / family felt liner",W/2,y,HH-.030,dx,dy,.048,felt,.004)
        for k in range(14):
            box("Acoustic / family oak batten",W/2,y-.456+k*.070,HH-.060,dx,.033,.035,horizontal,.004)
        area+=dx*dy
    # Lower room retains a calm ceiling; carry the rest of the absorption to the side bays.
    for x, y, length in [(W-.028,2.60,.91),(.029,5.08,.44),(W-.029,6.81,.60)]:
        if y>6.7:
            continue
        z=.45
        box("Acoustic / upholstered wall liner",x,y,2.20,.045,length,2*z,felt,.006)
        for i in range(int(length/.052)):
            box("Acoustic / oak wall batten",x+(.029 if x<1 else -.029),y-length/2+.033+i*.052,
                2.20,.035,.027,2*z,base["oak"],.003)
        area+=length*2*z
    return round(area,2)


def pottery_and_plants(base):
    mat = base["mat"]
    L = base["L"]
    remove_prefix("Distant garden tree", "Distant garden canopy", "Ceramic tapered planter",
                  "Pot soil", "Plant branch", "Plant central stem", "Individual green leaf")
    creams = [mat(name,color,.47) for name,color in [
        ("Glazed ivory stoneware","B8AE97"),("Matt terracotta","A95E42"),
        ("Dark olive stoneware","4F5840"),("Glazed sand stoneware","A48E72")]]
    soil=mat("Dark dry potting soil","342C21",.96)
    greens=[]
    for i, color in enumerate(["52712E","385726","63783A","294B25"]):
        material=mat(f"Leaf / olive green {i+1}",color,.36+i*.038)
        bs=material.node_tree.nodes.get("Principled BSDF")
        bs.inputs["Subsurface Weight"].default_value=.075
        bs.inputs["Subsurface Scale"].default_value=.010
        bs.inputs["Coat Weight"].default_value=.11
        greens.append(material)
    bark=mat("Fine warm stems","57543A",.82)
    veins=mat("Leaf midrib","78834D",.75)
    planters = [
        ("Fig at family corner",(.43,8.76,0),1.72,.221,"tree",58,3),
        ("Family corner broad leaves",(4.88,8.72,0),.64,.177,"broad",21,0),
        ("Sill / small sword leaves",(1.98,L-.135,.90),.225,.083,"herb",12,1),
        ("Sill / green rosette",(2.64,L-.116,.90),.21,.09,"broad",68,0),
        ("Sill / upright plant",(3.15,L-.13,.90),.30,.105,"herb",9,2),
        ("Portal / trailing ivy",(.126,5.78,1.88),.51,.092,"trailing",42,0),
        ("Family table / small ceramics",(2.65,7.93,.758),.16,.071,"herb",41,3),
        ("Modular table / small rosette",(4.15,3.10,.758),.12,.068,"broad",39,1),
        ("Modular table / herb cup",(4.15,5.04,.758),.12,.064,"herb",5,0),
        ("Neutral exterior foliage",(2.15,L+2.35,0),2.8,.22,"tree",51,2),
        ("Neutral exterior foliage / side",(4.06,L+3.1,0),3.35,.20,"tree",27,3),
    ]
    for name, pos, height, radius, habit, seed, pot in planters:
        botany(name,pos,height,radius,habit,seed,creams[pot],soil,greens,bark,veins)
    for x,y,z,scale,pot in [(2.87,8.04,.758,.082,0),(4.00,1.18,.758,.060,2),(1.05,3.12,.758,.065,3)]:
        lathe("Table / handmade water carafe",(x,y,z),
              [(.003,0),(.72*scale,0),(.86*scale,.18*scale),(.82*scale,1.17*scale),
               (.57*scale,1.48*scale),(.49*scale,1.86*scale),(.57*scale,1.91*scale),
               (.52*scale,1.95*scale),(.43*scale,1.89*scale),(.38*scale,1.41*scale),(.01,.13*scale)],
              [creams[pot]])

def picture(material, path):
    tree = material.node_tree
    bs = tree.nodes.get("Principled BSDF")
    tex = tree.nodes.new("ShaderNodeTexImage")
    tex.label = "Replace portrait image here"
    tex.image = bpy.data.images.load(str(path),check_existing=True)
    tex.image.pack()
    tex.image.filepath = "//assets/v08/gallery/"+path.name
    tex.extension = "EXTEND"
    tinted = ramp(tree.nodes,tree.links,tex.outputs["Color"],[
        (0,(.025,.018,.012)),(1,(.78,.687,.539)),(.48,(.306,.254,.192)),
    ])
    tree.links.new(tinted,bs.inputs["Base Color"])


def gallery(base, horizontal, font):
    W=base["W"]
    box, mat, spot = fast_box, base["mat"], base["spot"]
    remove_prefix("Gallery frame","Warm paper mat","Replaceable anonymous","Neutral symbolic cross",
                  "Replaceable child question card","Gallery slim picture light","Picture light beam",
                  "Editable Belarusian hall name","Original child question")
    brass=mat("Patinated brass / portrait inner line","967451",.37)
    brass.node_tree.nodes.get("Principled BSDF").inputs["Metallic"].default_value=.60
    paper=mat("Natural cream rag matboard","E3D8C0",.86)
    frame=mat("Ebonized oak frame","3A312A",.39)
    timber(frame,(.060,.047,.034),2)
    entries = [
        (.073,.80,.52,.71,1.81,"bosco","Jan Bosko"),
        (.073,1.52,.46,.63,1.89,"therese","Tereza z Lizie"),
        (W-.073,.80,.48,.68,1.83,"jacinta","Żasinta Martu"),
        (W-.073,1.49,.44,.60,1.78,"francisco","Francišku Martu"),
        (W-.073,4.63,.65,.79,1.87,"marto","Żasinta i Francišku Martu"),
        (W-.073,5.44,.48,.67,1.82,"bernadette","Bernadeta Subiru"),
    ]
    for i,(x,y,w,h,z,file,caption) in enumerate(entries):
        face=1 if x<1 else -1
        box("Portrait / oak frame "+file,x,y,z,.057,w,h,frame if i%3 else horizontal,.007)
        box("Portrait / inner brass bead "+file,x+face*.030,y,z,.012,w-.058,h-.058,brass,.002)
        box("Portrait / archival paper mat "+file,x+face*.037,y,z,.008,w-.075,h-.075,paper,.0015)
        image_path = ASSETS/"gallery"/(file+".jpg")
        image_mat=mat("Archival print / "+file,"D2C5AA",.73)
        picture(image_mat,image_path)
        tex=next(node for node in image_mat.node_tree.nodes if node.type=="TEX_IMAGE")
        aspect=tex.image.size[0]/tex.image.size[1]
        iw=min(w-.14,(h-.197)*aspect)
        ih=iw/aspect
        base["art_plane"]("Portrait / editable print "+file,x+face*.043,y,z+.022,iw,ih,image_mat,face)
        sign_text("Portrait / editable caption "+file,caption,(x+face*.044,y,z-h/2+.065),
                  min(.024,(w-.10)/max(len(caption)*.55,1)),(math.pi/2,0,face*math.pi/2),base["dark"],font)
        box("Portrait / graphite picture light "+file,x+face*.112,y,z+h/2+.048,.19,min(w*.68,.40),.028,
            base["dark"],.004)
        box("Portrait / opal aperture "+file,x+face*.187,y,z+h/2+.032,.045,min(w*.53,.34),.006,
            base["lightmat"],.001)
        spot("V08 art light "+file,(x+face*.238,y,z+h/2+.022),(x,y,z+.02),16 if i in (0,4) else 12,.94,(1,.85,.67))
    sign_text("Editable Belarusian hall name","Вялікая любоў у маленькім сэрцы",
              (W-.067,3.70,2.52),.057,(math.pi/2,0,-math.pi/2),base["dark"],font)


def ink_curve(name, points, material, width=.0024):
    data=bpy.data.curves.new(name,"CURVE")
    data.dimensions="3D"
    data.bevel_depth=width
    data.bevel_resolution=1
    spline=data.splines.new("POLY")
    spline.points.add(len(points)-1)
    for vertex, coord in zip(spline.points,points):
        vertex.co=(*coord,1)
    obj=bpy.data.objects.new(name,data)
    bpy.context.collection.objects.link(obj)
    data.materials.append(material)
    return obj


def workshop(base, horizontal, font):
    mat, box = base["mat"], fast_box
    front=(math.pi/2,0,math.pi)
    remove_prefix("Workshop timber title","Editable workshop title","Writing prompt","Child task sample",
                  "Drawing heading","Intentions heading","Flush replaceable original art paper",
                  "Child drawing","Chalk heart","Display book mockup")
    box("Workshop / inset olive title rail",.95,.100,2.144,1.44,.023,.196,base["chalk"],.010)
    sign_text("Workshop / editable Belarusian title","Маленькія ўчынкі\nвялікай любові",
              (.95,.116,2.150),.064,front,base["cream"],font)
    sign_text("Workshop / display title","Мае ўчынкі",(.72,.108,1.957),.050,front,base["cream"],font)
    sign_text("Workshop / prayer intentions title","Малюся за…",(1.48,.108,1.957),.045,front,base["cream"],font)
    sign_text("Workshop / writing prompt","Каму сёння я магу дапамагчы?",
              (1.18,.118,1.233),.040,front,base["cream"],font)
    sign_text("Workshop / sample chalk writing","Дзякуй!",(1.38,.118,.89),.061,front,base["cream"],font)
    cream, rose, ochre, green, blue, brick = [
        mat(name,color,.81) for name,color in [
            ("Drawing paper / cotton","E5D9BD"),("Drawing paper / powder rose","DEC1B4"),
            ("Crayon / honey yellow","D09D39"),("Crayon / plant green","557145"),
            ("Crayon / slate blue","63818F"),("Crayon / rust","A45443"),
        ]]
    for x,w,h,z,m in [(.420,.240,.278,1.683,cream),(.711,.255,.307,1.681,rose),
                      (1.004,.236,.258,1.697,cream),(1.452,.319,.276,1.684,cream)]:
        box("Workshop / interchangeable thick paper",x,.112,z,w,.004,h,m,.002)
        box("Workshop / fixed top retaining runner",x,.118,z+h/2-.009,w+.016,.013,.017,horizontal,.003)
    def draw(name, points, ink, y=.117, width=.0019):
        return ink_curve("Workshop / "+name,[(x,y,z) for x,z in points],ink,width)
    def loop(cx,cz,rx,rz,n=26):
        return [(cx+rx*math.cos(i*math.tau/n),cz+rz*math.sin(i*math.tau/n)) for i in range(n+1)]
    draw("crayon cottage",[(.337,1.585),(.337,1.681),(.419,1.760),(.502,1.682),(.501,1.585),(.337,1.585)],brick)
    draw("cottage door",[(.405,1.586),(.405,1.645),(.439,1.645),(.439,1.586)],blue)
    draw("sun",loop(.48,1.772,.024,.021),ochre)
    draw("ground",[(.315,1.575),(.359,1.566),(.399,1.577),(.453,1.568),(.528,1.574)],green)
    for x,z in [(.663,1.726),(.724,1.775),(.781,1.703)]:
        draw("flower stem",[(.715,1.562),(.71,1.604),(x-.012,z-.041),(x,z)],green)
        for k in range(5):
            a=k*math.tau/5
            draw("flower petal",loop(x+.019*math.cos(a),z+.019*math.sin(a),.014,.016,13),ochre if k%2 else blue)
    for k,color in enumerate((brick,ochre,green,blue)):
        radius=.090-k*.012
        draw("rainbow",[(1.003+radius*math.cos(i*math.pi/29),1.655+radius*.93*math.sin(i*math.pi/29))
                        for i in range(30)],color,width=.003)
    sign_text("Workshop / sample intention","За сям’ю\nі сяброў",(1.45,.119,1.666),.043,front,base["dark"],font)
    draw("chalk heart",[(1.01+.0044*16*math.sin(t)**3,
                        .99+.0044*(13*math.cos(t)-5*math.cos(2*t)-2*math.cos(3*t)-math.cos(4*t)))
                       for t in (i*math.tau/54 for i in range(55))],base["cream"],.119,.0024)
    for i,(w,h,color) in enumerate([(.102,.19,blue),(.109,.168,brick),(.096,.143,green)]):
        x=.261+.132*i
        book=box("Workshop / display book",x,.148,1.304+h/2,w,.033,h,color,.003)
        book.rotation_euler.y=(i-1)*.067
        box("Workshop / book paper fore-edge",x,.151,1.306+h/2,w-.011,.027,h-.011,cream,.002)
        box("Workshop / cloth cover",x,.170,1.304+h/2,w,.006,h,color,.001)
    box("Workshop / ledge front lip",.40,.245,1.303,.609,.024,.028,horizontal,.008)
    box("Workshop / lidded supply tray",.40,.157,.809,.34,.139,.043,horizontal,.010)

    original, transform = base["chair_assets"][1]
    moved=[]
    dest=Matrix.Translation((.85,5.63,0)) @ Matrix.Rotation(math.pi/2,4,"Z")
    bpy.context.view_layer.update()
    before = set(bpy.data.objects)
    for obj in original:
        copy=obj.copy()
        bpy.context.collection.objects.link(copy)
        copy.name="Activity / relocated "+obj.name
        copy.matrix_world=dest @ transform.inverted() @ obj.matrix_world
        moved.append(copy)
    for j,(cx,cy) in enumerate(base["centers"][:2]):
        for i,(dx,dy,m) in enumerate([(-.13,.05,cream),(.102,-.04,rose),(.135,.162,base["white"])]):
            box("Activity / drawing paper",cx+dx,cy+dy,.762,.204,.156,.003,m,.001,.12*(i-1))
        for i,ink in enumerate((ochre,brick,green,blue)):
            x,y=cx-.200+i*.064,cy-.185+i*.003
            direction=Vector((.068+.005*i,.080-.012*i,0))
            pencil=fast_cylinder("Activity / colored pencil",x,y,.769,.006,direction.length,ink)
            pencil.rotation_euler=direction.to_track_quat("Z","Y").to_euler()
        for i in range(3):
            box("Activity / book cover",cx+.201,cy+.214,.769+i*.007,.147,.165,.008,
                (ochre,blue,green)[i],.002,-.16)
        stroke=[(cx-.192+.010*i,cy+.022+.025*math.sin(i*.22),.765) for i in range(14)]
        ink_curve("Activity / work in progress",stroke,brick,.0016)
        if j==0:
            box("Activity / low rounded organizer",cx+.055,cy-.202,.785,.091,.092,.057,horizontal,.009)
        else:
            box("Activity / covered supplies",cx-.194,cy+.199,.790,.19,.12,.064,base["veneer"],.009)
    return list(original),list(set(bpy.data.objects)-before)


def world(scene, mode):
    w=bpy.data.worlds.new("Exterior sky / "+mode)
    scene.world=w
    w.use_nodes=True
    node=w.node_tree.nodes.get("Background")
    if mode=="Evening":
        node.inputs[0].default_value=(.029,.056,.112,1)
        node.inputs[1].default_value=.19
    else:
        node.inputs[0].default_value=(.66,.77,.94,1)
        node.inputs[1].default_value=.62


def lighting(base):
    W,L,P,H= (base[k] for k in ("W","L","P","H"))
    box, area, spot = fast_box,base["area"],base["spot"]
    remove_prefix("Window daylight","Portal facade wash","Broad task fill",
                  "Workshop wash","Portal concealed linear graze","Family timber wall light",
                  "Family timber opposite light")
    common = [o for o in bpy.data.objects if o.type=="LIGHT"]
    for obj in bpy.data.objects:
        if obj.name.startswith(("French black bell pendant","Pendant warm opal")):
            obj.location.z-=.32
        if obj.name.startswith("Pendant black cable"):
            obj.scale.z=(base["HH"]-2.20)/(base["HH"]-2.52)
            obj.location.z-=.16
        if obj.name.startswith("Small graphite architectural sconce"):
            obj.scale=(.77,.71,.83)
    for obj in common:
        if obj.name.startswith("Pendant pool"):
            obj.location.z-=.32
            obj.data.energy=83
            obj.data.color=(1,.79,.57)
        if obj.name.startswith("P1 texture grazing"):
            obj.data.energy=29
        if obj.name.startswith("Gallery or table directional"):
            obj.data.energy*=.76
            obj.data.color=(1,.91,.77)
    front_strip = box("Portal / concealed brass lip",W/2,P+.023,2.283,W-.77,.022,.021,base["oak"],.002)
    edge=front_strip.location.y
    for x in (.46,W-.46):
        common.append(spot("Portal / narrow side graze",(x,P-.148,2.49),(x+(-.34 if x<1 else .34),P-.025,1.33),
                           35,.52,(1,.84,.64)))
    wash=area("Portal / concealed soffit bounce",(W/2,edge,2.286),(W/2,P+.38,1.84),45,1.5,(1,.83,.62))
    wash.data.shape="RECTANGLE"
    wash.data.size=3.89
    wash.data.size_y=.042
    common.append(wash)
    for x in (.36,W-.36):
        obj=area("Family / oak wall soft graze",(x,8.0,2.94),
                 (.018 if x<1 else W-.018,8.28,1.58),45,.72,(1,.85,.68))
        common.append(obj)
    for yy in (1.28,3.34,5.32):
        common.append(area("Soft task light",(W/2,yy,H-.09),(W/2,yy,.74),63,1.33,(1,.94,.84)))
    common.append(area("Workshop / broad daylight and task wash",(1.39,1.07,2.48),
                       (.95,.04,1.37),87,.77,(1,.94,.82)))
    common.append(area("Gallery / bounced warm wash",(3.97,4.36,2.48),(W-.10,4.08,1.64),39,.79,(1,.83,.65)))

    daylight=area("Day / large soft window source",(2.87,L+.30,2.15),(1.60,5.15,1.03),625,1.38,(.84,.93,1))
    daylight.data.shape="RECTANGLE"
    daylight.data.size=1.75
    daylight.data.size_y=1.25
    skylight=area("Day / exterior sky fill",(3.35,L+2.55,3.83),(2.65,L-.45,1.03),740,3.4,(.81,.90,1))
    dusk=area("Evening / courtyard fill",(3.25,L+1.91,2.84),(2.51,L-.39,1.16),48,2.8,(.52,.67,1))
    for exterior in (daylight,skylight,dusk):
        exterior.visible_camera=False
        exterior.visible_glossy=False
        exterior.visible_transmission=False
    glaze=base["windowmat"].node_tree
    surface=next(node for node in glaze.nodes if node.type=="OUTPUT_MATERIAL").inputs["Surface"]
    selector=glaze.nodes.new("ShaderNodeLightPath")
    mix_glass=glaze.nodes.new("ShaderNodeMixShader")
    transparent=glaze.nodes.new("ShaderNodeBsdfTransparent")
    glaze.links.new(selector.outputs["Is Shadow Ray"],mix_glass.inputs[0])
    glaze.links.new(glaze.nodes.get("Principled BSDF").outputs["BSDF"],mix_glass.inputs[1])
    glaze.links.new(transparent.outputs[0],mix_glass.inputs[2])
    glaze.links.new(mix_glass.outputs[0],surface)
    return common,[daylight,skylight],[dusk]


def collection(name, objects):
    col=bpy.data.collections.new(name)
    for obj in sorted(objects,key=lambda item:item.name):
        col.objects.link(obj)
    return col


def model(output):
    base=build_base(output)
    horizontal=finishes(base)
    doors(base,horizontal)
    acoustic_area=acoustic(base,horizontal)
    pottery_and_plants(base)
    font=bpy.data.fonts.load(str(ASSETS/"fonts"/"GentiumPlus-Regular.ttf"))
    gallery(base,horizontal,font)
    quiet_chair, activity_objects=workshop(base,horizontal,font)
    fixtures, day_lights, evening_lights=lighting(base)
    cams=base["cams"]
    # C1 retains the exact V0.7 transform and focal length. Other views frame the specific work.
    for id,loc,target,lens in [
        ("C3",(.82,3.14,1.65),(5.15,4.24,1.66),27),
        ("C4",(1.12,4.74,1.60),(2.79,6.51,1.79),24),
        ("C5",(1.01,6.50,1.68),(3.10,8.45,1.51),24),
        ("C6",(2.33,1.98,1.52),(.93,.09,1.38),29),
    ]:
        cams[id].location=loc
        cams[id].rotation_euler=(Vector(target)-Vector(loc)).to_track_quat("-Z","Y").to_euler()
        cams[id].data.lens=lens
    cams["C8"]=base["camera"]("C8 / workshop activity",(2.77,2.46,1.69),(1.17,.77,1.14),25)
    cams["C9"]=base["camera"]("C9 / stone and chair",(1.02,4.56,1.12),(.28,6.025,1.16),44)
    for key,cam in cams.items():
        cam["view_id"]=key

    specialized = set(quiet_chair+activity_objects+fixtures+day_lights+evening_lights)
    groups={"Architecture and finishes":[], "Furniture":[], "Workshop":[], "Gallery":[],
            "Greenery and ceramics":[], "Acoustic treatments":[], "Light fixtures":[], "Cameras":[]}
    for obj in bpy.context.scene.objects:
        if obj in specialized:
            continue
        name=obj.name
        if obj.type=="CAMERA":
            group="Cameras"
        elif name.startswith(("Chair","Modular oak","Graphite painted","Tabletop")):
            group="Furniture"
        elif name.startswith(("Workshop","Low child-height","Anchored","Flush closed",
                               "Recessed cabinet","Rounded display ledge")):
            group="Workshop"
        elif name.startswith(("Portrait","Editable Belarusian","Crucifix")):
            group="Gallery"
        elif name.startswith(("Fig","Family corner","Sill /","Portal / trailing","Family table /",
                               "Modular table /","Neutral exterior","Table /","Protected planter")):
            group="Greenery and ceramics"
        elif name.startswith(("Acoustic","Integrated acoustic","Vertical timber acoustic")):
            group="Acoustic treatments"
        elif any(t in name for t in ("track","spotlight","recessed opal","recessed dark",
                                     "Pendant","sconce","concealed brass","pendant")):
            group="Light fixtures"
        else:
            group="Architecture and finishes"
        groups[group].append(obj)
    shared=[collection(name,objs) for name,objs in groups.items()]
    original_scene=bpy.context.scene
    original_collections=list(original_scene.collection.children)
    standard_chair=collection("Furniture / everyday chair",quiet_chair)
    active=collection("Workshop / activity setup",activity_objects)
    lights={"Day":collection("Lighting / day",fixtures+day_lights),
            "Evening":collection("Lighting / evening",evening_lights)}
    for obj in fixtures:
        twin=obj.copy()
        twin.data=obj.data.copy()
        lights["Evening"].objects.link(twin)
        if obj.name.startswith(("Soft task","Workshop / broad")):
            factor=.35
        elif obj.name.startswith("V08 art"):
            factor=1.15
        elif obj.name.startswith("Family / oak wall soft graze"):
            factor=.70
        elif "graze" in obj.name or "soffit" in obj.name or obj.name.startswith("Pendant"):
            factor=1.16
        elif obj.name.startswith("Gallery / bounced"):
            factor=.73
        else:
            factor=.72
        twin.data.energy*=factor
    scenes={"Day":original_scene}
    for mode in ("Evening","Activity"):
        scenes[mode]=bpy.data.scenes.new(mode)
    for mode,scene in scenes.items():
        scene.name=mode
        for col in shared+[lights["Evening" if mode=="Evening" else "Day"],
                            active if mode=="Activity" else standard_chair]:
            scene.collection.children.link(col)
        scene.camera=cams["C8" if mode=="Activity" else "C1"]
        scene.unit_settings.system="METRIC"
        world(scene,mode)
    for col in original_collections:
        if col.users==1:
            bpy.data.collections.remove(col)
        else:
            original_scene.collection.children.unlink(col)
    bpy.context.window.scene=scenes["Day"]
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=="VIEW_3D":
                area.spaces.active.region_3d.view_perspective="CAMERA"
    bpy.context.view_layer.update()
    parameters={key:base[key] for key in ("W","L","P","D","H","HH","DOOR_Y","WIN","SILL","clear")}
    parameters.update(version="0.8",base_commit="ce6c30fb0c82444296b5691a11a2b4dba142e126",
                      dimensions_verified=False, nominal_seats=30, verified_capacity=False,
                      acoustic_gross_m2=acoustic_area, acoustic_measured=False)
    (output/"parameters.json").write_text(json.dumps(parameters,indent=2)+"\n",encoding="utf-8")
    (output/"cameras.json").write_text(json.dumps({key:{"location":list(cam.location),
        "rotation":list(cam.rotation_euler),"lens_mm":cam.data.lens} for key,cam in cams.items()},indent=2)+"\n",
        encoding="utf-8")
    bpy.ops.file.pack_all()
    for texture in bpy.data.images:
        if texture.source=="FILE" and not texture.packed_file:
            raise RuntimeError(f"Unpacked model resource {texture.name}")
    return scenes,cams


def choose_device(args):
    if args.device=="cpu":
        return "CPU",[]
    prefs=bpy.context.preferences.addons["cycles"].preferences
    for backend in ("OPTIX","CUDA","HIP","ONEAPI","METAL"):
        try:
            prefs.compute_device_type=backend
            prefs.refresh_devices()
            found=[d for d in prefs.devices if d.type==backend]
            print(f"Cycles probe {backend}: {[d.name for d in found]}",flush=True)
            if found:
                for d in prefs.devices:
                    d.use=d in found
                return backend,[d.name for d in found]
        except (RuntimeError,TypeError,ValueError) as error:
            print(f"Cycles probe {backend}: {type(error).__name__}",flush=True)
    return "CPU",[]


def settings(scene,args,backend,name):
    final=args.profile in {"final","build"}
    width=1800 if name in MAIN else 1500
    samples=48
    threshold=.066
    if backend!="CPU":
        width=2560 if name in MAIN else 2080
        samples=144 if name in MAIN else 128
        threshold=.020
    if not final:
        width=480 if args.profile=="smoke" else 960
        samples=6 if args.profile=="smoke" else 17
        threshold=.085
    scene.render.engine="CYCLES"
    scene.cycles.device="CPU" if backend=="CPU" else "GPU"
    scene.cycles.samples=samples
    scene.cycles.use_adaptive_sampling=True
    scene.cycles.adaptive_threshold=threshold
    scene.cycles.adaptive_min_samples=4 if final else 3
    scene.cycles.use_denoising=True
    scene.cycles.denoiser="OPENIMAGEDENOISE"
    scene.cycles.denoising_prefilter="FAST"
    scene.cycles.denoising_use_gpu=False
    scene.cycles.max_bounces=7
    scene.cycles.diffuse_bounces=3
    scene.cycles.glossy_bounces=3
    scene.cycles.transmission_bounces=5
    scene.cycles.sample_clamp_indirect=4.5
    scene.render.resolution_x=width
    scene.render.resolution_y=round(width*2/3)
    scene.render.resolution_percentage=100
    scene.render.image_settings.file_format="PNG"
    scene.render.image_settings.color_mode="RGB"
    scene.render.image_settings.color_depth="8"
    scene.view_settings.view_transform="AgX"
    scene.view_settings.look="AgX - Medium High Contrast"
    scene.view_settings.exposure=.17
    if args.threads:
        scene.render.threads_mode="FIXED"
        scene.render.threads=args.threads
    return {"pixels":[width,scene.render.resolution_y],"max_samples":samples,
            "adaptive_threshold":threshold,"denoiser":"OIDN CPU","view_transform":"AgX",
            "look":scene.view_settings.look,"exposure_ev":scene.view_settings.exposure}


def run():
    args=arguments()
    output=args.output.resolve()
    output.mkdir(parents=True,exist_ok=True)
    if args.model:
        bpy.ops.wm.open_mainfile(filepath=str(args.model.resolve()))
        scenes={s.name:s for s in bpy.data.scenes}
        cams={o["view_id"]:o for o in bpy.data.objects if o.type=="CAMERA" and "view_id" in o}
    else:
        scenes,cams=model(output)
    backend,devices=choose_device(args)
    if not args.model and args.profile in {"build","final"}:
        for mode,scene in scenes.items():
            settings(scene,args,backend,"workshop-activity" if mode=="Activity" else "C1-day")
            scene.render.filepath="//renders/"
        bpy.context.preferences.filepaths.save_version=0
        bpy.ops.wm.save_as_mainfile(filepath=str(output/"model.blend"),relative_remap=False)
    if args.profile=="build":
        return
    journal=output/"render-settings.json"
    records=json.loads(journal.read_text(encoding="utf-8")) if journal.exists() else {}
    for name in args.views:
        camera,mode=VIEWS[name]
        scene=scenes[mode]
        bpy.context.window.scene=scene
        scene.camera=cams[camera]
        info=settings(scene,args,backend,name)
        scene.render.filepath=str(output/(name+".png"))
        start=time.perf_counter()
        print(f"V08_RENDER {name} {backend} {info}",flush=True)
        bpy.ops.render.render(write_still=True)
        if not Path(scene.render.filepath).is_file() or Path(scene.render.filepath).stat().st_size==0:
            raise RuntimeError(f"Blender did not write {scene.render.filepath}")
        records[name]=dict(info,blender=bpy.app.version_string,device_backend=backend,
                           devices=devices,scene=mode,camera=camera,seconds=round(time.perf_counter()-start,1))
        journal.write_text(json.dumps(records,indent=2)+"\n",encoding="utf-8")
        print(f"V08_RENDER_OK {name} {records[name]['seconds']:.1f}s",flush=True)


if __name__=="__main__":
    run()
