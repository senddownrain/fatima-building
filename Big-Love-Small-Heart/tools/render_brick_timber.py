"""Build the brick and timber hall from the saved, packed V0.8 Blender scene."""
import argparse
import json
import math
import random
import sys
import time
from pathlib import Path
from types import SimpleNamespace

import bpy
from mathutils import Vector

sys.path.insert(0,str(Path(__file__).parent))
import render_local as studio
from hall_v08_surfaces import botany, bump, dressed_stone, mix, noise, paint, ramp, shader, timber

PROJECT=studio.PROJECT
ASSETS=PROJECT/"assets"/"brick-timber"/"gallery"
OUTPUT=PROJECT/"output"/"v08-brick-timber"
W,P,D,H,HH,L=5.30,6.12,.58,2.65,3.40,9.25
BOX=studio.fast_box
PEOPLE={
    "bosco":("domenico","св. Дамінік Савіа"),
    "therese":("maria","св. Марыя Гарэці"),
    "jacinta":("jacinta","св. Жасінта Марту"),
    "francisco":("francisco","св. Францішку Марту"),
    "marto":("carlo","св. Карла Акуціс"),
    "bernadette":("laura","бл. Лаўра Вікуння"),
}
VIEWS={**studio.VIEWS,
       "material-clay":("C9","Evening"),"material-chalk":("C9","Evening"),
       "entry-frame":("C2","Day"),"entry-wide":("C2","Day"),
       "table-study":("T1-T2","Table study"),"table-joined":("T2-J","Table study")}
DEFAULT=("C1-day","C1-evening","C2-day","C3-gallery","C4-portal","C5-family",
         "workshop-detail","workshop-activity","table-study","table-joined")


def get_args():
    parser=argparse.ArgumentParser(description=__doc__)
    source=parser.add_mutually_exclusive_group()
    source.add_argument("--base",type=Path,default=PROJECT/"output"/"v08"/"model.blend")
    source.add_argument("--model",type=Path)
    parser.add_argument("--output",type=Path,default=OUTPUT)
    parser.add_argument("--profile",choices=["build","preview","final"],default="final")
    parser.add_argument("--device",choices=["auto","cpu"],default="auto")
    parser.add_argument("--views",nargs="+",choices=list(VIEWS),default=DEFAULT)
    parser.add_argument("--brick",choices=["clay","chalk"])
    parser.add_argument("--entry",choices=["frame","wide"])
    parser.add_argument("--seconds",type=int,help="Cycles sampling budget per view")
    parser.add_argument("--threads",type=int,default=0)
    return parser.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])


def mat(name,color,rough=.60):
    m=bpy.data.materials.new(name)
    m.use_nodes=True
    paint(m,color,rough)
    return m


def move_to(obj,target):
    if target not in obj.users_collection:
        target.objects.link(obj)
    for col in list(obj.users_collection):
        if col!=target:
            col.objects.unlink(obj)
    return obj


def box(collection,name,x,y,z,dx,dy,dz,material,bevel=0):
    return move_to(BOX(name,x,y,z,dx,dy,dz,material,bevel),collection)


def new_shared(name):
    col=bpy.data.collections.new(name)
    for mode in ("Day","Evening","Activity"):
        bpy.data.scenes[mode].collection.children.link(col)
    return col


def clay(name,color,pale_wash):
    m=mat(name,color,.81)
    n,k,bs=shader(m,color,.81)
    pos=n.new("ShaderNodeNewGeometry").outputs["Position"]
    variation=n.new("ShaderNodeObjectInfo").outputs["Random"]
    tint=ramp(n,k,variation,[
        (.07,tuple(c*.69 for c in color)),(.93,tuple(c*1.24 for c in color)),
        (.5,tuple(c*.99 for c in color)),
    ])
    streak=noise(n,k,pos,32,4)
    crush=ramp(n,k,streak,[(.20,(.57,.54,.52)),(.85,(1.12,1.08,1.01))])
    face=mix(n,k,tint,crush,.64)
    wash=ramp(n,k,noise(n,k,pos,11,4),[
        (.42,(.28,.25,.20)),(.75,pale_wash),(.59,(.45,.38,.30)),
    ])
    k.new(mix(n,k,face,wash,.18,"MIX"),bs.inputs["Base Color"])
    texture=noise(n,k,pos,176,2)
    normal=bump(n,k,streak,.66,.0035)
    k.new(bump(n,k,texture,.44,.0010,normal),bs.inputs["Normal"])
    k.new(ramp(n,k,texture,[(.13,(.63,)*3),(.91,(.93,)*3)]),bs.inputs["Roughness"])
    m.use_fake_user=True
    return m


