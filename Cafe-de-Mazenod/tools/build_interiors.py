"""Stage 2: three sketch layouts of one parish cafe, over the V3 .blend.
Not for construction, procurement or fire-safety assessment.
"""
import argparse
import math
import sys
from pathlib import Path
import bpy
from mathutils import Vector, Matrix

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--variant",choices=("A","B","C"),required=True)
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
    group=seating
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
    oak=mat("Oak look - sealed HPL",(.36,.19,.085))
    edge=mat("Rounded graphite steel",(.045,.048,.045),.45,.65)
    work=mat("Washable stone-look compact laminate",(.25,.23,.20))
    seat=mat("Wipe-clean contract upholstery",{"A":(.20,.25,.135),"B":(.31,.16,.085),"C":(.21,.25,.19)}[v],.62)
    sage=mat("Washable Provence sage wall protection",(.30,.36,.25),.65)
    panel=mat("Washable warm greige wall protection",(.52,.43,.32),.62)
    amber=mat("Amber lantern diffuser",(.92,.56,.19),.30)
    ap=amber.node_tree.nodes.get("Principled BSDF")
    ap.inputs["Emission Color"].default_value=(1,.54,.16,1)
    ap.inputs["Emission Strength"].default_value=1.6
    warm=mat("Cream washable finish",(.78,.70,.57))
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
            b.width=min(bevel,min(dx,dy,dz)*.24);b.segments=2
            n=ob.modifiers.new("Weighted normals","WEIGHTED_NORMAL")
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
    # Open, non-loadbearing metal divider at the low/high transition.
    # Leave the entire east approach open; no floor threshold in the passage.
    group=zoning
    x0,x1,y=0.08,2.24,8.48
    for x in (x0,x1):
        cube("Divider anchored end post",x,y,1.04,.045,.045,2.08,edge)
    for z in (.08,2.05):
        cube("Divider horizontal frame",(x0+x1)/2,y,z,x1-x0,.035,.035,edge)
    for i in range(1,20):
        x=x0+(x1-x0)*i/20
        cube("Divider vertical slim steel",x,y,1.065,.016,.026,1.93,edge,.003)
    # No horizontal climbable grid in the child-accessible middle zone.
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
    # A: long portal lounge; service counter on opposite wall near hall.
    # B: coffee peninsula at the far end of portal; more cafe tables.
    # C: compact opposite-wall L-bar, opening toward the low hall.
    if v=="A":
        backbar(5.43,6.63,2.05,-1);bar(3.92,6.63,2.05,1)
    elif v=="B":
        backbar(.00,6.98,1.18,1);bar(1.24,6.90,2.42,1,False,-math.pi/2)
    else:
        backbar(5.43,6.78,1.95,-1);bar(3.92,6.78,1.95,1,True)
    # Movable round/square tables and wipe-clean bentwood-inspired chairs.
    group=seating
    def chair(x,y,angle):
        def pos(a,b,z):
            return (x+a*math.cos(angle)-b*math.sin(angle),y+a*math.sin(angle)+b*math.cos(angle),z)
        ob=cube("Chair molded washable seat",x,y,.46,.39,.39,.045,seat,.035);ob.rotation_euler.z=angle
        for a in (-.15,.15):
            for b in (-.15,.15):
                rod("Chair leg",pos(a,b,.44),pos(a*1.14,b*1.14,.02),.018,edge)
            rod("Chair back upright",pos(a,.15,.42),pos(a,.18,.83),.018,edge)
        ob=cube("Chair curved-style back",*pos(0,.18,.77),.36,.045,.15,oak,.025);ob.rotation_euler.z=angle
    def table(x,y,style="round",two=True):
        if style=="round":cyl("Round cafe tabletop",x,y,.75,.36,.045,oak)
        else:cube("Square cafe tabletop",x,y,.75,.70,.70,.045,oak,.035)
        cyl("Cafe pedestal",x,y,.38,.045,.70,edge)
        cyl("Cafe base",x,y,.035,.24,.055,edge)
        chair(x,y-.62,math.pi);chair(x,y+.62,0)
    def bench(x,y,length,face=-1):
        cube("Cleanable sofa plinth",x,y,.20,.63,length,.36,oak)
        cube("Sofa wipe-clean cushion",x,y,.43,.67,length-.07,.14,seat,.045)
        cube("Sofa washable upholstered back",x-face*.29,y,.77,.13,length,.65,seat,.045)
        for yy in (y-length/2+.09,y+length/2-.09):
            cube("Sofa rounded arm",x,yy,.63,.61,.15,.25,seat,.045)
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
    if v=="A":
        bench(.10,3.83,4.00,1)
        for y in (2.40,3.83,5.25):sofa_table(1.14,y,1)
        for y in (1.48,3.18,4.88):table(4.79,y)
        high_table(4.72,10.48)
        high_table(3.48,11.70,False)
    elif v=="B":
        bench(.12,3.53,3.10,1)
        for y in (2.78,4.25):sofa_table(1.17,y,1)
        for y in (1.35,2.94,4.52,6.10):table(4.77,y,"square")
        table(2.87,1.48)
        high_wall(5.42,10.48,1.65,-1)
        high_table(3.62,11.83,False)
    else:
        bench(.10,3.86,3.94,1)
        for y in (2.38,3.86,5.30):sofa_table(1.15,y,1)
        for y in (1.52,3.22,4.78):table(4.80,y)
        high_wall(5.42,9.63,1.10,-1)
        high_table(2.89,6.95,False)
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
    cube("Reversible portal brick finish panel",-.365,4.025,1.96,.018,5.20,1.42,brick,0)
    cube("Portal child-resistant dado",-.35,4.025,.62,.034,5.20,1.24,sage,0)
    cube("Portal dado top trim",-.32,4.025,1.24,.055,5.20,.045,oak)
    cube("Opposite wall washable dado",5.708,4.25,.62,.034,8.35,1.24,panel,0)
    cube("Opposite wall dado trim",5.68,4.25,1.24,.045,8.35,.04,oak)
    sy=3.83 if v=="A" else (3.53 if v=="B" else 3.86)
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
    ramp=nodes.new("ShaderNodeValToRGB");ramp.color_ramp.elements[0].color=(.19,.085,.033,1);ramp.color_ramp.elements[1].color=(.43,.245,.11,1)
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
        pointlight("Amber wall lantern",.08,y,1.95,32,(1,.69,.38))
    def pendant(x,y,z=2.30):
        rod("Pendant cord",(x,y,2.89),(x,y,z+.10),.008,edge)
        bpy.ops.mesh.primitive_cone_add(vertices=32,radius1=.20,radius2=.075,depth=.17,location=(x,y,z))
        ob=bpy.context.object;ob.name="Graphite pendant shade";ob.data.materials.append(edge);move(ob)
        cyl("Warm diffuser",x,y,z-.087,.16,.018,amber)
        pointlight("Warm pendant light",x,y,z-.14,45,(1,.80,.56))
    for y in ((1.48,3.18,4.88) if v=="A" else ((1.35,2.94,4.52,6.10) if v=="B" else (1.52,3.22,4.78))):
        pendant(4.78,y)
    for x,y in ([(3.92,6.63)] if v=="A" else ([(1.24,6.90)] if v=="B" else [(3.92,6.78)])):
        pendant(x,y)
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
    def extra_camera(name,location,target):
        c=bpy.data.cameras.new(name);c.lens=21
        ob=bpy.data.objects.new(name,c);bpy.data.collections["Cameras"].objects.link(ob)
        ob.location=location;ob.rotation_euler=(Vector(target)-ob.location).to_track_quat("-Z","Y").to_euler()
        return ob
    cameras.extend([extra_camera("07 Portal and coffee", (4.78,7.8,1.66),(.45,3.65,1.45)),extra_camera("08 Seating and opposite wall",(1.0,7.85,1.62),(4.35,3.45,1.35))])
    film_cam=extra_camera("09 Cinema screen deployed",(2.75,6.95,1.62),(1.82,.15,1.82)) if v=="C" else None
    s["stage2_variant"]=v
    s["interior_revision"]="V3 - French loft / Provence parish cafe"
    s["stage2_status"]="Furniture locations and dimensions schematic; not for procurement."
    s.view_settings.exposure=-.9
    for light in bpy.data.collections["Lights"].objects:
        if light.type=="LIGHT":
            light.data.energy*=.82
            light.data.color=(1,.92,.82)
    s.cycles.samples=16;s.cycles.use_denoising=False;s.cycles.device="CPU"
    s.render.resolution_x=1000;s.render.resolution_y=1000;s.render.resolution_percentage=85
    out=args.output.resolve();out.parent.mkdir(parents=True,exist_ok=True)
    s.camera=cameras[2]
    bpy.ops.wm.save_as_mainfile(filepath=str(out))
    errors=[]
    try:
        bpy.ops.export_scene.gltf(filepath=str(out.with_suffix(".glb")),export_format="GLB",export_cameras=False,export_lights=False,export_apply=True,export_visible=True)
    except Exception as exc:errors.append("GLB: "+str(exc))
    # Same six V3 views plus two identical cafe detail cameras.
    cut_names=("Low right","Low end","Corridor right","Hall right before door","Hall right after door","Door lintel","Door jamb","Door header","Door leaf","ASSUMED opposite wall")
    for i,cam in enumerate(cameras):
        for o in bpy.data.collections["Ceilings"].objects:o.hide_render=i<2
        for o in bpy.data.collections["Upper wall"].objects:o.hide_render=i==0
        for o in s.objects:
            if o.name.startswith(cut_names):o.hide_render=i==1
        s.camera=cam;s.render.filepath=str(out.parent/f"view-{i+1:02d}.png")
        try:bpy.ops.render.render(write_still=True)
        except Exception as exc:errors.append(f"view-{i+1:02d}: {exc}")
    if film_cam:
        screen.hide_set(False);screen.hide_render=False
        s.camera=film_cam;s.render.filepath=str(out.parent/"view-09-cinema.png")
        try:bpy.ops.render.render(write_still=True)
        except Exception as exc:errors.append("cinema: "+str(exc))
        screen.hide_render=True;screen.hide_set(True)
    if errors:raise RuntimeError("; ".join(errors))

if __name__=="__main__":main()
