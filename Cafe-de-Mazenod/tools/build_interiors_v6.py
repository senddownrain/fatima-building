"""Interior V6: French Loft & Parish Culture, A/B with shared finishes and switchable local scenarios.
Not for construction, procurement or fire-safety assessment.
"""
import argparse
import math
import random
import sys
from pathlib import Path
import bpy
from mathutils import Vector, Matrix

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--variant",choices=("A","B"),required=True)
    parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--smoke-only",action="store_true")
    parser.add_argument("--local-views",action="store_true")
    args=parser.parse_args(sys.argv[sys.argv.index("--")+1:])
    s=bpy.context.scene
    v=args.variant
    assert bpy.data.collections.get("Ceilings") and bpy.data.collections.get("Stair")
    cameras=sorted(bpy.data.collections["Cameras"].objects,key=lambda o:o.name)
    assert len(cameras)==6
    interior=bpy.data.collections.get("Furniture")
    assert interior is not None
    def collection(name):
        c=bpy.data.collections.new(name);interior.children.link(c);return c
    shop=collection("Mini shop - one cabinet and one display counter")
    coffee=collection("Coffee and service")
    seating=collection("Movable seating")
    decor=collection("Decor and light")
    zoning=collection("Open loft divider")
    cinema=collection("Retractable projection screen and projector")
    plants=collection("Artificial plants and natural details")
    library=collection("Open spiritual library and reading")
    finishes=collection("Stair finishes and acoustics")
    r2=collection("R2 optional diagonal shop screen")
    r3=collection("R3 optional offset green screen")
    h4=collection("H4 mobile standing tables")
    youth=collection("Optional youth and cinema")
    events=collection("Optional group meeting")
    r4=collection("R4 optional oak slat screen")
    history=collection("History gallery - classic")
    history_alt=collection("History gallery - modern")
    youth_displaced=collection("Daily tables removed for youth mode")
    high_displaced=collection("Daily table removed for high seating")
    high_station=collection("Optional high wall seating")
    group=seating
    rng=random.Random(44)
    def move(ob):
        if ob.name not in group.objects:group.objects.link(ob)
        for c in list(ob.users_collection):
            if c!=group:c.objects.unlink(ob)
        return ob
    def mat(name,color,rough=.52,metal=0):
        m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True
        p=m.node_tree.nodes.get("Principled BSDF")
        p.inputs["Base Color"].default_value=(*color,1)
        p.inputs["Roughness"].default_value=rough
        p.inputs["Metallic"].default_value=metal
        return m
    def linear_hex(h):
        c=[int(h[i:i+2],16)/255 for i in (0,2,4)]
        return tuple(v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in c)
    oak=mat("Warm oak - sealed matte",linear_hex("AD7950"))
    edge=mat("Matte black thin steel",linear_hex("262725"),.56,.40)
    work=mat("Dark stone-look compact laminate",linear_hex("423E37"),.38)
    seat=mat("Textured contract upholstery",linear_hex("495638"),.78)
    linen=mat("Cream linen accent",linear_hex("E7DDC9"),.83)
    terra=mat("Muted terracotta ceramic",linear_hex("AA6953"),.77)
    leaf1=mat("Deep foliage",linear_hex("405342"),.60)
    leaf2=mat("Olive foliage",linear_hex("737F55"),.62)
    earth=mat("Potting substrate",(.065,.045,.025),.96)
    felt=mat("Black absorptive acoustic backing - conceptual",linear_hex("292A27"),.96)
    under=mat("Light stair soffit finish",linear_hex("DDD4C4"),.82)
    fn=seat.node_tree.nodes; fl=seat.node_tree.links
    weave=fn.new("ShaderNodeTexNoise");weave.inputs["Scale"].default_value=160
    fb=fn.new("ShaderNodeBump");fb.inputs["Strength"].default_value=.18;fb.inputs["Distance"].default_value=.007
    fl.new(weave.outputs["Fac"],fb.inputs["Height"])
    fl.new(fb.outputs["Normal"],fn.get("Principled BSDF").inputs["Normal"])
    sage=mat("Muted olive wall protection",linear_hex("737F55"),.70)
    panel=mat("Washable warm greige wall protection",linear_hex("D4C7AF"),.66)
    amber=mat("Opal lantern diffuser",(.90,.73,.47),.30)
    ap=amber.node_tree.nodes.get("Principled BSDF")
    ap.inputs["Emission Color"].default_value=(1,.78,.50,1)
    ap.inputs["Emission Strength"].default_value=1.6
    warm=mat("Cream washable finish",linear_hex("DED0B8"))
    brass=mat("Matte black hardware",linear_hex("292B28"),.52,.40)
    book=mat("Books and devotional cards",(.32,.08,.04))
    blue=mat("Devotional cards blue",(.09,.17,.28))
    glass=mat("Clear safety glazing - schematic",(.88,.96,.98),.10)
    p=glass.node_tree.nodes.get("Principled BSDF")
    p.inputs["Transmission Weight"].default_value=1
    def cube(name,x,y,z,dx,dy,dz,m,bevel=.012):
        assert min(dx,dy,dz)>0
        bpy.ops.mesh.primitive_cube_add(size=1,location=(x,y,z))
        ob=bpy.context.object;ob.name=name;ob.dimensions=(dx,dy,dz)
        bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
        ob.data.materials.append(m);move(ob)
        if bevel:
            b=ob.modifiers.new("Rounded cleanable edge","BEVEL")
            b.width=min(bevel,min(dx,dy,dz)*.24);b.segments=4
            if hasattr(ob.data,"use_auto_smooth"): ob.data.use_auto_smooth=True
            ob.modifiers.new("Weighted normals","WEIGHTED_NORMAL")
        return ob
    def cyl(name,x,y,z,r,h,m):
        bpy.ops.mesh.primitive_cylinder_add(vertices=32,radius=r,depth=h,location=(x,y,z))
        ob=bpy.context.object;ob.name=name;ob.data.materials.append(m);move(ob)
        return ob
    def rod(name,a,b,r,m):
        d=Vector(b)-Vector(a)
        if d.length<1e-6:return
        ob=cyl(name,*((Vector(a)+Vector(b))/2),r,d.length,m)
        ob.rotation_euler=d.to_track_quat("Z","Y").to_euler()
        return ob
    def label(name,body,x,y,z,size,m,angle=0):
        bpy.ops.object.text_add(location=(x,y,z),rotation=(math.pi/2,0,angle))
        ob=bpy.context.object;ob.name=name;ob.data.body=body;ob.data.align_x="CENTER"
        ob.data.align_y="CENTER";ob.data.size=size;ob.data.extrude=.0007
        ob.data.materials.append(m)
        bpy.ops.object.convert(target="MESH")
        move(bpy.context.object)
    def framebox(name,cx,cy,z,dx,dy,dz,m):
        return cube(name,cx,cy,z,dx,dy,dz,m)
    # Cabinet on wall x=0, facing the hall (+x).
    def cabinet(y,h=2.04,w=1.18):
        x=.26;d=.48
        cube("Cabinet back",.04,y,h/2,.055,w,h,oak)
        for side in (-1,1):
            cube("Cabinet side",x,y+side*(w/2-.025),h/2,d,.05,h,oak)
        for z in (.08,.44,.84,1.24,1.64,h-.025):
            cube("Cabinet shelf",x,y,z,d,w-.10,.045,oak)
        cube("Cabinet lower closed storage",.49,y,.25,.04,w-.10,.38,oak)
        for side in (-1,1):
            leaf=(w-.10)/2
            yc=y+side*leaf/2
            for yy in (yc-leaf/2+.018,yc+leaf/2-.018):
                cube("Glazed door vertical frame",.51,yy,(h+.46)/2,.035,.038,h-.46,edge)
            for zz in (.46,h-.025):
                cube("Glazed door horizontal frame",.51,yc,zz,.035,leaf-.02,.045,edge)
            cube("Lockable glass door",.51,yc,(h+.46)/2,.009,leaf-.065,h-.53,glass,0)
            cube("Cabinet handle",.548,yc-side*.055,.98,.045,.02,.095,brass)
        for z in (.48,.88,1.28,1.68):
            for i in range(5):
                cube("Prayer book",.27,y-.32+i*.15,z+.075,.16,.105,.15,book if i%2 else blue,.003)
    # Counter with a recessed display tray, flush glass top; no raised glass box.
    def display(cx,cy,angle=0):
        def part(name,x,y,z,dx,dy,dz,m,bevel=.008):
            ob=cube(name,cx+x*math.cos(angle)-y*math.sin(angle),cy+x*math.sin(angle)+y*math.cos(angle),z,dx,dy,dz,m,bevel)
            ob.rotation_euler.z=angle
            return ob
        # 0.62 x 1.18, seller-side drawer fronts local -x
        part("Display base storage",0,0,.37,.57,1.13,.66,oak)
        part("Display tray bottom",0,0,.78,.56,1.12,.035,oak)
        for sign in (-1,1):
            part("Flush top long frame",sign*.29,0,.98,.04,1.18,.035,edge)
            part("Flush top short frame",0,sign*.57,.98,.54,.04,.035,edge)
            part("Display side frame",0,sign*.57,.87,.60,.04,.19,oak)
        part("Flush horizontal glass",0,0,.9885,.54,1.10,.018,glass,0)
        part("Customer side closed face",.295,0,.85,.025,1.10,.20,oak)
        part("Seller side exhibition drawer",-.295,0,.85,.025,1.10,.16,oak)
        for z in (.23,.49,.85):
            part("Drawer pull - seller side",-.325,0,z,.045,.20,.025,brass)
        for i in range(6):
            part("Rosary / medal display card",-.08+(i%2)*.17,-.37+(i//2)*.31,.815,.12,.19,.025,warm if i%2 else blue,.003)
            part("Devotional medal",-.08+(i%2)*.17,-.37+(i//2)*.31,.838,.035,.04,.012,brass,.003)
    group=shop
    cabinet(9.38,2.04,1.18)
    display(1.78,9.82)
    group=shop
    # Extra closed cabinet, with black pulls, distinct from lending books.
    cube("Additional shop low cabinet",.23,10.43,.39,.44,.74,.72,oak,.016)
    cube("Additional shop cabinet worktop",.23,10.43,.77,.48,.78,.045,work,.009)
    for yy in (10.26,10.60):
        cube("Additional shop door",.46,yy,.40,.025,.32,.60,oak)
        cube("Matte black cabinet pull",.485,yy,.53,.025,.13,.025,edge)
    cube("Open shop display shelf",.20,10.43,1.22,.36,.72,.035,oak,.008)
    for yy in (10.23,10.43,10.63):
        cube("Shop book for sale",.19,yy,1.32,.16,.12,.16,blue,.005)
    group=library
    # Library sits under long flight; modelled height deliberately below sloping soffit.
    for yy in (10.88,11.64):
        cube("Library side",.22,yy,.78,.40,.035,1.45,oak,.007)
    for z in (.12,.44,.76,1.08,1.43):
        cube("Library open shelf",.22,11.26,z,.40,.75,.035,oak,.006)
    colors=[book,blue,seat,linen,terra]
    for z in (.44,.76,1.08):
        yy=10.94
        while yy<11.56:
            wid=rng.uniform(.045,.085)
            ht=rng.uniform(.16,.27)
            cube("Lending library book",.23,yy,z+.022+ht/2,.22,wid,ht,rng.choice(colors),.004)
            yy+=wid+.012
    cube("Library sign backing",.45,11.26,1.48,.022,.69,.095,edge)
    label("Library sign","BIBLIOTHÈQUE",.465,11.26,1.48,.045,warm,math.pi/2)
    # Low storage for small movable accessories only, not a claimed beanbag store.
    cube("Closed low storage for small event accessories",.23,12.10,.32,.43,.70,.60,oak,.013)
    cube("Low storage black pull",.46,12.10,.42,.025,.18,.025,edge)
    # All variants have the same compact coffee function.
    group=coffee
    def bar(x,y,length,face=1,turn=False,angle=0):
        before={o.name for o in group.objects}
        cube("Coffee base - closed storage",x,y,.47,.68,length,.90,oak)
        cube("Coffee counter washable top",x,y,.96,.76,length+.06,.055,work)
        cube("Coffee counter kickplate",x,y,.065,.64,length,.10,edge)
        for i in range(math.floor(length/.115)):
            yy=y-length/2+.065+i*.115
            cube("Coffee front washable oak slat",x-face*.351,yy,.48,.025,.073,.77,oak,.004)
        cube("Coffee guest ledge",x-face*.24,y,1.07,.26,length+.05,.045,work,.022)
        cube("Guest ledge fascia",x-face*.355,y,1.015,.035,length-.04,.075,edge)
        for i in range(3):
            yy=y+length*(i-1)/3
            cube("Coffee cupboard door",x+face*.35,yy,.48,.025,length/3-.03,.73,oak)
            cube("Cupboard handle",x+face*.373,yy,.76,.035,.14,.026,edge)
        cube("Espresso machine",x,y-.35,1.19,.40,.48,.41,edge)
        cube("Espresso stainless front",x+face*.21,y-.35,1.20,.025,.40,.33,work)
        for yy in (y-.46,y-.24):
            cyl("Espresso group",x+face*.24,yy,1.12,.049,.07,brass)
        cube("Grinder",x,y+.05,1.15,.22,.20,.32,edge)
        cyl("Grinder hopper",x,y+.05,1.36,.095,.15,glass)
        cube("Inset sink",x,y+.55,.997,.40,.36,.027,edge)
        rod("Faucet",(x-face*.17,y+.55,1.0),(x-face*.17,y+.55,1.23),.018,brass)
        rod("Faucet spout",(x-face*.17,y+.55,1.23),(x,y+.55,1.23),.018,brass)
        if turn:
            cube("Short coffee return",x+face*.61,y+length/2-.33,.47,.58,.66,.90,oak)
            cube("Short return top",x+face*.61,y+length/2-.33,.96,.62,.72,.055,work)
        if angle:
            bpy.context.view_layer.update()
            transform=Matrix.Translation((x,y,0)) @ Matrix.Rotation(angle,4,"Z") @ Matrix.Translation((-x,-y,0))
            for ob in group.objects:
                if ob.name not in before: ob.matrix_world=transform @ ob.matrix_world
    def backbar(x,y,length,face):
        cube("Fixed backbar storage",x,y,.46,.53,length,.86,oak)
        cube("Backbar washable worktop",x,y,.925,.59,length+.04,.05,work)
        for z in (1.43,1.82):
            cube("Backbar wall shelf",x,y,z,.30,length,.045,oak)
            for i in range(8):
                yy=y-length/2+.16+i*(length-.32)/7
                cyl("Cup",x+face*.04,yy,z+.067,.045,.085,warm)
        for yy in (y-length/2+.04,y+length/2-.04):
            cube("Backbar graphite frame",x-face*.13,yy,1.40,.035,.035,1.03,edge)
    # Compact C bar, retaining nominal work aisle and low-end access.
    if v=="A":
        bx,by,bl,bf,backx=3.92,6.78,1.95,1,5.43
        backbar(backx,by,bl,-1);bar(bx,by,bl,bf,True)
    else:
        # Portal end 6.65; low ceiling edge 8.75. 1.75m + 0.06m top.
        # No return on this side: keep both ends of work aisle open.
        bx,by,bl,bf,backx=1.80,7.68,1.75,-1,.29
        backbar(backx,by,bl,1);bar(bx,by,bl,bf,False)
        assert by-(bl+.06)/2>6.65 and by+(bl+.06)/2<8.75
    assert abs(backx-bx)-.295-.38>.80
    # Recessed black framing and warm task strip refine the bar front.
    for zz in (.13,.89):
        cube("Bar black horizontal trim",bx-bf*.366,by,zz,.026,bl-.045,.032,edge,.003)
    for yy in (by-bl/2+.035,by+bl/2-.035):
        cube("Bar black end trim",bx-bf*.367,yy,.51,.025,.034,.76,edge,.003)
    cube("Backbar concealed warm task strip",backx,by,1.399,.025,bl-.14,.018,amber,.002)
    # Decorative diagonal insert on guest face; thin metal only.
    fx=bx-bf*.37
    for a,b in ((-.64,-.14),(-.14,.42),(.42,.72)):
        rod("Bar geometric diagonal inlay",(fx,by+a,.20),(fx,by+b,.73),.009,edge)
    label("Bar logo","CAFÉ",bx-bf*.382,by,.83,.13,warm,-bf*math.pi/2)
    # Movable round/square tables and wipe-clean bentwood-inspired chairs.
    group=seating
    def chair(x,y,angle):
        def pos(a,b,z):
            return (x+a*math.cos(angle)-b*math.sin(angle),y+a*math.sin(angle)+b*math.cos(angle),z)
        ob=cube("Bistro upholstered seat",x,y,.46,.41,.42,.065,seat,.065);ob.rotation_euler.z=angle
        for a in (-.155,.155):
            for b in (-.15,.15):
                rod("Splayed oak chair leg",pos(a,b,.44),pos(a*1.14,b*1.14,.02),.019,oak)
            rod("Bentwood chair back upright",pos(a,.14,.42),pos(a,.20,.83),.021,oak)
        curve=bpy.data.curves.new("Bentwood curved back","CURVE");curve.dimensions="3D";curve.bevel_depth=.026;curve.bevel_resolution=4
        sp=curve.splines.new("BEZIER");sp.bezier_points.add(4)
        for bp,a in zip(sp.bezier_points,(-.17,-.09,0,.09,.17)):
            bp.co=pos(a,.18+.06*(1-(a/.17)**2),.79+.045*(1-(a/.17)**2))
            bp.handle_left_type=bp.handle_right_type="AUTO"
        ob=bpy.data.objects.new("Bentwood back rail",curve);group.objects.link(ob);ob.data.materials.append(oak)
        ob=cube("Chair padded lumbar back",*pos(0,.19,.70),.30,.065,.12,seat,.045);ob.rotation_euler.z=angle
    def table(x,y,style="round",two=True):
        if style=="round":cyl("Round cafe tabletop",x,y,.75,.36,.045,oak)
        else:cube("Square cafe tabletop",x,y,.75,.70,.70,.045,oak,.035)
        cyl("Cafe pedestal",x,y,.38,.045,.70,edge)
        cyl("Cafe base",x,y,.035,.24,.055,edge)
        chair(x,y-.62,math.pi);chair(x,y+.62,0)
    def bench(x,y,length,face=-1):
        cube("Recessed oak banquette plinth",x,y,.17,.56,length-.10,.29,oak,.035)
        n=max(1,round(length/.75))
        pitch=(length-.035)/n
        for i in range(n):
            yy=y+(i-(n-1)/2)*pitch
            cube("Individual upholstered seat cushion",x,yy,.435,.67,pitch-.016,.15,seat,.055)
            back=cube("Tailored upholstered back cushion",x-face*.275,yy,.77,.15,pitch-.012,.64,seat,.055)
            back.rotation_euler.y=-face*.095
        for yy in (y-length/2+.065,y+length/2-.065):
            cube("Rounded banquette arm",x,yy,.65,.62,.13,.27,seat,.045)
        for yy in (y-length/2+.36,y+length/2-.36):
            pillow=cube("Linen accent cushion",x-face*.12,yy,.70,.19,.32,.30,linen,.080)
            pillow.rotation_euler.y=face*.16
            pillow.rotation_euler.x=.12
    def sofa_table(x,y,face):
        cyl("Sofa cafe tabletop",x,y,.75,.34,.045,oak)
        cyl("Sofa cafe pedestal",x,y,.38,.045,.70,edge)
        cyl("Sofa cafe base",x,y,.035,.24,.055,edge)
        chair(x+face*.61,y,-face*math.pi/2)
    def stool(x,y):
        cyl("High stool wipe-clean seat",x,y,.76,.19,.055,seat)
        for dx in (-.135,.135):
            for dy in (-.135,.135):
                rod("High stool leg",(x+dx,y+dy,.74),(x+dx*1.25,y+dy*1.25,.025),.018,edge)
        for sign in (-1,1):
            rod("Stool footrest",(x-.17,y+sign*.17,.26),(x+.17,y+sign*.17,.26),.018,edge)
            rod("Stool footrest",(x+sign*.17,y-.17,.26),(x+sign*.17,y+.17,.26),.018,edge)
    def high_table(x,y,stools=True):
        cyl("Standing height bistro table",x,y,1.06,.34,.052,work)
        cyl("High table pedestal",x,y,.54,.055,1.00,edge)
        cyl("High table weighted base",x,y,.035,.29,.06,edge)
        if stools:
            stool(x,y-.60);stool(x,y+.60)
    def high_wall(x,y,length,face=-1):
        cube("High wall bistro counter",x,y,1.06,.48,length,.055,oak,.025)
        for yy in (y-length/2+.13,y+length/2-.13):
            cube("High counter steel leg",x,yy,.52,.045,.045,1.0,edge)
        for yy in (y-.43,y+.43):
            stool(x+face*.54,yy)
    def communal():
        # Moveable paired tables can separate for courses or a party.
        rug=mat("Flat removable commercial rug",(.22,.19,.15),.95)
        cube("Flat weave rug concept",3.70,11.50,.009,2.25,2.80,.018,rug,.003)
        for yy in (10.91,12.09):
            cube("Modular shared table top",3.70,yy,.75,.86,1.16,.055,oak,.025)
            for x in (3.38,4.02):
                for y in (yy-.45,yy+.45):
                    cube("Shared table black leg",x,y,.36,.045,.045,.70,edge)
        for yy in (10.75,11.50,12.25):
            chair(2.98,yy,-math.pi/2);chair(4.42,yy,math.pi/2)
    # Portal 1.40–6.65; provisional projection begins y=5.98.
    length=4.42
    sy=3.73
    assert sy-length/2>=1.40 and sy+length/2<5.98
    bench(.10,sy,length,1)
    group=youth_displaced
    sofa_table(1.06,2.31,1)
    group=seating
    for y in (3.73,5.15):sofa_table(1.06,y,1)
    opposite=(1.48,3.18,4.88) if v=="A" else (1.48,3.18,4.88,6.58)
    for y in opposite:
        group=high_displaced if y==3.18 else seating
        table(4.79,y,"square")
    group=seating
    # D = intimate lounge, E = communal table, F = open hall.
    def lounge_chair(x,y,angle):
        def part(name,a,b,z,dx,dy,dz,m):
            ob=cube(name,x+a*math.cos(angle)-b*math.sin(angle),y+a*math.sin(angle)+b*math.cos(angle),z,dx,dy,dz,m,.07)
            ob.rotation_euler.z=angle
        part("Lounge oak base",0,0,.20,.68,.67,.29,oak)
        part("Lounge seat",0,0,.43,.69,.66,.17,seat)
        part("Lounge upholstered back",0,.28,.74,.72,.15,.65,seat)
        for a in (-.32,.32):
            part("Lounge padded arm",a,0,.61,.13,.65,.24,seat)
    # Same small reading chair outside the stair envelope, displaced from shop queue.
    group=library
    lounge_chair(1.92,11.76,math.pi/2)
    cyl("Reading side table",2.05,12.44,.49,.21,.045,oak)
    cyl("Reading table pedestal",2.05,12.44,.25,.036,.46,edge)
    cyl("Reading table base",2.05,12.44,.025,.16,.045,edge)
    cube("Reading book",2.05,12.44,.526,.18,.13,.025,book,.004)
    # Main circulation space; not an accessibility or evacuation certification.
    assert 4.79-.36-(1.06+.61+.25)>2.0
    assert 1.92-.43>1.35
    assert 1.78-.33-.52>.90
    # Local optional states, never combined with daily layout.
    group=r2
    for x in (.65,1.42):
        rod("R2 end post",(x,8.72,.05),(x,8.72,1.88),.021,edge)
    for z in (.08,1.85):
        rod("R2 frame",(.65,8.72,z),(1.42,8.72,z),.018,edge)
    for a,b in (((.65,.08),(1.42,1.12)),((.65,.68),(1.42,1.85)),((.65,1.48),(1.42,.35)),((.92,.08),(1.42,.66))):
        rod("R2 irregular diagonal",(a[0],8.72,a[1]),(b[0],8.72,b[1]),.012,edge)
    group=r3
    for x in (.15,1.40):
        rod("R3 frame upright",(x,7.92,.04),(x,7.92,1.97),.019,edge)
    for z in (.10,1.93):
        rod("R3 open top bottom",(.15,7.92,z),(1.40,7.92,z),.019,edge)
    cube("R3 lower integrated planter",.775,7.92,.36,1.24,.34,.52,oak,.018)
    cube("R3 planter substrate",.775,7.92,.63,1.14,.27,.025,earth,.003)
    cube("R3 short open shelf",.45,7.92,1.39,.55,.24,.035,oak)
    for x in (.56,1.00):
        rod("R3 sparse diagonal",(x-.35,7.92,.66),(x+.35,7.92,1.92),.012,edge)
    group=h4
    high_table(3.55,10.82,False)
    high_table(3.55,12.15,False)
    group=r4
    for x in (.20,1.35):
        cube("R4 black frame post",x,8.68,.98,.045,.065,1.90,edge)
    for z in (.08,1.91):
        cube("R4 horizontal frame",.775,8.68,z,1.19,.065,.045,edge)
    for i in range(10):
        cube("R4 vertical oak slat",.27+i*.112,8.68,.995,.045,.075,1.79,oak,.004)
    if v=="B":
        group=zoning
        # Separate the guest-side end of B from the shop, without closing the barista aisle.
        for x in (1.55,2.25):
            cube("B divider thin black post",x,8.70,.96,.04,.055,1.84,edge)
        for z in (.10,1.80):
            cube("B divider rail",1.90,8.70,z,.74,.055,.04,edge)
        for i in range(6):
            cube("B divider vertical oak slat",1.60+i*.12,8.70,.95,.043,.07,1.66,oak,.004)
        assert 1.55>1.42 and 8.70<9.23
    group=high_station
    high_wall(5.43,3.18,1.50,-1)
    for y in (2.75,3.61):
        cube("High chair padded back",4.89-.16,y,1.04,.08,.32,.27,seat,.035)
        for yy in (y-.12,y+.12):
            rod("High chair back support",(4.73,yy,.77),(4.73,yy,1.14),.014,edge)
    group=youth
    for j,(x,y) in enumerate(((.86,.75),(1.94,.76),(1.13,1.91),(2.62,1.88))):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=16,location=(x,y,.28))
        ob=bpy.context.object;ob.name="Mobile beanbag";move(ob);ob.data.materials.append(seat if j%2==0 else linen)
        for vert in ob.data.vertices:
            z=vert.co.z
            vert.co.x*=.46*(1-.18*z);vert.co.y*=.44*(1-.20*z);vert.co.z*=.30
            vert.co.y+=.13*max(0,z)
        for poly in ob.data.polygons:poly.use_smooth=True
    cyl("Mobile low youth table",2.05,1.43,.39,.22,.045,oak)
    cyl("Mobile low table base",2.05,1.43,.19,.12,.36,edge)
    # Use the retractable low-end screen; no portable screen in the tall hall.
    assert 2.62+.46<3.63
    group=events
    communal()
    # French details and parish identity, no invented portrait.
    group=decor
    # Reversible finish, not a change to the measured V3 architecture.
    brick=mat("Warm mineral brick accent",(.34,.17,.10),.88)
    nt=brick.node_tree; nodes=nt.nodes; links=nt.links
    tex=nodes.new("ShaderNodeTexBrick")
    tex.inputs["Color1"].default_value=(.35,.17,.10,1)
    tex.inputs["Color2"].default_value=(.22,.095,.055,1)
    tex.inputs["Mortar"].default_value=(.33,.29,.24,1)
    tex.inputs["Scale"].default_value=1
    tex.inputs["Brick Width"].default_value=.24
    tex.inputs["Row Height"].default_value=.07
    tex.inputs["Mortar Size"].default_value=.005
    geo=nodes.new("ShaderNodeNewGeometry")
    sep=nodes.new("ShaderNodeSeparateXYZ");join=nodes.new("ShaderNodeCombineXYZ")
    links.new(geo.outputs["Position"],sep.inputs[0]);links.new(sep.outputs["Y"],join.inputs["X"]);links.new(sep.outputs["Z"],join.inputs["Y"])
    links.new(join.outputs[0],tex.inputs["Vector"]);links.new(tex.outputs["Color"],nodes.get("Principled BSDF").inputs["Base Color"])
    bump=nodes.new("ShaderNodeBump");bump.inputs["Strength"].default_value=.22;bump.inputs["Distance"].default_value=.018
    links.new(tex.outputs["Fac"],bump.inputs["Height"]);links.new(bump.outputs["Normal"],nodes.get("Principled BSDF").inputs["Normal"])
    # Portal lower protective dado, upper brick, and right-wall washable band.
    # No invented brickwork: retain the real plastered portal wall as a cream finish.
    cube("Reversible cream portal finish",-.365,4.025,1.96,.018,5.20,1.42,warm,0)
    cube("Portal child-resistant dado",-.35,4.025,.62,.034,5.20,1.24,sage,0)
    cube("Portal dado top trim",-.32,4.025,1.24,.055,5.20,.045,oak)
    cube("Opposite wall washable dado",5.708,4.25,.62,.034,8.35,1.24,panel,0)
    cube("Opposite wall dado trim",5.68,4.25,1.24,.045,8.35,.04,oak)
    group=finishes
    for y in (yy for yy in opposite if yy!=3.18):
        cube("Acoustic absorptive felt backing",5.66,y,1.73,.040,1.10,1.75,felt,.004)
        for k in range(19):
            yy=y-.525+k*.058
            cube("Acoustic oak slat",5.625,yy,1.73,.030,.031,1.75,oak,.003)
    # Neutral replaceable archive placeholders, not invented parish history.
    def archive_frame(y,z,w,h,number,wood=False):
        cube("Archive picture frame",5.66,y,z,.045,w,h,oak if wood else edge,.006)
        cube("Archive placeholder mat",5.633,y,z,.012,w-.06,h-.06,linen,.002)
        cube("Neutral archive image placeholder",5.623,y,z+.035,.008,w-.14,h-.18,panel,.001)
        label("Archive placeholder caption","ARCHIVE / "+str(number),5.614,y,z-.045,.044,edge,-math.pi/2)
    group=history
    for i,(y,z) in enumerate(((2.40,1.63),(3.18,1.63),(3.96,1.63),(2.40,2.18),(3.18,2.18),(3.96,2.18)),1):
        archive_frame(y,z,.60,.43,i,i%2==0)
    label("History gallery title","HISTOIRE DE LA PAROISSE",5.62,3.18,2.57,.087,edge,-math.pi/2)
    group=history_alt
    for i,(y,z,w,h) in enumerate(((2.41,1.75,.54,.67),(3.10,1.58,.65,.37),(3.25,2.12,.65,.50),(3.92,1.80,.48,.68),(2.46,2.30,.42,.29)),1):
        archive_frame(y,z,w,h,i,i%2==0)
    label("Modern gallery title","MEMOIRE VIVANTE",5.62,3.20,2.60,.090,edge,-math.pi/2)
    group=finishes
    # The existing stairs stay a single structural envelope. Finish is a material layer only.
    for ob in bpy.data.collections["Stair"].objects:
        if ob.type!="MESH" or not ob.name.startswith(("Long concrete","Short lower","Lower landing")):continue
        ob.data.materials.append(oak);oi=len(ob.data.materials)-1
        ob.data.materials.append(under);ui=len(ob.data.materials)-1
        for poly in ob.data.polygons:
            if poly.normal.z>.90:poly.material_index=oi
            elif poly.normal.z<-.30:poly.material_index=oi
    # Schematic ceiling joints, not new beams or an assertion of slab dimensions.
    for y in (1.25,2.50,3.75,5.00,6.25,7.50):
        cube("Low ceiling joint indication",2.865,y,2.897,5.70,.012,.003,panel,0)
    for y in (9.95,11.20,12.45,13.70):
        cube("High ceiling joint indication",2.865,y,8.997,5.70,.012,.003,panel,0)
    group=decor
    sy=3.73
    cube("Framed parish identity panel",-.31,sy,2.34,.065,1.95,.43,edge)
    cube("Cream parish panel",-.27,sy,2.34,.018,1.85,.34,warm)
    label("Cafe sign","Café de Mazenod",-.255,sy,2.34,.135,edge,math.pi/2)
    fy=1.99
    cube("Saint image location - schematic frame",-.33,fy,1.75,.06,.65,.82,oak)
    cube("Saint image placeholder",-.29,fy,1.75,.015,.55,.72,warm)
    cube("Cross vertical",-.272,fy,1.86,.018,.035,.31,brass)
    cube("Cross horizontal",-.272,fy,1.925,.018,.18,.035,brass)
    label("Saint placeholder label","St Eugène",-.268,fy,1.53,.065,edge,math.pi/2)
    nt=oak.node_tree; nodes=nt.nodes; links=nt.links
    noise=nodes.new("ShaderNodeTexNoise");noise.inputs["Scale"].default_value=4;noise.inputs["Detail"].default_value=2
    coord=nodes.new("ShaderNodeTexCoord");scale=nodes.new("ShaderNodeVectorMath");scale.operation="MULTIPLY";scale.inputs[1].default_value=(18,2,2)
    links.new(coord.outputs["Object"],scale.inputs[0]);links.new(scale.outputs[0],noise.inputs["Vector"])
    # Multiscale procedural oak: streaks, local swirl and darker knot-like grain.
    ramp=nodes.new("ShaderNodeValToRGB")
    rr=ramp.color_ramp;rr.elements[0].position=.16;rr.elements[0].color=(*linear_hex("57331D"),1)
    rr.elements[1].position=.84;rr.elements[1].color=(*linear_hex("BF9569"),1)
    rr.elements.new(.42).color=(*linear_hex("95633D"),1)
    rr.elements.new(.60).color=(*linear_hex("AD7B4F"),1)
    wave=nodes.new("ShaderNodeTexWave");wave.wave_type="BANDS";wave.bands_direction="X"
    wave.inputs["Scale"].default_value=2.8;wave.inputs["Distortion"].default_value=8.0
    wave.inputs["Detail Scale"].default_value=1.7
    links.new(scale.outputs[0],wave.inputs["Vector"])
    mix=nodes.new("ShaderNodeMixRGB");mix.blend_type="MULTIPLY";mix.inputs[0].default_value=.28
    links.new(noise.outputs["Fac"],mix.inputs[1]);links.new(wave.outputs["Color"],mix.inputs[2])
    links.new(mix.outputs[0],ramp.inputs[0]);links.new(ramp.outputs[0],nodes.get("Principled BSDF").inputs["Base Color"])
    grain=nodes.new("ShaderNodeBump");grain.inputs["Strength"].default_value=.18;grain.inputs["Distance"].default_value=.005
    links.new(wave.outputs["Fac"],grain.inputs["Height"]);links.new(grain.outputs["Normal"],nodes.get("Principled BSDF").inputs["Normal"])
    # Fine grain and knot-like variation; no unsupported texture downloads.
    knots=nodes.new("ShaderNodeTexNoise")
    knots.inputs["Scale"].default_value=1.6
    knots.inputs["Detail"].default_value=3.0
    links.new(coord.outputs["Object"],knots.inputs["Vector"])
    links.new(knots.outputs["Fac"],wave.inputs["Phase Offset"])
    grain.inputs["Strength"].default_value=.22
    # A single lighting vocabulary: amber lanterns on portal, black pendants opposite.
    def pointlight(name,x,y,z,power,color):
        l=bpy.data.lights.new(name,"POINT");l.energy=power;l.color=color;l.shadow_soft_size=.16
        o=bpy.data.objects.new(name,l);group.objects.link(o);o.location=(x,y,z)
    for y in (2.75,4.00,5.25):
        x=-.12
        cube("Lantern wall plate",-.30,y,2.02,.04,.16,.20,edge)
        rod("Lantern support",(-.29,y,2.13),(x,y,2.13),.016,edge)
        cube("Amber lantern glass",x,y,1.95,.13,.14,.23,amber,.007)
        for xx in (x-.078,x+.078):
            for yy in (y-.084,y+.084):
                rod("Lantern black frame",(xx,yy,1.81),(xx,yy,2.10),.011,edge)
        cube("Lantern top",x,y,2.105,.18,.19,.045,edge)
        cube("Lantern base",x,y,1.795,.18,.19,.045,edge)
        bpy.ops.mesh.primitive_cone_add(vertices=4,radius1=.142,radius2=.035,depth=.12,location=(x,y,2.18),rotation=(0,0,math.pi/4))
        ob=bpy.context.object;ob.name="French lantern peaked roof";move(ob);ob.data.materials.append(edge)
        cyl("Lantern finial",x,y,2.26,.025,.055,edge)
        pointlight("Warm wall lantern",.08,y,1.95,50,(1,.81,.62))
    def pendant(x,y,z=2.30,ceiling=2.89):
        rod("Pendant cord",(x,y,ceiling),(x,y,z+.10),.008,edge)
        bpy.ops.mesh.primitive_cone_add(vertices=32,radius1=.20,radius2=.075,depth=.17,location=(x,y,z))
        ob=bpy.context.object;ob.name="Graphite pendant shade";ob.data.materials.append(edge);move(ob)
        cyl("Warm diffuser",x,y,z-.087,.16,.018,amber)
        pointlight("Warm pendant light",x,y,z-.14,65,(1,.86,.70))
    for y in opposite: pendant(4.79,y)
    pendant(bx,by)
    for y in (by-.55,by+.55):
        pointlight("Backbar task light",backx-bf*.36,y,1.78,38,(1,.86,.72))
    # Black surface tracks with small cylindrical spot heads.
    for x in (2.12,3.28):
        cube("Black ceiling track",x,4.38,2.86,.035,6.25,.04,edge,.003)
        for y in (1.55,3.50,5.45,7.05):
            cyl("Track spot housing",x,y,2.78,.047,.125,edge)
            cyl("Track spot diffuser",x,y,2.715,.038,.010,amber)
            l=bpy.data.lights.new("Track warm spotlight","SPOT");l.energy=35;l.color=(1,.87,.74)
            l.spot_size=math.radians(65);l.spot_blend=.65
            o=bpy.data.objects.new("Track warm spotlight",l);group.objects.link(o);o.location=(x,y,2.70)
    for y in opposite:
        pointlight("Acoustic wall warm wash",5.29,y,2.25,16,(1,.84,.68))
    pointlight("Library shelf light",.63,11.22,1.39,25,(1,.86,.72))
    pointlight("Reading local light",1.82,11.92,1.82,35,(1,.86,.72))
    # Floor reading lamp beside chair, not under the walking headroom.
    rod("Reading lamp thin stem",(1.66,12.24,.05),(1.66,12.24,1.68),.018,edge)
    cyl("Reading lamp base",1.66,12.24,.027,.16,.045,edge)
    cyl("Reading lamp shade",1.66,12.24,1.66,.14,.15,linen)
    pointlight("Stair soffit furniture light",.80,9.12,2.02,23,(1,.86,.72))
    pointlight("Shop display task light",1.77,9.82,1.62,42,(1,.86,.72))
    pointlight("Shop cabinet light",.78,9.40,1.80,28,(1,.86,.72))
    for y,z in ((10.85,4.40),(11.75,4.85),(12.65,4.55)):
        pendant(3.45,y,z,8.94)
    # Bar sign already attached to guest face.
    group=plants
    def plant(name,x,y,z,scale=1,clay=terra):
        r=.16*scale; h=.28*scale
        bpy.ops.mesh.primitive_cone_add(vertices=32,radius1=r*.74,radius2=r,depth=h,location=(x,y,z+h/2))
        ob=bpy.context.object;ob.name=name+" ceramic pot";ob.data.materials.append(clay);move(ob)
        for p in ob.data.polygons:p.use_smooth=len(p.vertices)==4
        cyl(name+" soil",x,y,z+h-.012*scale,r*.92,.015*scale,earth)
        for i in range(13):
            ang=i*2.39996; reach=rng.uniform(.19,.42)*scale
            start=Vector((x,y,z+h))
            end=start+Vector((math.cos(ang)*reach,math.sin(ang)*reach,rng.uniform(.28,.65)*scale))
            rod(name+" stem",start,end,.007*scale,leaf1)
            side=Vector((-math.sin(ang),math.cos(ang),0))
            tip=end+Vector((math.cos(ang)*.19,math.sin(ang)*.19,.035))*scale
            mid=(end+tip)/2+Vector((0,0,.032*scale))
            wid=rng.uniform(.065,.12)*scale
            verts=[tuple(end),tuple(mid+side*wid),tuple(tip),tuple(mid-side*wid),tuple(mid+Vector((0,0,.022*scale)))]
            mesh=bpy.data.meshes.new(name+" leaf mesh");mesh.from_pydata(verts,[],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)]);mesh.update()
            leaf=bpy.data.objects.new(name+" leaf",mesh);group.objects.link(leaf);leaf.data.materials.append(leaf1 if i%2 else leaf2)
            sol=leaf.modifiers.new("Leaf thickness","SOLIDIFY");sol.thickness=.001*scale
    plant("Hall floor artificial plant",4.96,9.63,0,1.20,linen)
    plant("Portal end artificial plant",.19,6.76,0,.42,terra) if v=="A" else None
    plant("Coffee small artificial plant",backx,by+.65,.95,.27,linen)
    plant("Library small artificial plant",.23,12.10,.63,.36,terra)
    group=r3
    for x in (.38,.79,1.15):
        plant("R3 artificial foliage",x,7.92,.64,.50,linen)
    plant("R3 upper shelf foliage",.45,7.92,1.41,.32,terra)
    # Hanging leaf strands on the screen only.
    for j in range(6):
        x=.23+j*.085
        for k in range(9):
            z=1.39-k*.075
            bpy.ops.mesh.primitive_uv_sphere_add(segments=12,ring_count=8,location=(x+.04*math.sin(k),7.79,z))
            ob=bpy.context.object;ob.name="Artificial trailing leaf";move(ob);ob.data.materials.append(leaf1 if k%2 else leaf2)
            ob.scale=(.044,.018,.062)
    group=decor
    def cup(x,y,z):
        cyl("Coffee cup",x,y,z+.045,.045,.075,warm)
        cyl("Coffee saucer",x,y,z+.008,.075,.012,warm)
        cyl("Coffee surface",x,y,z+.084,.038,.003,work)
    for x,y in ((1.06,2.31),(4.79,3.18)):
        cup(x+.10,y+.08,.778)
    cup(bx,by-.14,1.0)
    # Retractable screen on low-end wall; the corridor at x>3.63 stays clear.
    group=cinema
    cube("Retractable screen housing",1.82,.12,2.72,2.68,.12,.12,edge)
    cube("Ceiling projector bracket",1.82,4.05,2.78,.06,.06,.18,edge)
    cube("Ceiling projector",1.82,4.05,2.63,.32,.25,.13,warm)
    cube("Projector lens",1.82,3.91,2.63,.075,.035,.075,edge)
    screen= cube("Screen deployed - optional cinema mode",1.82,.16,1.93,2.54,.018,1.43,warm,0)
    screen.hide_render=True
    screen.hide_set(True)
    group=decor
    def extra_camera(name,location,target,lens=25):
        c=bpy.data.cameras.new(name);c.lens=lens
        ob=bpy.data.objects.new(name,c);bpy.data.collections["Cameras"].objects.link(ob)
        ob.location=location;ob.rotation_euler=(Vector(target)-ob.location).to_track_quat("-Z","Y").to_euler()
        return ob
    plan=cameras[0]
    entry=extra_camera("V5 01 Church entry",(5.48,13.40,1.65),(2.65,7.2,1.85),24)
    reverse=extra_camera("V5 02 Retreat corridor entry",(4.66,-.48,1.65),(3.0,6.0,1.62),24)
    portal=extra_camera("V5 03 Portal",(4.65,6.10,1.65),(.08,3.75,1.37),25)
    opposite_cam=extra_camera("V5 04 Acoustic wall",(1.96,6.00,1.62),(4.85,3.35,1.45),24)
    hall=extra_camera("V5 05 Tall hall",(4.40,8.05,1.67),(2.22,12.35,3.00),23)
    stair=extra_camera("V5 06 Stair",(4.65,12.25,2.15),(.72,11.2,1.45),24)
    shopcam=extra_camera("V5 07 Shop library",(3.65,11.45,1.62),(.80,10.25,1.12),25)
    barcam=extra_camera("V5 08 Coffee comparison",(2.87,5.54,1.67),(2.87,7.30,1.32),20)
    soffit=extra_camera("V5 stair soffit",(2.9,10.7,1.30),(.53,10.03,1.90),24)
    divider=extra_camera("V5 divider",(3.13,6.72,1.58),(.9,8.40,1.15),25)
    reading=extra_camera("V5 reading",(3.72,12.36,1.53),(1.1,11.76,1.04),28)
    activity=extra_camera("V5 events",(4.85,9.00,1.72),(3.4,12.5,1.4),25)
    closebar=extra_camera("V5 bar detail",(2.85,by-1.6,1.65),(bx,by,1.23),27)
    youthcam=extra_camera("V6 youth near low screen",(3.80,3.47,1.60),(1.65,.80,1.15),24)
    historycam=extra_camera("V6 archive gallery",(2.25,3.45,1.63),(5.63,3.18,1.82),24)
    highcam=extra_camera("V6 high seating",(2.90,4.85,1.65),(5.15,3.18,1.05),26)
    optional=[r2,r3,r4,h4,youth,events,history_alt,high_station]
    def show_collection(c,visible):
        c.hide_render=not visible;c.hide_viewport=not visible
    for c in optional:show_collection(c,False)
    s["stage2_variant"]=v
    s["interior_revision"]="V6 French Loft & Parish Culture"
    s["stage2_status"]="Preliminary. 16 long risers is unverified hypothesis, not for construction."
    s.view_settings.exposure=-.40
    base_lights=[o for o in bpy.data.collections["Lights"].objects if o.type=="LIGHT"]
    for light in base_lights:
        light.data.energy*=.62
        light.data.color=(1,.95,.89)
    # The distro Blender previously lacked OpenImageDenoiser. Use CPU without it.
    s.cycles.samples=40;s.cycles.use_denoising=False;s.cycles.device="CPU"
    s.cycles.use_adaptive_sampling=True
    s.cycles.adaptive_threshold=.035
    s.render.resolution_x=1200;s.render.resolution_y=900;s.render.resolution_percentage=85
    out=args.output.resolve();out.parent.mkdir(parents=True,exist_ok=True)
    s.camera=entry
    if args.smoke_only:
        s.cycles.samples=4;s.render.resolution_percentage=25
        s.render.filepath=str(out.parent/"smoke.png")
        bpy.ops.render.render(write_still=True)
        return
    bpy.ops.wm.save_as_mainfile(filepath=str(out))
    errors=[]
    try:
        opts=dict(filepath=str(out.with_suffix(".glb")),export_format="GLB",export_cameras=False,export_lights=False,export_apply=True)
        props=bpy.ops.export_scene.gltf.get_rna_type().properties.keys()
        if "use_visible" in props: opts["use_visible"]=True
        bpy.ops.export_scene.gltf(**opts)
    except Exception as exc:errors.append("GLB: "+str(exc))
    energies={o.name:o.data.energy for o in base_lights}
    def render(cam,name,is_plan=False,evening=False):
        for o in bpy.data.collections["Ceilings"].objects:o.hide_render=is_plan
        for o in bpy.data.collections["Upper wall"].objects:o.hide_render=is_plan
        for o in finishes.objects:
            if "ceiling joint" in o.name.lower():o.hide_render=is_plan
        for o in base_lights:o.data.energy=energies[o.name]*(.10 if evening else 1)
        s.view_settings.exposure=-.72 if evening else -.40
        s.render.resolution_x=1000 if is_plan else 1200
        s.render.resolution_y=1400 if is_plan else 900
        s.camera=cam;s.render.filepath=str(out.parent/(name+".png"))
        try:bpy.ops.render.render(write_still=True)
        except Exception as exc:errors.append(name+": "+str(exc))
    if v=="A":
        for cam,name in ((entry,"view-01"),(reverse,"view-02"),(portal,"view-03"),(historycam,"view-04"),(closebar,"view-05"),(shopcam,"view-06"),(hall,"view-07")):
            render(cam,name)
        show_collection(youth_displaced,False)
        show_collection(youth,True);screen.hide_render=False;screen.hide_set(False)
        render(youthcam,"view-08")
        screen.hide_render=True;screen.hide_set(True);show_collection(youth,False);show_collection(youth_displaced,True)
        show_collection(events,True);render(activity,"view-09");show_collection(events,False)
        render(entry,"view-10",evening=True)
        render(plan,"view-11",is_plan=True)
        if args.local_views:
            render(divider,"local-01-r1-open")
            for c,name in ((r2,"local-02-r2-diagonal"),(r3,"local-03-r3-green"),(r4,"local-04-r4-slats")):
                show_collection(c,True);render(divider,name);show_collection(c,False)
            show_collection(history,False);show_collection(history_alt,True)
            render(historycam,"local-05-history-modern")
            show_collection(history_alt,False);show_collection(history,True)
            show_collection(high_displaced,False);show_collection(high_station,True)
            render(highcam,"local-06-high-seating")
            show_collection(high_station,False);show_collection(high_displaced,True)
            render(reading,"local-07-reading")
            render(soffit,"local-08-oak-soffit")
            changed=[]
            for ob in bpy.data.collections["Stair"].objects:
                if ob.type=="MESH" and ob.name.startswith(("Long concrete","Short lower","Lower landing")):
                    for p in ob.data.polygons:
                        if p.normal.z<-.30:
                            changed.append((p,p.material_index));p.material_index=len(ob.data.materials)-1
            render(soffit,"local-09-light-soffit")
            for p,index in changed:p.material_index=index
    else:
        render(entry,"view-01")
        render(closebar,"view-05")
        render(plan,"view-11",is_plan=True)
    if errors:raise RuntimeError("; ".join(errors))

if __name__=="__main__":main()