def brick_field(col,name,x0,x1,z0,z1,y,sign,mortar,finish,seed):
    rng=random.Random(seed)
    box(col,name+" / lime mortar",(x0+x1)/2,y,(z0+z1)/2,x1-x0,.009,z1-z0,mortar)
    course=.074
    pitch=.249
    for row in range(math.ceil(z1/course)):
        low=max(z0,row*course)
        high=min(z1,(row+1)*course)
        if high-low<.016:
            continue
        datum=(row%2)*pitch*.5-.098+rng.uniform(-.005,.005)
        first=math.floor((x0-datum)/pitch)
        last=math.ceil((x1-datum)/pitch)
        for k in range(first,last):
            left=max(x0,datum+k*pitch)
            right=min(x1,datum+(k+1)*pitch)
            if right-left<.019:
                continue
            obj=dressed_stone(name+" / brick","y",left,right,low,high,y,sign,rng,finish)
            for vertex in obj.data.vertices:
                vertex.co.y=y+(vertex.co.y-y)*.51
            move_to(obj,col)


def architecture(args):
    finishes=bpy.data.collections["Architecture and finishes"]
    studio.remove_prefix("Hall portal lintel","Hall portal upright","Family portal lintel",
                         "Family portal upright","Crucifix limestone field")
    neutral=mat("Hall / warm putty wipeable dado",(.46,.395,.317),.68)
    darker=mat("Hall / neutral protective profiles",(.286,.245,.201),.60)
    cove=mat("Hall / lime plaster",(.71,.665,.585),.82)
    relief=cove.node_tree
    pos=relief.nodes.new("ShaderNodeNewGeometry").outputs["Position"]
    fleck=noise(relief.nodes,relief.links,pos,61,3)
    relief.links.new(bump(relief.nodes,relief.links,fleck,.22,.0012),
                     relief.nodes.get("Principled BSDF").inputs["Normal"])
    oak=mat("Window / medium warm vertical oak",(.245,.140,.075),.51)
    timber(oak,(.245,.140,.075),2)
    oak_cross=mat("Window / horizontal oak trim",(.225,.121,.056),.50)
    timber(oak_cross,(.225,.121,.056),0)
    putty_prefix=("olive protective","sage protective","boards protective","Impact panel seam",
                  "Rounded impact top","Washable base trim")
    for obj in list(finishes.objects):
        if obj.name.startswith(putty_prefix):
            if obj.location.y>9.20 or obj.location.y<.065:
                bpy.data.objects.remove(obj,do_unlink=True)
                continue
            obj.data.materials[0]=darker if obj.name.startswith(("Rounded","Washable")) else neutral
        if obj.name.startswith(("Long wall","Window wall","Window sill wall","Window head wall",
                                "Entrance wall","Entrance lintel")):
            obj.data.materials[0]=cove
        if obj.name.startswith("Window frame"):
            obj.location.y-=.002
    window=new_shared("W-window / vertical oak")
    surface=L-.016
    sill,head=.90,2.50
    wl,wr=(W-2.10)/2,(W+2.10)/2
    for j in range(math.ceil(W/.115)):
        l=.003+j*.115
        r=min(W-.003,l+.112)
        if r-l<.010:
            continue
        for a,b,lo,hi in (
            (l,min(r,wl),.024,HH),
            (max(l,wr),r,.024,HH),
            (max(l,wl),min(r,wr),.024,sill-.022),
            (max(l,wl),min(r,wr),head+.003,HH),
        ):
            if b-a>.004:
                box(window,"Window / vertical tongue and groove",(a+b)*.5,surface,(lo+hi)*.5,
                    b-a,.019,hi-lo,oak,.0014)
    for x in (wl-.013,wr+.013):
        box(window,"Window / oak jamb lining",x,L-.021,(sill+head)*.5,.026,.097,head-sill,oak,.003)
    box(window,"Window / trim head",W/2,L-.025,head+.014,wr-wl+.060,.096,.027,oak_cross,.003)
    box(window,"Window / oak skirting",W/2,L-.029,.039,W-.011,.025,.060,oak_cross,.004)

    terra=clay("Brick / dusty terracotta",(.255,.113,.068),(.62,.44,.326))
    chalk=clay("Brick / pale limewash",(.452,.304,.203),(.71,.60,.45))
    finish=terra if args.brick=="clay" else chalk
    mortar=mat("Brick / recessed warm lime joint",(.274,.222,.177),.91)
    portal=new_shared("P / slim brick and timber reveal")
    for side,y,top,sign in [("Hall",P-.005,H,-1),("Family",P+D+.005,HH,1)]:
        brick_field(portal,side+" lintel",.002,W-.002,2.350,top,y,sign,mortar,finish,101)
        for left,right in ((.002,.249),(W-.270,W-.002)):
            brick_field(portal,side+" jamb",left,right,.023,2.350,y,sign,mortar,finish,101)
    entry=new_shared("W-entry / brick door surround")
    wide=new_shared("W-entry / broad cladding extension")
    left,right=1.900,3.400
    for a,b in ((left-.40,left),(right,right+.40)):
        brick_field(entry,"Door surround",a,b,.023,H,.008,1,mortar,finish,341)
    brick_field(entry,"Door header",left,right,2.353,H,.008,1,mortar,finish,341)
    for a,b in ((.003,left-.40),(right+.40,W-.003)):
        brick_field(wide,"Entry extension",a,b,.023,H,.008,1,mortar,finish,341)
    wide.hide_render=wide.hide_viewport=(args.entry=="frame")
    for a,b in ((0,left),(right,W)):
        box(entry,"Entry / washable oak plinth",(a+b)/2,.028,.04,b-a,.023,.066,oak_cross,.004)
    # The existing cross retains its position. A thin plaster fillet closes its former stone field.
    gallery=bpy.data.collections["Gallery"]
    box(gallery,"Crucifix / recessed warm plaster field",W-.018,3.670,1.857,.022,.78,1.28,cove,.004)
    # Give the transverse piece a shallow lap so its visible face clears the upright.
    bpy.data.objects["Crucifix horizontal"].location.x=bpy.data.objects["Crucifix upright"].location.x-.003
    title=bpy.data.objects["Editable Belarusian hall name"]
    title.data.body="Вялікая любоў\nу маленькім сэрцы"
    title.data.size=.084
    title.location.z=2.411


