"""Interior V4: D/E/F over unchanged Architecture V3.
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
    parser.add_argument("--variant",choices=("D","E","F"),required=True)
    parser.add_argument("--output",type=Path,required=True)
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
    plants=collection("Plants and natural details")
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
    edge=mat("Rounded graphite steel",linear_hex("353633"),.44,.55)
    work=mat("Washable stone-look compact laminate",(.25,.23,.20))
    seat=mat("Textured contract upholstery",linear_hex({"D":"405342","E":"737F55","F":"737F55"}[v]),.78)
    linen=mat("Cream linen accent",linear_hex("E7DDC9"),.83)
    terra=mat("Muted terracotta ceramic",linear_hex("AA6953"),.77)
    leaf1=mat("Deep foliage",linear_hex("405342"),.60)
    leaf2=mat("Olive foliage",linear_hex("737F55"),.62)
    earth=mat("Potting substrate",(.065,.045,.025),.96)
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
    warm=mat("Cream washable finish",linear_hex("E7DDC9"))
    brass=mat("Brushed brass",(.55,.32,.10),.35,.72)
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
    # E only: shallow open shelf along left wall, outside the portal.
    group=zoning
    if v=="E":
        for yy in (7.02,7.88):
            for xx in (.07,.39):
                rod("Open shelf slim upright",(xx,yy,.04),(xx,yy,1.52),.014,edge)
        for z in (.12,.59,1.03,1.49):
            cube("Open oak shelf",.23,7.45,z,.34,.90,.034,oak,.009)
        for yy in (7.12,7.34,7.56):
            cube("Shelf books",.23,yy,.69,.19,.11,.17,book,.005)
    group=shop
    for z in (.62,1.10,1.47):
        cube("Additional under-stair wall shelf",.20,10.26,z,.36,.40,.035,oak,.008)
    for yy in (10.15,10.34):
        cube("Devotional book on additional shelf",.19,yy,1.19,.18,.12,.15,blue,.005)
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
    backbar(5.43,6.78,1.95,-1);bar(3.92,6.78,1.95,1,True)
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
    length={"D":4.42,"E":3.92,"F":4.18}[v]
    sy=3.73
    assert sy-length/2>=1.40 and sy+length/2<5.98
    bench(.10,sy,length,1)
    for y in (2.31,3.73,5.15):sofa_table(1.06,y,1)
    opposite={"D":(1.48,3.18,4.88),"E":(1.48,3.18,4.88),"F":(1.50,3.18,4.86)}[v]
    for y in opposite:table(4.79,y,"square" if v=="F" else "round")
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
    if v=="D":
        lounge_chair(3.15,10.98,math.pi)
        lounge_chair(3.15,12.58,0)
        cyl("Low lounge table",3.15,11.78,.47,.29,.045,oak)
        cyl("Lounge pedestal",3.15,11.78,.24,.055,.44,edge)
        cyl("Lounge pedestal base",3.15,11.78,.025,.21,.045,edge)
    elif v=="E":
        communal()
    # Mobile standing tables in F are an event option only, not in daily layout.
    # Nominal furniture zone checks, not measured egress.
    assert 4.79-.36-(1.06+.61+.25)>2.0
    assert 5.73-(4.42+.25)>=1.0
    assert 5.43-.295-(3.92+.38)>.80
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
    cube("Reversible portal brick finish panel",-.365,4.025,1.96,.018,5.20,1.42,brick,0)
    cube("Portal child-resistant dado",-.35,4.025,.62,.034,5.20,1.24,sage,0)
    cube("Portal dado top trim",-.32,4.025,1.24,.055,5.20,.045,oak)
    cube("Opposite wall washable dado",5.708,4.25,.62,.034,8.35,1.24,panel,0)
    cube("Opposite wall dado trim",5.68,4.25,1.24,.045,8.35,.04,oak)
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
    ramp=nodes.new("ShaderNodeValToRGB");ramp.color_ramp.elements[0].color=(*linear_hex("986B48"),1);ramp.color_ramp.elements[1].color=(*linear_hex("BA8C65"),1)
    links.new(noise.outputs["Fac"],ramp.inputs[0]);links.new(ramp.outputs[0],nodes.get("Principled BSDF").inputs["Base Color"])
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
        pointlight("Warm wall lantern",.08,y,1.95,50,(1,.81,.62))
    def pendant(x,y,z=2.30,ceiling=2.89):
        rod("Pendant cord",(x,y,ceiling),(x,y,z+.10),.008,edge)
        bpy.ops.mesh.primitive_cone_add(vertices=32,radius1=.20,radius2=.075,depth=.17,location=(x,y,z))
        ob=bpy.context.object;ob.name="Graphite pendant shade";ob.data.materials.append(edge);move(ob)
        cyl("Warm diffuser",x,y,z-.087,.16,.018,amber)
        pointlight("Warm pendant light",x,y,z-.14,65,(1,.86,.70))
    for y in opposite: pendant(4.79,y)
    pendant(3.92,6.78)
    for y in (6.20,7.30):
        pointlight("Backbar task light",5.04,y,1.78,26,(1,.86,.72))
    pointlight("Shop display task light",1.77,9.82,1.62,42,(1,.86,.72))
    pointlight("Shop cabinet light",.78,9.40,1.80,28,(1,.86,.72))
    for y,z in ((10.85,4.40),(11.75,4.85),(12.65,4.55)):
        pendant(3.45,y,z,8.94)
    label("Coffee counter small sign","CAFÉ",3.542,6.78,.59,.14,warm,-math.pi/2)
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
    plant("Hall floor plant",2.05,12.60,0,1.40,linen)
    plant("Portal end plant",.19,6.85,0,.58,terra)
    plant("Coffee small plant",5.42,7.46,.95,.32,linen)
    if v=="E":
        plant("Shelf foliage",.23,7.66,1.51,.40,linen)
        plant("Shelf lower foliage",.23,7.14,.61,.34,terra)
        plant("Hall secondary plant",1.92,11.75,0,.75,terra)
    group=decor
    def cup(x,y,z):
        cyl("Coffee cup",x,y,z+.045,.045,.075,warm)
        cyl("Coffee saucer",x,y,z+.008,.075,.012,warm)
        cyl("Coffee surface",x,y,z+.084,.038,.003,work)
    for x,y in ((1.06,2.31),(4.79,3.18),(3.92,6.55)):
        cup(x+.10,y+.08,.778 if x!=3.92 else 1.0)
    if v=="E":cup(3.70,11.18,.78)
    elif v=="D":cup(3.15,11.78,.495)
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
    entry=extra_camera("V4 01 Entry from church",(5.48,13.40,1.65),(2.65,7.2,1.85),24)
    reverse=extra_camera("V4 02 Reverse",(3.04,.60,1.62),(2.95,9.65,1.70),23)
    portal=extra_camera("V4 03 Portal",(4.65,6.10,1.65),(.08,3.75,1.37),25)
    opposite_cam=extra_camera("V4 04 Opposite wall",(1.96,6.00,1.62),(4.85,3.35,1.38),24)
    hall=extra_camera("V4 05 Tall hall and stair",(4.40,8.05,1.67),(2.22,12.35,3.00),23)
    shopcam=extra_camera("V4 06 Shop",(3.47,11.20,1.62),(.80,9.57,1.13),29)
    barcam=extra_camera("V4 07 Coffee",(2.75,5.43,1.62),(4.62,6.79,1.25),28)
    views=[entry,reverse,portal,opposite_cam,hall,shopcam,barcam,entry,plan]
    s["stage2_variant"]=v
    s["interior_revision"]="V4 - coherent warm French loft"
    s["stage2_status"]="Schematic. Not for construction, procurement or fire-safety assessment."
    s.view_settings.exposure=-.25
    base_lights=[o for o in bpy.data.collections["Lights"].objects if o.type=="LIGHT"]
    for light in base_lights:
        light.data.energy*=.80
        light.data.color=(1,.95,.88)
    s.cycles.samples=24;s.cycles.use_denoising=False;s.cycles.device="CPU"
    s.render.resolution_x=1200;s.render.resolution_y=900;s.render.resolution_percentage=85
    out=args.output.resolve();out.parent.mkdir(parents=True,exist_ok=True)
    s.camera=entry
    bpy.ops.wm.save_as_mainfile(filepath=str(out))
    errors=[]
    try:
        opts=dict(filepath=str(out.with_suffix(".glb")),export_format="GLB",export_cameras=False,export_lights=False,export_apply=True)
        props=bpy.ops.export_scene.gltf.get_rna_type().properties.keys()
        if "use_visible" in props: opts["use_visible"]=True
        bpy.ops.export_scene.gltf(**opts)
    except Exception as exc:errors.append("GLB: "+str(exc))
    energies={o.name:o.data.energy for o in base_lights}
    for i,cam in enumerate(views):
        for o in bpy.data.collections["Ceilings"].objects:o.hide_render=i==8
        for o in bpy.data.collections["Upper wall"].objects:o.hide_render=i==8
        for o in base_lights:o.data.energy=energies[o.name]*(.22 if i==7 else 1)
        s.view_settings.exposure=-.10 if i==7 else -.25
        s.render.resolution_x=1000 if i==8 else 1200
        s.render.resolution_y=1400 if i==8 else 900
        s.camera=cam;s.render.filepath=str(out.parent/f"view-{i+1:02d}.png")
        try:bpy.ops.render.render(write_still=True)
        except Exception as exc:errors.append(f"view-{i+1:02d}: {exc}")
    if errors:raise RuntimeError("; ".join(errors))

if __name__=="__main__":main()
