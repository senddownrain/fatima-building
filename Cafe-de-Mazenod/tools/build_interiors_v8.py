"""Interior V8: Variant A only — atmosphere, materials, integrated lighting and natural zoning.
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
    parser.add_argument("--variant",choices=("A",),required=True)
    parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--smoke-only",action="store_true")
    parser.add_argument("--scene-only",action="store_true",help="Save the furnished scene without exporting or rendering")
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
    high_station=collection("Permanent high wall social counter")
    privacy=collection("Optional reading corner privacy slats")
    zone_books=collection("Optional furniture-based shop zoning")
    zone_green=collection("Optional greenery-based shop zoning")
    accents=collection("Integrated light and tactile detail")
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
    edge=mat("Matte black thin steel",linear_hex("242320"),.40,.48)
    work=mat("Dark stone-look compact laminate",linear_hex("3A342E"),.32)
    seat=mat("Textured contract upholstery",linear_hex("566145"),.78)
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
    ap.inputs["Emission Strength"].default_value=2.2
    warm=mat("Cream washable finish",linear_hex("DED0B8"))
    brass=mat("Matte black hardware",linear_hex("292B28"),.52,.40)
    bronze=mat("Muted aged brass accents",linear_hex("967344"),.40,.68)
    gallery_bg=mat("Warm tobacco olive gallery backing",linear_hex("655D46"),.85)
    claywall=mat("Warm mineral limewash",linear_hex("C8B89E"),.91)
    leather=mat("Cognac accent cushion",linear_hex("A5683E"),.62)
    fn.get("Principled BSDF").inputs["Sheen Weight"].default_value=.22
    book=mat("Books and devotional cards",(.32,.08,.04))
    blue=mat("Devotional cards blue",(.09,.17,.28))
    stone=mat("Warm honed limestone-look tile accent",linear_hex("A89982"),.72)
    sn=stone.node_tree.nodes;sl=stone.node_tree.links
    st=sn.new("ShaderNodeTexNoise");st.inputs["Scale"].default_value=7;st.inputs["Detail"].default_value=4
    sr=sn.new("ShaderNodeValToRGB")
    sr.color_ramp.elements[0].color=(*linear_hex("837561"),1)
    sr.color_ramp.elements[1].color=(*linear_hex("C8B99D"),1)
    sl.new(st.outputs["Fac"],sr.inputs[0]);sl.new(sr.outputs[0],sn.get("Principled BSDF").inputs["Base Color"])
    sb=sn.new("ShaderNodeBump");sb.inputs["Strength"].default_value=.22;sb.inputs["Distance"].default_value=.004
    sl.new(st.outputs["Fac"],sb.inputs["Height"]);sl.new(sb.outputs["Normal"],sn.get("Principled BSDF").inputs["Normal"])
    cn=claywall.node_tree.nodes;cl=claywall.node_tree.links
    cnx=cn.new("ShaderNodeTexNoise");cnx.inputs["Scale"].default_value=24;cnx.inputs["Detail"].default_value=3
    cb=cn.new("ShaderNodeBump");cb.inputs["Strength"].default_value=.13;cb.inputs["Distance"].default_value=.003
    cl.new(cnx.outputs["Fac"],cb.inputs["Height"]);cl.new(cb.outputs["Normal"],cn.get("Principled BSDF").inputs["Normal"])
    led=mat("Concealed warm LED opal diffuser",(.92,.77,.57),.48)
    lp=led.node_tree.nodes.get("Principled BSDF")
    lp.inputs["Emission Color"].default_value=(1,.80,.58,1)
    lp.inputs["Emission Strength"].default_value=3
    planter=mat("Dark olive ceramic planters",linear_hex("4D5142"),.73)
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
    # Shared oak-and-steel furniture language across adjacent shop and lending modules.
    for yy,zz in ((9.38,2.04),(10.43,.77),(11.26,1.45),(12.10,.62)):
        width={9.38:1.18,10.43:.74,11.26:.78,12.10:.70}[yy]
        for y in (yy-width/2+.035,yy+width/2-.035):
            cube("Unified modular furniture black vertical trim",.465,y,zz/2,.027,.028,zz-.025,edge,.003)
        cube("Unified modular furniture black base rail",.465,yy,.075,.026,width-.05,.035,edge,.003)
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
        cube("High social counter solid oak top",x,y,1.08,.53,length,.065,oak,.024)
        for yy in (y-length/2+.11,y+length/2-.11):
            for xx in (x-.20,x+.19):
                cube("High counter steel frame leg",xx,yy,.52,.035,.035,1.04,edge,.003)
            cube("High counter transverse frame",x,yy,.99,.43,.035,.035,edge,.003)
        cube("High counter black front apron",x-.22,y,1.015,.035,length-.16,.045,edge,.004)
        rod("Continuous table foot rail",(x-.20,y-length/2+.11,.29),(x-.20,y+length/2-.11,.29),.018,edge)
        for yy in (y-.52,y,y+.52):
            stool(x+face*.57,yy)
            cube("High chair upholstered back",x-.77,yy,1.04,.10,.34,.29,seat,.045)
            for dy in (-.12,.12):
                rod("High chair back upright",(x-.72,yy+dy,.77),(x-.77,yy+dy,1.12),.014,edge)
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
        if y!=1.48:table(4.79,y,"square")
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
    for y in (11.48,12.04):
        rod("Reading chair visible black sled", (1.59,y,.09),(2.24,y,.09),.019,edge)
        rod("Reading chair frame support", (1.65,y,.09),(1.65,y,.39),.018,edge)
        rod("Reading chair frame support", (2.18,y,.09),(2.18,y,.39),.018,edge)
    cube("Reading lumbar cognac cushion",1.69,11.76,.66,.17,.35,.27,leather,.070)
    # Main circulation space; not an accessibility or evacuation certification.
    assert 4.79-.36-(1.06+.61+.25)>2.0
    assert 1.92-.43>1.35
    assert 1.78-.33-.52>.90
    # Full-height open architectural screen below existing threshold slab.
    group=r4
    ztop=2.72; ydiv=8.62
    for x in (.12,1.30):
        cube("Shop divider full-height steel jamb",x,ydiv,ztop/2,.045,.080,ztop,edge,.004)
    for z in (.025,ztop-.025):
        cube("Shop divider floor ceiling channel",.71,ydiv,z,1.225,.09,.05,edge,.004)
    for i in range(11):
        cube("Shop divider continuous oak slat",.20+i*.102,ydiv,ztop/2,.047,.085,ztop-.10,oak,.004)
    assert 8.75-1.32<ydiv<8.75 and 1.30+.03<1.35
    # Furniture option stays within the slat screen footprint, open on both sides.
    group=zone_books
    for xx in (.15,1.27):
        cube("Open zoning bookcase slender steel end",xx,ydiv,.84,.035,.32,1.68,edge,.004)
    for zz in (.10,.49,.90,1.30,1.68):
        cube("Open double-sided zoning oak shelf",.71,ydiv,zz,1.16,.31,.035,oak,.008)
    for j in range(6):
        cube("Zoning shelf books",.29+j*.09,ydiv,.62,.055,.18,.20,colors[j%len(colors)],.003)
    for j in range(3):
        cube("Zoning shelf book stack",.92,ydiv,1.34+j*.027,.24,.18,.022,colors[j],.004)
    group=zone_green
    cube("Green zoning low oak planter box",.71,ydiv,.29,1.16,.32,.52,oak,.02)
    cube("Green zoning planter liner",.71,ydiv,.56,1.08,.27,.025,earth,.003)
    for xx in (.18,1.24):
        cube("Green zoning slim black end leg",xx,ydiv,.13,.035,.30,.23,edge,.004)
    group=privacy
    for x in (1.45,2.18):
        cube("Reading privacy steel post",x,12.78,.76,.035,.065,1.50,edge,.004)
    for i in range(7):
        cube("Reading privacy oak slat",1.51+i*.10,12.78,.77,.042,.065,1.42,oak,.004)
    for z in (.06,1.48):
        cube("Reading privacy slim frame",1.815,12.78,z,.77,.07,.035,edge,.004)
    assert 2.18+.04<3.0
    group=high_station
    high_wall(5.43,1.48,1.72,-1)
    cube("High station narrow oak backsplash",5.71,1.48,1.155,.035,1.72,.09,oak,.006)
    # A quiet secondary coffee point, not stools forced at service counter.
    for yy in (.96,1.48,2.00):
        cube("High counter warm leather placemat",5.39,yy,1.116,.27,.31,.006,leather,.002)
    assert 5.43-.77-.05>4.5 and 1.48+.52+.20<3.18-.62-.22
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
    cyl("Mobile cognac youth pouf",.52,.46,.20,.21,.38,leather)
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
    # Stone-like tile only at the compact service backsplash; no floor replacement.
    group=coffee
    for j in range(6):
        for k in range(2):
            cube("Honed stone accent backsplash tile",5.715,by-.79+j*.31,1.06+k*.15,.021,.304,.144,stone,.002)
    group=decor
    # Portal lower protective dado, upper brick, and right-wall washable band.
    # No invented brickwork: retain the real plastered portal wall as a cream finish.
    cube("Reversible cream portal finish",-.365,4.025,1.96,.018,5.20,1.42,claywall,0)
    cube("Portal child-resistant dado",-.35,4.025,.62,.034,5.20,1.24,sage,0)
    cube("Portal dado top trim",-.32,4.025,1.24,.055,5.20,.045,oak)
    cube("Opposite wall washable dado",5.708,4.25,.62,.034,8.35,1.24,panel,0)
    cube("Opposite wall dado trim",5.68,4.25,1.24,.045,8.35,.04,oak)
    group=finishes
    # Integrated gallery field and real absorptive backing, not standalone panels.
    for y0,y1 in ((.48,2.12),(4.25,5.51)):
        yc=(y0+y1)/2; width=y1-y0
        cube("Continuous acoustic felt wing",5.66,yc,1.92,.036,width,1.70,felt,.003)
        for k in range(int(width/.055)):
            yy=y0+.027+k*.055
            cube("Fine rhythmic oak acoustic slat",5.625,yy,1.92,.032,.030,1.70,oak,.002)
    cube("Gallery warm inset field",5.665,3.185,1.92,.035,2.13,1.70,gallery_bg,.003)
    for zz in (1.08,2.77):
        cube("Story wall continuous oak datum rail",5.607,2.995,zz,.07,5.06,.046,oak,.004)
    for yy in (.48,2.12,4.25,5.51):
        cube("Story wall slim vertical oak border",5.607,yy,1.925,.07,.035,1.69,oak,.004)
    def archive_frame(y,z,w,h,number,wood=False):
        cube("Archive picture frame",5.62,y,z,.055,w,h,oak if wood else edge,.006)
        cube("Archive placeholder mat",5.587,y,z,.012,w-.06,h-.06,linen,.002)
        cube("Neutral archive image placeholder",5.577,y,z+.035,.008,w-.14,h-.18,panel,.001)
        label("Archive placeholder caption","ARCHIVE / "+str(number),5.568,y,z-.045,.040,edge,-math.pi/2)
    group=history
    for i,(y,z,w,h) in enumerate(((2.49,1.70,.52,.67),(3.16,1.57,.66,.39),(3.15,2.14,.65,.52),(3.86,1.76,.53,.73),(2.52,2.33,.44,.28)),1):
        archive_frame(y,z,w,h,i,i%2==0)
    label("History gallery title","HISTOIRE DE LA PAROISSE",5.638,3.185,2.59,.082,linen,-math.pi/2)
    for y in (2.49,3.86):
        cube("Gallery aged brass picture light bar",5.50,y,2.47,.07,.34,.028,bronze,.003)
        rod("Gallery picture light bracket",(5.65,y,2.51),(5.50,y,2.47),.009,bronze)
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
    rr=ramp.color_ramp;rr.elements[0].position=.16;rr.elements[0].color=(*linear_hex("654026"),1)
    rr.elements[1].position=.84;rr.elements[1].color=(*linear_hex("D0A575"),1)
    rr.elements.new(.42).color=(*linear_hex("92633C"),1)
    rr.elements.new(.60).color=(*linear_hex("B48253"),1)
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
    grain.inputs["Strength"].default_value=.15
    # A single lighting vocabulary: amber lanterns on portal, black pendants opposite.
    def pointlight(name,x,y,z,power,color):
        l=bpy.data.lights.new(name,"POINT");l.energy=power;l.color=color;l.shadow_soft_size=.16
        o=bpy.data.objects.new(name,l);group.objects.link(o);o.location=(x,y,z)
    for y in (2.62,3.76,4.90,5.70):
        x=-.12
        cube("Lantern wall plate",-.30,y,2.02,.04,.16,.20,edge)
        rod("Lantern diagonal forged bracket",(-.29,y,1.98),(x,y,2.12),.012,edge)
        rod("Lantern support",(-.29,y,2.13),(x,y,2.13),.016,edge)
        cube("Amber lantern glass",x,y,1.95,.13,.14,.23,amber,.007)
        for xx in (x-.078,x+.078):
            for yy in (y-.084,y+.084):
                rod("Lantern black frame",(xx,yy,1.81),(xx,yy,2.10),.011,edge)
        cube("Lantern top",x,y,2.105,.18,.19,.045,edge)
        cube("Lantern base",x,y,1.795,.18,.19,.045,edge)
        bpy.ops.mesh.primitive_cone_add(vertices=4,radius1=.142,radius2=.035,depth=.12,location=(x,y,2.18),rotation=(0,0,math.pi/4))
        ob=bpy.context.object;ob.name="French lantern peaked roof";move(ob);ob.data.materials.append(edge)
        cyl("Lantern finial",x,y,2.26,.025,.055,bronze)
        cyl("Lantern lower finial",x,y,1.745,.022,.065,bronze)
        pointlight("Warm wall lantern",.08,y,1.95,43,(1,.79,.60))
    def pendant(x,y,z=2.30,ceiling=2.89):
        rod("Pendant cord",(x,y,ceiling),(x,y,z+.10),.008,edge)
        bpy.ops.mesh.primitive_cone_add(vertices=32,radius1=.20,radius2=.075,depth=.17,location=(x,y,z))
        ob=bpy.context.object;ob.name="Graphite pendant shade";ob.data.materials.append(edge);move(ob)
        cyl("Warm diffuser",x,y,z-.087,.16,.018,amber)
        pointlight("Warm pendant light",x,y,z-.14,65,(1,.86,.70))
    # Three curved black wall arms, coordinated with the existing portal lanterns.
    for y in (2.31,3.73,5.15):
        curve=bpy.data.curves.new("Curved French cafe light arm","CURVE");curve.dimensions="3D";curve.bevel_depth=.012;curve.bevel_resolution=4
        sp=curve.splines.new("BEZIER");sp.bezier_points.add(3)
        for bp,co in zip(sp.bezier_points,((-.29,y,2.28),(.02,y,2.51),(.65,y,2.52),(1.04,y,2.30))):
            bp.co=co;bp.handle_left_type="AUTO";bp.handle_right_type="AUTO"
        ob=bpy.data.objects.new("Black curved portal table lamp",curve);group.objects.link(ob);ob.data.materials.append(edge)
        cube("Portal lamp small wall mount",-.30,y,2.28,.045,.11,.14,edge,.008)
        bpy.ops.mesh.primitive_cone_add(vertices=40,radius1=.20,radius2=.075,depth=.17,location=(1.04,y,2.23))
        ob=bpy.context.object;ob.name="Portal black spun metal shade";move(ob);ob.data.materials.append(edge)
        cyl("Portal shade warm opal inset",1.04,y,2.145,.16,.012,led)
        pointlight("Portal table intimate light",1.04,y,2.08,32,(1,.82,.65))
    for y in (3.18,4.88): pendant(4.79,y)
    for y in (1.05,1.91): pendant(5.19,y,2.24)
    pendant(bx,by)
    for y in (by-.55,by+.55):
        pointlight("Backbar task light",backx-bf*.36,y,1.78,38,(1,.86,.72))
    # Black surface tracks with small cylindrical spot heads.
    for x in (2.12,3.28):
        cube("Black ceiling track",x,4.38,2.86,.035,6.25,.04,edge,.003)
        for y in (1.55,3.50,5.45,7.05):
            cyl("Track spot housing",x,y,2.78,.047,.125,edge)
            cyl("Track spot diffuser",x,y,2.715,.038,.010,amber)
            l=bpy.data.lights.new("Track warm spotlight","SPOT");l.energy=29;l.color=(1,.87,.74)
            l.spot_size=math.radians(65);l.spot_blend=.65
            o=bpy.data.objects.new("Track warm spotlight",l);group.objects.link(o);o.location=(x,y,2.70)
    def aim_spot(name,loc,target,power,angle=48):
        l=bpy.data.lights.new(name,"SPOT");l.energy=power;l.color=(1,.85,.67)
        l.spot_size=math.radians(angle);l.spot_blend=.78
        o=bpy.data.objects.new(name,l);group.objects.link(o);o.location=loc
        o.rotation_euler=(Vector(target)-o.location).to_track_quat("-Z","Y").to_euler()
    for y in (1.30,3.18,4.88):
        aim_spot("Layered grazing light on history wall",(4.93,y,2.72),(5.66,y,1.80),55)
    for y in (2.49,3.86):
        aim_spot("Local archive picture light",(5.45,y,2.44),(5.57,y,1.80),12,66)
    for y in (2.31,3.73,5.15):
        aim_spot("Banquette pool of warm light",(1.13,y,2.73),(.15,y,.85),45,64)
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
    for yy in (by-.60,by,by+.60):
        pointlight("Backbar concealed shelf glow",backx-.22,yy,1.35,12,(1,.80,.58))
    # LED profiles are actual modeled light sources, with low-power area emitters
    # directed at shelves for predictable illumination in Cycles.
    group=accents
    def strip(name,x,y,z,length,power,angle=0):
        cube(name+" recessed dark channel",x,y,z,.030,length,.020,edge,.002)
        cube(name+" opal diffuser",x,y,z-.012,.019,length-.025,.005,led,.001)
        l=bpy.data.lights.new(name+" area","AREA");l.shape="RECTANGLE";l.size=.025;l.size_y=length-.035
        l.energy=power;l.color=(1,.82,.65)
        o=bpy.data.objects.new(name+" area",l);group.objects.link(o);o.location=(x,y,z-.021)
        o.rotation_euler.y=angle
    for z in (.84,1.24,1.64,2.015):
        strip("Glazed shop shelf warm LED",.40,9.38,z-.032,1.00,7)
    for z in (.76,1.08,1.43):
        strip("Lending library shelf warm LED",.35,11.26,z-.026,.67,5)
    strip("Shop open niche under shelf",.33,10.43,1.19,.64,5)
    strip("Display case internal LED",1.52,9.82,.953,1.03,4)
    for z in (1.43,1.82):
        strip("Backbar concealed shelf LED",5.25,by,z-.032,bl-.15,10)
    strip("Bar toe-kick low glow",bx-.34,by,.125,bl-.14,4)
    strip("Banquette shadow-line LED",.33,3.73,.27,4.10,7)
    strip("History wall hidden upper wash",5.57,2.995,2.765,4.90,14,-.24)
    # Stair accent follows the furniture line; no invented structural beam.
    strip("Under-stair cabinet crown",.40,9.38,2.105,1.00,7)
    group=decor
    # Bar sign already attached to guest face.
    group=plants
    def foliage(name,start,end,width,material):
        a=Vector(start);b=Vector(end);d=b-a
        side=Vector((-d.y,d.x,0))
        if side.length<1e-5:side=Vector((1,0,0))
        side.normalize()
        verts=[];faces=[]
        for i in range(7):
            t=i/6;mid=a+d*t+Vector((0,0,.07*math.sin(math.pi*t)))
            w=width*(.03+.97*math.sin(math.pi*t)**.75)
            for k in (-1,0,1):
                verts.append(tuple(mid+side*w*k+Vector((0,0,-.17*w*abs(k)))))
        for i in range(6):
            for k in range(2):
                j=i*3+k;faces.append((j,j+1,j+4,j+3))
        mesh=bpy.data.meshes.new(name+" curved leaf mesh");mesh.from_pydata(verts,[],faces);mesh.update()
        ob=bpy.data.objects.new(name+" leaf",mesh);group.objects.link(ob);ob.data.materials.append(material)
        for p in mesh.polygons:p.use_smooth=True
        mod=ob.modifiers.new("Leaf thickness","SOLIDIFY");mod.thickness=.0008
    def plant(name,x,y,z,scale=1,clay=terra,potted=True,narrow=1):
        r=.16*scale;h=.28*scale if potted else .015
        if potted:
            bpy.ops.mesh.primitive_cone_add(vertices=32,radius1=r*.74,radius2=r,depth=h,location=(x,y,z+h/2))
            ob=bpy.context.object;ob.name=name+" ceramic pot";ob.data.materials.append(clay);move(ob)
            for p in ob.data.polygons:p.use_smooth=len(p.vertices)==4
            cyl(name+" soil",x,y,z+h-.012*scale,r*.92,.015*scale,earth)
        for i in range(18):
            ang=i*2.39996;reach=rng.uniform(.13,.35)*scale*narrow
            start=Vector((x,y,z+h))
            end=start+Vector((math.cos(ang)*reach,math.sin(ang)*reach,rng.uniform(.25,.68)*scale))
            rod(name+" stem",start,end,.0045*scale,leaf1)
            tip=end+Vector((math.cos(ang)*.18*narrow,math.sin(ang)*.18*narrow,.045))*scale
            foliage(name,end,tip,rng.uniform(.045,.09)*scale,leaf1 if i%2 else leaf2)
    plant("Tall hall sculptural foliage",5.08,9.90,0,1.55,planter,narrow=.75)
    plant("Portal end soft foliage",.19,6.76,0,.55,terra,narrow=.75)
    plant("Coffee small artificial plant",backx,by+.65,.95,.27,linen)
    plant("Library low cabinet foliage",.23,12.10,.63,.45,terra)
    plant("Quiet archive wall foliage",5.31,5.74,0,.75,planter,narrow=.70)
    plant("Shop edge foliage",.29,7.63,0,.78,planter,narrow=.65)
    plant("Reading shelf small plant",.19,11.58,1.45,.23,terra,narrow=.70)
    # Short trailing strands on the low cabinet, away from book access.
    for j in range(4):
        x=.39+j*.015;y=12.25+j*.035
        for k in range(5):
            z=.65-k*.048
            a=(x+.02*math.sin(k),y,z);b=(x+.065,y+.025*(-1)**k,z-.06)
            foliage("Library trailing vine",a,b,.027,leaf1 if k%2 else leaf2)
    # Zoning alternatives rendered independently. Planter foliage narrows
    # toward the circulation side rather than claiming an acoustic partition.
    group=zone_green
    for xx in (.28,.71,1.11):
        plant("Green divider upright foliage",xx,ydiv,.56,.95,planter,False,.55)
    group=zone_books
    plant("Open bookshelf small greenery",.39,ydiv,1.70,.30,terra,narrow=.65)
    group=plants
    # Soft youth-side foliage remains at the portal edge, no corridor furniture.
    group=decor
    def cup(x,y,z):
        cyl("Coffee cup",x,y,z+.045,.045,.075,warm)
        cyl("Coffee saucer",x,y,z+.008,.075,.012,warm)
        cyl("Coffee surface",x,y,z+.084,.038,.003,work)
    for x,y in ((1.06,3.73),(4.79,3.18),(4.79,4.88)):
        cup(x+.10,y+.08,.778)
    cup(5.42,1.38,1.113)
    cup(bx,by-.14,1.0)
    for y in (3.73,5.15):
        cube("Cafe folded napkin",1.00,y-.10,.78,.13,.17,.009,linen,.002)
    group=coffee
    cube("Backbar framed menu placeholder",5.41,by+.03,2.15,.035,.88,.36,edge,.004)
    cube("Backbar menu warm face",5.385,by+.03,2.15,.014,.79,.28,gallery_bg,.003)
    label("Backbar menu title","CAFÉ  /  THÉ",5.372,by+.03,2.15,.085,linen,-math.pi/2)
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
    divider=extra_camera("V7 full-height shop divider",(3.02,6.60,1.66),(.75,8.62,1.39),22)
    reading=extra_camera("V5 reading",(3.72,12.36,1.53),(1.1,11.76,1.04),28)
    activity=extra_camera("V5 events",(4.85,9.00,1.72),(3.4,12.5,1.4),25)
    closebar=extra_camera("V5 bar detail",(2.85,by-1.6,1.65),(bx,by,1.23),27)
    youthcam=extra_camera("V6 youth near low screen",(3.80,3.47,1.60),(1.65,.80,1.15),24)
    historycam=extra_camera("V7 composed story wall",(1.75,3.25,1.65),(5.63,3.10,1.70),20)
    highcam=extra_camera("V8 high social counter",(3.46,.32,1.62),(5.30,1.48,1.15),25)
    privacycam=extra_camera("V7 reading privacy from church",(4.70,13.50,1.65),(1.80,11.91,1.10),25)
    optional=[r2,r3,r4,h4,youth,events,history_alt,privacy,high_displaced,zone_books,zone_green]
    def show_collection(c,visible):
        c.hide_render=not visible;c.hide_viewport=not visible
    for c in optional:show_collection(c,False)
    s["stage2_variant"]=v
    s["interior_revision"]="V8 Variant A atmospheric upgrade"
    s["stage2_status"]="Preliminary. 16 long risers is unverified hypothesis, not for construction."
    s.view_settings.exposure=-.32
    base_lights=[o for o in bpy.data.collections["Lights"].objects if o.type=="LIGHT"]
    for light in base_lights:
        light.data.energy*=.40 if "Low" in light.name else .48
        light.data.color=(1,.91,.80)
    # The distro Blender previously lacked OpenImageDenoiser. Use CPU without it.
    s.cycles.samples=48;s.cycles.use_denoising=False;s.cycles.device="CPU"
    s.cycles.use_adaptive_sampling=True
    s.cycles.adaptive_threshold=.027
    s.render.resolution_x=1200;s.render.resolution_y=900;s.render.resolution_percentage=95
    out=args.output.resolve();out.parent.mkdir(parents=True,exist_ok=True)
    s.camera=entry
    if args.smoke_only:
        s.cycles.samples=4;s.render.resolution_percentage=25
        s.render.filepath=str(out.parent/"smoke.png")
        bpy.ops.render.render(write_still=True)
        return
    bpy.ops.wm.save_as_mainfile(filepath=str(out))
    if args.scene_only:return
    errors=[]
    try:
        opts=dict(filepath=str(out.with_suffix(".glb")),export_format="GLB",export_cameras=False,export_lights=False,export_apply=True)
        props=bpy.ops.export_scene.gltf.get_rna_type().properties.keys()
        if "use_visible" in props: opts["use_visible"]=True
        bpy.ops.export_scene.gltf(**opts)
    except Exception as exc:errors.append("GLB: "+str(exc))
    energies={o.name:o.data.energy for o in base_lights}
    track_lights=[o for o in decor.objects if o.type=="LIGHT" and o.name.startswith("Track warm spotlight")]
    track_energies={o.name:o.data.energy for o in track_lights}
    def render(cam,name,is_plan=False,evening=False):
        for o in bpy.data.collections["Ceilings"].objects:o.hide_render=is_plan
        for o in bpy.data.collections["Upper wall"].objects:o.hide_render=is_plan
        for o in finishes.objects:
            if "ceiling joint" in o.name.lower():o.hide_render=is_plan
        for o in base_lights:o.data.energy=energies[o.name]*(.10 if evening else 1)
        for o in track_lights:o.data.energy=track_energies[o.name]*(.25 if evening else 1)
        s.view_settings.exposure=-.45 if evening else -.32
        s.render.resolution_x=1000 if is_plan else 1200
        s.render.resolution_y=1400 if is_plan else 900
        s.camera=cam;s.render.filepath=str(out.parent/(name+".png"))
        try:bpy.ops.render.render(write_still=True)
        except Exception as exc:errors.append(name+": "+str(exc))
    for cam,name in ((entry,"view-01"),(reverse,"view-02"),(portal,"view-03"),(historycam,"view-04"),(closebar,"view-05"),(shopcam,"view-06"),(reading,"view-07"),(highcam,"view-08")):
        render(cam,name)
    show_collection(youth_displaced,False)
    show_collection(youth,True);screen.hide_render=False;screen.hide_set(False)
    render(youthcam,"view-09")
    screen.hide_render=True;screen.hide_set(True);show_collection(youth,False);show_collection(youth_displaced,True)
    render(entry,"view-10",evening=True)
    render(plan,"view-11",is_plan=True)
    if args.local_views:
        render(divider,"local-01-shop-open")
        show_collection(r4,True);render(divider,"local-02-shop-full-height");show_collection(r4,False)
        show_collection(zone_books,True);render(divider,"local-03-shop-bookshelf");show_collection(zone_books,False)
        show_collection(zone_green,True);render(divider,"local-04-shop-greenery");show_collection(zone_green,False)
    if errors:raise RuntimeError("; ".join(errors))

if __name__=="__main__":main()