def artwork():
    for old,(new,caption) in PEOPLE.items():
        art=bpy.data.objects["Portrait / editable print "+old]
        material=art.data.materials[0]
        material.name="Gouache sketch / "+new
        tree=material.node_tree
        bs=tree.nodes.get("Principled BSDF")
        tex=next(n for n in tree.nodes if n.type=="TEX_IMAGE")
        image=bpy.data.images.load(str(ASSETS/(new+".jpg")))
        image.pack()
        image.filepath="//assets/brick-timber/gallery/"+new+".jpg"
        tex.image=image
        tree.links.new(tex.outputs["Color"],bs.inputs["Base Color"])
        bs.inputs["Roughness"].default_value=.82
        art.name="Gallery / changeable colour sketch "+new
        # The six new studies use a full 4:5 image instead of the individual archival aspects.
        vertices=art.data.vertices
        cz=sum(v.co.z for v in vertices)/4
        cy=sum(v.co.y for v in vertices)/4
        old_half_h=max(abs(v.co.z-cz) for v in vertices)
        old_half_w=max(abs(v.co.y-cy) for v in vertices)
        frame=bpy.data.objects["Portrait / oak frame "+old]
        nh=min(frame.dimensions.z-.138,(frame.dimensions.y-.102)/.8)*.5
        for vert in vertices:
            vert.co.y=cy+(vert.co.y-cy)/old_half_w*nh*.8
            vert.co.z=cz+.007+(vert.co.z-cz)/old_half_h*nh
        label=bpy.data.objects["Portrait / editable caption "+old]
        label.data.body=caption
        label.data.size=.028
        label.location.z-=.009


