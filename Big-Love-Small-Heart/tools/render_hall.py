"""V0.3 provisional hall, shared parametric architecture and A/B furniture.
No source-photo verification; no building or occupancy approval."""
import bpy, math, sys, json, argparse
from pathlib import Path
from mathutils import Vector
p=argparse.ArgumentParser()
p.add_argument('--variant',choices=['A','B','N'],required=True)
p.add_argument('--output',type=Path,required=True)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:]); out=a.output; out.mkdir(parents=True,exist_ok=True)
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
W,L,P,D,H,HH=5.30,9.25,6.12,.58,2.65,3.40
DOOR_Y=4.42; DOOR_W=.90; ENTRY=1.50; WIN=2.10; SILL=.90
# All heights, kitchen door offset, window and radiator elevations are hypotheses.
def mat(name,h,rough=.65,wood=False):
    m=bpy.data.materials.new(name);m.use_nodes=True
    c=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    c=[v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in c]
    m.diffuse_color=(*c,1);n=m.node_tree.nodes; l=m.node_tree.links; bs=n.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=(*c,1);bs.inputs['Roughness'].default_value=rough
    if wood:
        tex=n.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=4;tex.inputs['Detail'].default_value=3
        coord=n.new('ShaderNodeTexCoord');mapping=n.new('ShaderNodeVectorMath');mapping.operation='MULTIPLY';mapping.inputs[1].default_value=(12,12,.5)
        l.new(coord.outputs['Generated'],mapping.inputs[0]);l.new(mapping.outputs[0],tex.inputs['Vector'])
        ramp=n.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].color=(*[x*.65 for x in c],1);ramp.color_ramp.elements[1].color=(*[min(1,x*1.25) for x in c],1)
        l.new(tex.outputs['Fac'],ramp.inputs[0]);l.new(ramp.outputs[0],bs.inputs['Base Color'])
    return m
wall=mat('Warm milk','E9E1D2');white=mat('Ceiling','F3EEE3');oak=mat('Oak sealed matte','B48A60',wood=True);chairmat=mat('Existing chair - provisional warm wood','95653E',wood=True)
dark=mat('Graphite steel','30312E');felt=mat('Absorber - schematic','393833');stone=mat('Warm limestone tile','CBBBA3');floor=mat('Existing tile - assumed color','BBB4A8');grout=mat('Grout','918A7C');glass=mat('Window pale blue schematic','BFD4D8',.22);green=mat('Olive foliage','687C4D');green2=mat('Dark foliage','40583A');cream=mat('Art paper','E5D9C3');rad=mat('Radiator','E9E9E4');lightmat=mat('Opal','FFF0CC')
bs=lightmat.node_tree.nodes.get('Principled BSDF')
if 'Emission Color' in bs.inputs:bs.inputs['Emission Color'].default_value=(1,.76,.45,1);bs.inputs['Emission Strength'].default_value=.8
def box(name,x,y,z,dx,dy,dz,m,bev=0,rot=0):
    if min(dx,dy,dz)<=0:return
    bpy.ops.mesh.primitive_cube_add(size=1,location=(x,y,z));o=bpy.context.object;o.name=name;o.dimensions=(dx,dy,dz);bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.rotation_euler.z=rot;o.data.materials.append(m)
    if bev:
        b=o.modifiers.new('Soft edges','BEVEL');b.width=min(bev,min(dx,dy,dz)/3);b.segments=2
    return o
def cyl(name,x,y,z,r,h,m):
    bpy.ops.mesh.primitive_cylinder_add(vertices=24,radius=r,depth=h,location=(x,y,z));o=bpy.context.object;o.name=name;o.data.materials.append(m);return o
def area(name,loc,target,power,size,color=(1,.85,.67)):
    d=bpy.data.lights.new(name,'AREA');d.energy=power;d.shape='DISK';d.size=size;d.color=color;o=bpy.data.objects.new(name,d);bpy.context.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();return o
def wallseg(x,y0,y1,h,m=wall):
    box('Long wall',x,(y0+y1)/2,h/2,.16,y1-y0,h,m)
# Floor with a restrained tile grid, no level changes
box('Existing floor slab',W/2,L/2,-.08,W+.20,L+.20,.16,grout)
for i in range(math.ceil(W/.60)):
    for j in range(math.ceil(L/.60)):
        dx=min(.60,W-i*.60);dy=min(.60,L-j*.60)
        box('Existing tile',i*.60+dx/2,j*.60+dy/2,.006,dx-.008,dy-.008,.012,floor)
# Main entrance opening with transom, kitchen door on W1. Opening sizes are provisional.
for y0,y1,h in [(0,DOOR_Y-DOOR_W/2,H),(DOOR_Y+DOOR_W/2,P,H),(P,L,HH)]:wallseg(-.08,y0,y1,h)
box('Kitchen lintel',-.08,DOOR_Y,(H+2.10)/2,.16,DOOR_W,H-2.10,wall)
wallseg(W+.08,0,P,H);wallseg(W+.08,P,L,HH)
for x0,x1 in [(0,(W-ENTRY)/2),((W+ENTRY)/2,W)]:
    box('Entrance wall',(x0+x1)/2,-.08,H/2,x1-x0,.16,H,wall)
box('Entrance lintel',W/2,-.08,(H+2.35)/2,ENTRY,.16,H-2.35,wall)
for x0,x1 in [(0,(W-WIN)/2),((W+WIN)/2,W)]:
    box('Window wall',(x0+x1)/2,L+.08,HH/2,x1-x0,.16,HH,wall)
box('Window sill wall',W/2,L+.08,SILL/2,WIN,.16,SILL,wall)
box('Window head wall',W/2,L+.08,(2.50+HH)/2,WIN,.16,HH-2.50,wall)
box('Window glazing schematic',W/2,L+.04,(SILL+2.50)/2,WIN,.025,2.50-SILL,glass)
for x in [W/2-WIN/2+.03,W/2,W/2+WIN/2-.03]:box('Window mullion',x,L-.01,1.70,.055,.10,1.60,white)
for z in [SILL,2.50]:box('Window frame',W/2,L-.01,z,WIN,.10,.055,white)
# Doors: closed schematic leafs, glass panels and transom
for x in [W/2-ENTRY/4,W/2+ENTRY/4]:
    box('Entrance door leaf',x,-.025,1.02,ENTRY/2-.025,.055,2.04,oak)
    box('Entrance door glass',x,.01,1.35,ENTRY/2-.17,.018,1.08,glass)
box('Entrance transom',W/2,-.015,2.19,ENTRY-.06,.06,.24,glass)
box('Kitchen glazed leaf',.008,DOOR_Y,1.05,.055,DOOR_W-.025,2.10,oak)
box('Kitchen glass panel',.04,DOOR_Y,1.46,.018,DOOR_W-.16,.95,glass)
# Rectangular thick portal, no arch. Assumed underside 2.35.
clear=2.35
box('Low ceiling',W/2,P/2,H+.07,W,P,.14,white)
box('High ceiling',W/2,(P+L)/2,HH+.07,W,L-P,.14,white)
for x,dx in [(.125,.25),(W-.135,.27)]:box('P1 jamb',x,P+D/2,clear/2,dx,D,clear,wall)
box('P1 beam',W/2,P+D/2,(clear+HH)/2,W,D,HH-clear,wall)
def radiator(x,y,w,angle):
    for i in range(round(w/.075)):
        off=(i-(round(w/.075)-1)/2)*.075
        box('Radiator fin',x+off*math.cos(angle),y+off*math.sin(angle),.47,.062,.105,.60,rad,.008,angle)