def workshop():
    choices=[
        ("Workshop deep olive architectural panel",(.203,.334,.376)),
        ("Low child-height writing panel",(.041,.107,.116)),
        ("Workshop / inset olive title rail",(.311,.111,.063)),
        ("Flush closed cabinet front",(.195,.288,.318)),
    ]
    for name,color in choices:
        finish=mat("Workshop colour / "+name,color,.60)
        for obj in bpy.data.objects:
            if obj.name.startswith(name):
                obj.data.materials[0]=finish
    bpy.data.objects["Workshop / editable Belarusian title"].data.size=.094
    for label in ("display title","prayer intentions title"):
        bpy.data.objects["Workshop / "+label].data.size=.059
    col=bpy.data.collections["Workshop"]
    ochre=mat("Workshop / ochre glazed craft",(.51,.28,.053),.40)
    teal=mat("Workshop / turquoise glazed craft",(.054,.283,.273),.37)
    vessel=studio.lathe("Workshop / display pottery",(.178,.147,1.302),
                        [(.012,0),(.025,.002),(.030,.022),(.028,.052),
                         (.023,.058),(.019,.051),(.021,.017),(.002,.006)],[ochre],24)
    move_to(vessel,col)
    materials=bpy.data.materials
    before=set(bpy.data.objects)
    botany("Workshop / tiny shelf cutting",(.622,.157,1.298),.113,.037,"herb",705,
           teal,materials["Dark dry potting soil"],
           [materials["Leaf / olive green 1"],materials["Leaf / olive green 2"]],
           materials["Fine warm stems"],materials["Leaf midrib"])
    for obj in set(bpy.data.objects)-before:
        move_to(obj,col)


def steel_frame(col,x,y,dx,dy,steel,pad,labeled=False):
    section=.037
    for sx in (-1,1):
        for sy in (-1,1):
            xx=x+sx*(dx/2-.063)
            yy=y+sy*(dy/2-.063)
            box(col,"T2 / square steel tube leg",xx,yy,.347,section,section,.689,steel,.002)
            box(col,"T2 / flush polymer foot",xx,yy,.004,section-.001,section-.001,.008,pad,.001)
    for s in (-1,1):
        box(col,"T2 / square steel tube top rail",x,y+s*(dy/2-.063),.693,dx-.126,section,section,steel,.002)
        box(col,"T2 / square steel tube end rail",x+s*(dx/2-.063),y,.693,section,dy-.126,section,steel,.002)
    if labeled:
        box(col,"T2 / concealed top support",x,y,.697,section,dy-.151,.024,steel,.001)


def camera(scene,col,name,code,location,target,lens):
    data=bpy.data.cameras.new(name)
    data.lens=lens
    data.clip_start=.035
    obj=bpy.data.objects.new(name,data)
    col.objects.link(obj)
    obj.location=location
    obj.rotation_euler=(Vector(target)-Vector(location)).to_track_quat("-Z","Y").to_euler()
    obj["view_id"]=code
    scene.camera=obj
    return obj


def clone(col,original,dx,dy):
    duplicate=original.copy()
    col.objects.link(duplicate)
    duplicate.location.x+=dx
    duplicate.location.y+=dy
    return duplicate