radiator(W/2,L-.12,1.65,0);radiator(W-.10,2.70,1.0,math.pi/2)
# Existing crucifix represented schematically (position not measured).
box('Crucifix upright',W-.055,3.70,2.00,.04,.075,.60,chairmat)
box('Crucifix horizontal',W-.055,3.70,2.09,.04,.36,.065,chairmat)
if a.variant!='N':
    # Wall protection, segmented around door and radiator.
    for x,segments in [(.035,[(0,DOOR_Y-.48),(DOOR_Y+.48,P),(P+D,L)]),(W-.035,[(0,2.10),(3.30,P),(P+D,L)])]:
        for y0,y1 in segments:
            box('Washable lower oak panels',x,(y0+y1)/2,.575,.045,y1-y0,1.15,oak)
            for i in range(int((y1-y0)/.115)):
                box('Vertical panel joint',x+( .024 if x<1 else -.024),y0+.07+i*.115,.56,.005,.004,1.10,chairmat)
            box('Top impact rail',x,(y0+y1)/2,1.15,.075,y1-y0,.055,oak,.006)
    # P1 separate facade and inner reveals, shallow mineral cladding on B only
    for x in [.255,W-.275]:box('P1 inner reveal',x,P+D/2,clear/2,.025,D,clear,oak)
    box('P1 timber soffit',W/2,P+D/2,clear-.015,W-.52,D,.03,oak)
    for yy in [P-.013,P+D+.013]:
        if a.variant=='B':
            for x,dx in [(.125,.25),(W-.135,.27)]:
                box('Thin limestone facade',x,yy,clear/2,dx,.022,clear,stone)
            for i in range(12):
                dx=W/12; box('Limestone header tile',(i+.5)*dx,yy,(clear+HH)/2,dx-.006,.022,HH-clear-.008,stone)
        else:
            box('Light facade header',W/2,yy,(clear+HH)/2,W,.022,HH-clear,wall)
    # Acoustic panels with explicit slat gaps and dark substrate above protection.
    for x,ys in [(.055,[.95,2.90,7.85]),(W-.055,[1.15,4.90,7.85])]:
        face=1 if x<1 else -1
        for yc in ys:
            box('Acoustic absorber backing',x,yc,1.94,.035,.92,1.24,felt)
            for k in range(13):box('Oak acoustic slat',x+face*.029,yc-.42+k*.07,1.94,.032,.038,1.24,oak,.002)
    # Gallery placeholders, no claimed portraits or fabricated inscriptions
    for x,ys in [(W-.07,[.42,1.95,4.05,5.65,7.05]),(.07,[1.70,3.65,7.02])]:
        face=1 if x<1 else -1
        for yc in ys:
            box('Gallery frame placeholder',x,yc,1.94,.055,.46,.60,chairmat,.007)
            box('Artwork neutral placeholder',x+face*.031,yc,1.94,.008,.38,.52,cream)
    # existing wood ladder-back chairs: straight legs, lower stretchers, flat seat.
    def chair(cx,cy,angle):
        def part(n,x,y,z,dx,dy,dz,m=chairmat):
            return box(n,cx+x*math.cos(angle)-y*math.sin(angle),cy+x*math.sin(angle)+y*math.cos(angle),z,dx,dy,dz,m,.008,angle)
        part('Chair flat wood seat',0,0,.455,.44,.43,.045)
        for x in [-.185,.185]:
            for y in [-.175,.175]:
                part('Chair straight leg',x,y,.22,.043,.043,.44)
            part('Chair back upright',x,.18,.69,.045,.045,.48)
            part('Chair side stretcher',x,0,.18,.035,.37,.036)
        for z in [.66,.77,.88]:part('Chair ladder back rung',0,.18,z,.39,.035,.058)
        part('Chair rear stretcher',0,.175,.18,.38,.035,.036)
    def table(cx,cy,dx,dy):
        box('Modular oak tabletop',cx,cy,.735,dx,dy,.045,oak,.012)
        for sx in [-1,1]:
            for sy in [-1,1]:
                box('Table graphite leg',cx+sx*(dx/2-.09),cy+sy*(dy/2-.09),.35,.055,.055,.70,dark,.004)
    centers=[(1.05,1.04),(4.25,1.04),(1.05,3.04),(4.25,3.04),(4.25,5.04)]
    for x,y in centers:
        table(x,y,.8,.8)
        for dx,dy,angle in [(0,.68,0),(0,-.68,math.pi),(.68,0,-math.pi/2),(-.68,0,math.pi/2)]:chair(x+dx,y+dy,angle)
    table(W/2,7.93,2.50,.85)
    for x in [1.73,2.34,2.96,3.57]:
        chair(x,7.93+.70,0);chair(x,7.93-.70,math.pi)
    chair(1.12,7.93,math.pi/2);chair(4.18,7.93,-math.pi/2)
    # Small corner plant accents, clear of openings/radiators.
    for x,y in [( .30,5.77),(4.94,8.87)]:
        cyl('Plant pot',x,y,.19,.15,.38,stone)
        for k in range(9):
            ang=k*2.4; bpy.ops.mesh.primitive_uv_sphere_add(segments=12,ring_count=6,radius=1,location=(x+.12*math.cos(ang),y+.12*math.sin(ang),.46+.045*k))
            o=bpy.context.object;o.name='Foliage';o.scale=(.08,.12,.19);o.rotation_euler=(.3,.5,ang);o.data.materials.append(green if k%2 else green2)