def furniture():
    source=bpy.data.collections["Furniture"]
    steel=mat("T2 / charcoal powder-coated steel",(.029,.031,.030),.38)
    pad=mat("T2 / recessed rubber feet",(.009,.010,.009),.74)
    tabletop=next(o for o in source.objects if o.name=="Modular oak tabletop")
    old=[o for o in source.objects if o.name.startswith("Graphite painted")]
    base_group=[o for o in old if abs(o.location.x-1.12)<.401 and abs(o.location.y-1.10)<.401]
    chair=[o for o in source.objects if o.name.startswith("Chair") and
           abs(o.location.x-1.12)<.26 and abs(o.location.y-1.78)<.29]
    if len(base_group)!=8 or len(chair)!=12:
        raise RuntimeError(f"Unexpected original table/chair grouping: {len(base_group)}, {len(chair)}")
    scene=bpy.data.scenes.new("Table study")
    study=bpy.data.collections.new("T1 and T2 / measured with the original chair")
    scene.collection.children.link(study)
    floor=mat("Study / neutral warm-grey sweep",(.29,.259,.214),.83)
    box(study,"Table study floor",1.3,1.7,-.035,12,10,.065,floor)
    for cx,cy in [(0,.45),(1.72,.45)]:
        for obj in [tabletop]+chair:
            clone(study,obj,cx-1.12,cy-1.10)
    for obj in base_group:
        clone(study,obj,-1.12,.45-1.10)
    steel_frame(study,1.72,.45,.8,.8,steel,pad,True)
    for cx in (1.55,2.35):
        clone(study,tabletop,cx-1.12,3.07-1.10)
        steel_frame(study,cx,3.07,.8,.8,steel,pad,True)
    for obj in chair:
        clone(study,obj,1.55-1.12,3.07-1.10)
    studio.world(scene,"Day")
    scene.world.node_tree.nodes.get("Background").inputs["Strength"].default_value=.29
    for name,loc,power,size in [("Study softbox",(.62,-1.40,3.24),560,3.8),
                                ("Study fill",(2.7,3.5,2.68),320,3.0)]:
        data=bpy.data.lights.new(name,"AREA")
        data.energy=power
        data.shape="DISK"
        data.size=size
        obj=bpy.data.objects.new(name,data)
        study.objects.link(obj)
        obj.location=loc
        obj.rotation_euler=(Vector((.85,1.0,.45))-Vector(loc)).to_track_quat("-Z","Y").to_euler()
    cam=camera(scene,study,"T1 and T2 / same tabletop and chair","T1-T2",
               (1.07,-3.14,1.72),(.85,.70,.47),40)
    camera(scene,study,"T2 / two adjoining modules","T2-J",(.99,4.78,1.84),(1.93,3.07,.63),34)
    scene.camera=cam
    scene.unit_settings.system="METRIC"
    for obj in old:
        bpy.data.objects.remove(obj,do_unlink=True)
    for top in [o for o in source.objects if o.name.startswith("Modular oak tabletop")]:
        steel_frame(source,top.location.x,top.location.y,top.dimensions.x,top.dimensions.y,steel,pad)


def configure_views():
    cams={o["view_id"]:o for o in bpy.data.objects if o.type=="CAMERA" and "view_id" in o}
    for key,loc,target,lens in [
        ("C2",(2.87,7.36,1.64),(2.65,1.70,1.42),25),
        ("C3",(.66,2.79,1.60),(5.15,4.11,1.78),24),
        ("C5",(1.13,6.52,1.70),(2.86,8.64,1.83),24),
        ("C8",(2.76,2.51,1.65),(1.18,.67,1.21),25),
        ("C9",(1.05,4.72,1.46),(.27,6.04,1.49),36),
    ]:
        cam=cams[key]
        cam.location=loc
        cam.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat("-Z","Y").to_euler()
        cam.data.lens=lens
    return cams


def test_variant(name,args):
    wide=bpy.data.collections["W-entry / broad cladding extension"]
    if name.startswith("entry-"):
        wide.hide_render=wide.hide_viewport=(name=="entry-frame")
    else:
        wide.hide_render=wide.hide_viewport=(args.entry=="frame")
    test=name.split("-")[1] if name.startswith("material-") else args.brick
    material=bpy.data.materials["Brick / dusty terracotta" if test=="clay" else "Brick / pale limewash"]
    for obj in bpy.data.objects:
        if obj.name.endswith(" / brick") or " / brick." in obj.name:
            obj.data.materials[0]=material