# Lighting, five existing positions below P1, three high zone pendants.
lights=[]
for x in [0.70,1.68,2.65,3.62,4.60]:
    cyl('P1 recessed diffuser',x,P+D/2,clear-.035,.045,.022,lightmat)
    lights.append(area('P1 warm downlight',(x,P+D/2,clear-.06),(x,P+D/2,0),35,.16))
for x in [1.75,2.65,3.55]:
    cyl('Pendant suspension',x,7.93,2.92,.012,.80,dark)
    cyl('Pendant shade',x,7.93,2.49,.14,.12,dark);cyl('Pendant diffuser',x,7.93,2.42,.12,.025,lightmat)
    lights.append(area('Pendant warm light',(x,7.93,2.40),(x,7.93,.75),90,.25))
for y in [1.0,3.15,5.25]:
    for x in [1.35,3.95]:
        cyl('Ceiling compact light',x,y,H-.04,.13,.06,lightmat)
        lights.append(area('General warm white',(x,y,H-.085),(x,y,0),150,.55,(1,.91,.80)))
day=area('Window daylight',(W/2,L-.18,1.85),(W/2,3.5,1.2),650,2.0,(.80,.90,1))
s=bpy.context.scene
s.render.engine='CYCLES';s.cycles.samples=20;s.cycles.use_denoising=False
s.render.resolution_x=1100;s.render.resolution_y=740;s.render.resolution_percentage=100
s.world.color=(.20,.20,.20)
try:s.view_settings.view_transform='AgX'
except TypeError:pass
def camera(name,loc,target,lens=26):
    d=bpy.data.cameras.new(name);o=bpy.data.objects.new(name,d);bpy.context.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();d.lens=lens;d.clip_start=.05;return o
cams={
'C1':camera('C1 entrance to window',(2.65,.18,1.65),(2.65,6.65,1.45),25),
'C2':camera('C2 window to entrance',(2.65,9.08,1.67),(2.65,3.0,1.40),25),
'C3':camera('C3 gallery',(0.55,2.05,1.65),(5.15,4.05,1.72),26),
'C4':camera('C4 portal depth',(1.1,4.8,1.65),(3.05,6.50,1.82),26),
'C5':camera('C5 high zone',(1.0,6.27,1.70),(3.05,8.60,1.35),25)}
if a.variant=='N':
    modes=[('C1','day'),('C2','day')]
else:modes=[('C1','day'),('C1','evening'),('C2','day'),('C2','evening'),('C3','day'),('C4','evening'),('C5','day')]
s.camera=cams['C1'];bpy.ops.wm.save_as_mainfile(filepath=str(out/'model.blend'))
for n,mode in modes:
    s.camera=cams[n];day.data.energy=650 if mode=='day' else 12
    s.world.color=(.20,.20,.20) if mode=='day' else (.04,.04,.04)
    s.render.filepath=str(out/(n+'-'+mode+'.png'));bpy.ops.render.render(write_still=True)
(out/'parameters.json').write_text(json.dumps(dict(width=W,length=L,portal_start=P,portal_depth=D,low_height_assumed=H,high_height_assumed=HH,portal_clear_height_assumed=clear,kitchen_door_y_assumed=DOOR_Y,window_sill_assumed=SILL,nominal_seats=30 if a.variant!='N' else 0,verified_capacity=False,reference_photos_verified=False),indent=2))