def run():
    args=get_args()
    args.output=args.output.resolve()
    args.output.mkdir(parents=True,exist_ok=True)
    bpy.ops.wm.open_mainfile(filepath=str((args.model or args.base).resolve()))
    bpy.context.window.scene=bpy.data.scenes["Day"]
    args.brick=args.brick or bpy.context.scene.get("brick_finish","clay")
    args.entry=args.entry or bpy.context.scene.get("entry_cladding","frame")
    if not args.model:
        architecture(args)
        artwork()
        workshop()
        furniture()
        cams=configure_views()
    else:
        cams=configure_views()
    backend,devices=studio.choose_device(args)
    profile=SimpleNamespace(profile=args.profile,threads=args.threads)
    if not args.model:
        bpy.data.scenes["Day"]["brick_finish"]=args.brick
        bpy.data.scenes["Day"]["entry_cladding"]=args.entry
        for mode,view in [("Day","C1-day"),("Evening","C1-evening"),
                          ("Activity","workshop-activity"),("Table study","table-study")]:
            scene=bpy.data.scenes[mode]
            studio.settings(scene,SimpleNamespace(profile="build",threads=args.threads),backend,view)
            scene.render.filepath="//renders/"
            scene.cycles.time_limit=215 if backend=="CPU" else 0
        test_variant("C1-day",args)
        bpy.ops.file.pack_all()
        bpy.context.preferences.filepaths.save_version=0
        bpy.ops.wm.save_as_mainfile(filepath=str(args.output/"model.blend"),relative_remap=False)
        params={"source":"V0.8 limestone / packed blend","base_commit":"5f516ca2d71b2dfd3abef2cd80df2de74a45c454",
                "room_m":[W,L,H,HH],"portal_depth_m":D,"clear_height_m":2.35,"chairs":30,
                "modular_tables":5,"family_tables":1,"dado_height_m":1.10,"board_pitch_m":.115,
                "brick_pitch_m":[.249,.074],"brick":args.brick,"entry":args.entry,"table_profile_m":.037,
                "as_built_verified":False}
        (args.output/"parameters.json").write_text(json.dumps(params,indent=2)+"\n",encoding="utf-8")
        (args.output/"cameras.json").write_text(json.dumps({key:{"location":list(cam.location),
            "rotation":list(cam.rotation_euler),"lens_mm":cam.data.lens} for key,cam in cams.items()},
            indent=2)+"\n",encoding="utf-8")
    if args.profile=="build":
        return
    journal=args.output/"render-settings.json"
    records=json.loads(journal.read_text(encoding="utf-8")) if journal.exists() else {}
    for name in args.views:
        test_variant(name,args)
        key,mode=VIEWS[name]
        scene=bpy.data.scenes[mode]
        bpy.context.window.scene=scene
        scene.camera=cams[key]
        info=studio.settings(scene,profile,backend,name)
        quick=args.profile=="preview"
        if quick:
            scene.render.resolution_x=720
            scene.render.resolution_y=480
            scene.cycles.samples=10
            scene.cycles.adaptive_threshold=.10
        limit=args.seconds if args.seconds is not None else (
            46 if quick else (230 if name in studio.MAIN else 155)) if backend=="CPU" else 0
        scene.cycles.time_limit=limit
        path=args.output/(name+".png")
        scene.render.filepath=str(path)
        start=time.perf_counter()
        print(f"BT_RENDER {name} {backend} time {limit}",flush=True)
        bpy.ops.render.render(write_still=True)
        if not path.is_file() or path.stat().st_size==0:
            raise OSError(f"Missing render {name}")
        records[name]=dict(info,pixels=[scene.render.resolution_x,scene.render.resolution_y],
                           max_samples=scene.cycles.samples,adaptive_threshold=scene.cycles.adaptive_threshold,
                           device_backend=backend,devices=devices,blender=bpy.app.version_string,
                           seconds=round(time.perf_counter()-start,1),time_limit=limit,scene=mode,camera=key)
        journal.write_text(json.dumps(records,indent=2)+"\n",encoding="utf-8")
        print(f"BT_OK {name} {records[name]['seconds']:.1f}s",flush=True)


if __name__=="__main__":
    run()
