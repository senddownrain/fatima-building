"""V0.4 provisional hall, shared parametric architecture and A/B furniture.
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
wall=mat('Warm milk','E7E1D6');white=mat('Ceiling','F4F0E8');oak=mat('Oak sealed matte','967451',wood=True);chairmat=mat('Existing chair - provisional medium brown wood','967451',wood=True)
dark=mat('Graphite matte paint / track','303332');felt=mat('Absorber - schematic','393833');stone=mat('Pale limestone tile','DED3BE');brick=mat('Dusty terracotta brick','B58C77');brick2=mat('Muted light brick','C09B87');joint=mat('Warm grey joints','B7AEA0');potmat=mat('Neutral ceramic','D8D0BE');floor=mat('Existing tile - assumed color','BBB4A8');grout=mat('Grout','918A7C');glass=mat('Window pale blue schematic','BFD4D8',.22);green=mat('Olive foliage','69765E');green2=mat('Dark foliage','40583A');cream=mat('Art paper','E5D9C3');rad=mat('Radiator','E9E9E4');lightmat=mat('Opal','FFF0CC')
bs=lightmat.node_tree.nodes.get('Principled BSDF')
if 'Emission Color' in bs.inputs:bs.inputs['Emission Color'].default_value=(1,.88,.72,1);bs.inputs['Emission Strength'].default_value=.8
def box(name,x,y,z,dx,dy,dz,m,bev=0,rot=0):
    if min(dx,dy,dz)<=0:return
    bpy.ops.mesh.primitive_cube_add(size=1,location=(x,y,z));o=bpy.context.object;o.name=name;o.dimensions=(dx,dy,dz);bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.rotation_euler.z=rot;o.data.materials.append(m)
    if bev:
        b=o.modifiers.new('Soft edges','BEVEL');b.width=min(bev,min(dx,dy,dz)/3);b.segments=2
    return o
def cyl(name,x,y,z,r,h,m):
    bpy.ops.mesh.primitive_cylinder_add(vertices=24,radius=r,depth=h,location=(x,y,z));o=bpy.context.object;o.name=name;o.data.materials.append(m);return o
def area(name,loc,target,power,size,color=(1,.91,.80)):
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
    # End-wall protection, interrupted at entrance and window radiator.
    for yy,segments in [(.035,[(0,(W-ENTRY)/2),((W+ENTRY)/2,W)]),(L-.035,[(0,(W-WIN)/2),((W+WIN)/2,W)])]:
        for x0,x1 in segments:
            box('End wall washable timber', (x0+x1)/2,yy,.575,x1-x0,.045,1.15,oak)
            for i in range(int((x1-x0)/.115)):
                box('End wall panel joint',x0+.07+i*.115,yy+(.024 if yy<1 else -.024),.56,.004,.005,1.10,chairmat)
            box('End wall impact rail',(x0+x1)/2,yy,1.15,x1-x0,.075,.055,oak,.006)
    # P1 separate facade and inner reveals, one shallow mineral finish per scheme.
    for x in [.255,W-.275]:box('P1 inner reveal',x,P+D/2,clear/2,.025,D,clear,oak)
    box('P1 timber soffit',W/2,P+D/2,clear-.015,W-.52,D,.03,oak)
    def mineral_face(name,x0,x1,z0,z1,yy):
        # Staggered shallow courses clipped to each actual facade surface.
        tilew,tileh=(.47,.19) if a.variant=='A' else (.235,.078)
        box(name+' joint base',(x0+x1)/2,yy,(z0+z1)/2,x1-x0,.010,z1-z0,joint)
        for row in range(math.ceil((z1-z0)/tileh)):
            zb=z0+row*tileh;zt=min(zb+tileh,z1)
            start=x0-(tilew/2 if row%2 else 0)
            for col in range(math.ceil((x1-start)/tilew)):
                xl=max(x0,start+col*tilew);xr=min(x1,start+(col+1)*tilew)
                if xr-xl<.012 or zt-zb<.012:continue
                m=stone if a.variant=='A' else (brick2 if (row+col*3)%7==0 else brick)
                box(name+' thin tile',(xl+xr)/2,yy+(.006 if yy>P or yy<1 else -.006),(zb+zt)/2,xr-xl-.006,.012,zt-zb-.006,m,.001)
    for yy,top in [(P-.014,H),(P+D+.014,HH)]:
        for x0,x1 in [(0,.25),(W-.27,W)]:
            mineral_face('P1 jamb face',x0,x1,0,clear,yy)
        mineral_face('P1 continuous header',0,W,clear,top,yy)
    # Repeat the same mineral material at W4, not on acoustic walls.
    mineral_face('Entry mineral accent',.35,1.35,1.19,2.38,.018)
    # Acoustic panels with explicit slat gaps and dark substrate above protection.
    for x,ys in [(.055,[.95,2.90,7.85]),(W-.055,[1.15,4.90,7.85])]:
        face=1 if x<1 else -1
        for yc in ys:
            box('Acoustic absorber backing',x,yc,1.94,.035,.92,1.24,felt)
            for k in range(13):box('Oak acoustic slat',x+face*.029,yc-.42+k*.07,1.94,.032,.038,1.24,oak,.002)
    # Paired gallery modules at accessible adult/child height.
    frame=chairmat if a.variant=='A' else dark
    for x,ys in [(W-.07,[.42,1.96,4.05,5.65,7.05]),(.07,[1.70,3.65,7.02])]:
        face=1 if x<1 else -1
        for yc in ys:
            box('Gallery editable frame',x,yc,1.62,.055,.46,.58,frame,.007)
            box('Replaceable neutral portrait placeholder',x+face*.031,yc,1.62,.008,.38,.50,cream)
            box('Portrait placeholder muted matte mount',x+face*.037,yc,1.64,.008,.24,.31,wall)
            box('Replaceable child question card (no text)',x+face*.031,yc,1.26,.012,.34,.11,cream,.003)
    # Family board beyond the kitchen door swing, accessible when tables are shifted.
    box('Family board wood frame',.075,5.30,1.54,.065,.88,.66,frame,.008)
    box('Family board quiet olive surface',.112,5.30,1.54,.012,.80,.58,green)
    for y,z,w,h in [(5.08,1.68,.22,.20),(5.47,1.69,.24,.18),(5.26,1.42,.25,.16)]:
        box('Replaceable family drawing paper',.123,y,z,.008,w,h,cream,.002)
    box('Low closed children materials cabinet',.21,5.30,.38,.38,.80,.74,oak,.012)
    for y in [5.10,5.50]:
        box('Closed cabinet door',.411,y,.39,.025,.36,.63,oak,.006)
        box('Recessed-look handle',.427,y,.56,.018,.12,.024,dark,.004)
    # Clean field over window; title remains a single neutral editable panel on W2.
    box('Hall title placeholder - final language pending',W-.056,3.72,2.48,.025,.94,.13,cream,.003)
    # existing wood ladder-back chairs: straight legs, lower stretchers, flat seat.
    chair_assets=[]; table_assets=[]; prototype=[]
    def chair(cx,cy,angle):
        from mathutils import Matrix
        transform=Matrix.Translation((cx,cy,0)) @ Matrix.Rotation(angle,4,'Z')
        if prototype:
            group=[]
            for source,local in prototype:
                o=source.copy();o.data=source.data;bpy.context.collection.objects.link(o);o.matrix_world=transform @ local;group.append(o)
            chair_assets.append((group,transform));return
        group=[]
        def part(n,x,y,z,dx,dy,dz,m=chairmat):
            o=box(n,cx+x*math.cos(angle)-y*math.sin(angle),cy+x*math.sin(angle)+y*math.cos(angle),z,dx,dy,dz,m,.008,angle);group.append(o);return o
        part('Chair flat wood seat',0,0,.455,.44,.43,.045)
        for x in [-.185,.185]:
            for y in [-.175,.175]:
                part('Chair straight solid wood leg',x,y,.22,.052,.052,.44)
            part('Chair back upright',x,.18,.69,.045,.045,.48)
            part('Chair side stretcher',x,0,.18,.035,.37,.036)
        for z in [.65,.76]:part('Chair ladder back rung',0,.18,z,.39,.035,.055)
        part('Chair broad top rail',0,.18,.88,.43,.045,.095)
        part('Chair rear stretcher',0,.175,.18,.38,.035,.036)
        part('Chair front stretcher',0,-.175,.18,.38,.035,.036)
        bpy.context.view_layer.update()
        prototype.extend((o,transform.inverted() @ o.matrix_world.copy()) for o in group)
        chair_assets.append((group,transform))
    def table(cx,cy,dx,dy):
        group=[box('Modular oak tabletop',cx,cy,.735,dx,dy,.045,oak,.012)]
        for sign in [-1,1]:
            group.append(box('Solid wood apron',cx,cy+sign*(dy/2-.08),.67,dx-.12,.04,.08,oak,.004))
        for sx in [-1,1]:
            for sy in [-1,1]:
                group.append(box('Graphite painted wooden table leg',cx+sx*(dx/2-.09),cy+sy*(dy/2-.09),.35,.065,.065,.70,dark,.004))
        table_assets.append(group)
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
        cyl('Plant pot',x,y,.19,.15,.38,potmat)
        for k in range(9):
            ang=k*2.4; bpy.ops.mesh.primitive_uv_sphere_add(segments=12,ring_count=6,radius=1,location=(x+.12*math.cos(ang),y+.12*math.sin(ang),.46+.045*k))
            o=bpy.context.object;o.name='Foliage';o.scale=(.08,.12,.19);o.rotation_euler=(.3,.5,ang);o.data.materials.append(green if k%2 else green2)
    if a.variant=='B':
        # Limited acoustic ceiling field; pendants attach to real ceiling, not a faux beam.
        for xc in [.82,4.48]:
            box('High zone acoustic ceiling backing',xc,8.0,HH-.025,.65,1.65,.035,felt)
            for k in range(9):
                box('Ceiling oak acoustic slat',xc-.28+k*.07,8.0,HH-.06,.04,1.65,.035,oak,.003)
# Lighting, five existing positions below P1, three high zone pendants.
lights=[]
for x in [0.70,1.68,2.65,3.62,4.60]:
    cyl('P1 recessed diffuser',x,P+D/2,clear-.035,.045,.022,lightmat)
    lights.append(area('P1 warm downlight',(x,P+D/2,clear-.06),(x,P+D/2,0),35,.16))
for x in [1.75,2.65,3.55]:
    cyl('Pendant suspension',x,7.93,(HH+2.55)/2,.012,HH-2.55,dark)
    cyl('Pendant shade',x,7.93,2.49,.14,.12,dark);cyl('Pendant diffuser',x,7.93,2.42,.12,.025,lightmat)
    lights.append(area('Pendant warm light',(x,7.93,2.40),(x,7.93,.75),90,.25))
for x in [1.35,3.95]:
    box('Black longitudinal ceiling track',x,P/2,H-.025,.055,P-.45,.045,dark,.003)
    for y in [.65,2.20,3.80,5.45]:
        cyl('Graphite track spotlight',x,y,H-.10,.055,.115,dark)
        cyl('Track anti-glare diffuser',x,y,H-.162,.042,.016,lightmat)
        lights.append(area('General warm white',(x,y,H-.18),(x,y,.80),110,.30,(1,.96,.89)))
if a.variant!='N':
    for yc in [1.96,4.05,5.65]:
        lights.append(area('Gallery accent',(W-.55,yc,2.48),(W-.05,yc,1.57),18,.15,(1,.94,.86)))
day=area('Window daylight',(W/2,L-.18,1.85),(W/2,3.5,1.2),850,2.0,(.90,.95,1))
s=bpy.context.scene
s.render.engine='CYCLES';s.cycles.samples=24;s.cycles.use_denoising=False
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
else:modes=[('C1','day'),('C1','evening'),('C2','day'),('C3','day'),('C4','evening'),('C5','day')]
s.camera=cams['C1'];bpy.ops.wm.save_as_mainfile(filepath=str(out/'model.blend'))
for n,mode in modes:
    s.camera=cams[n];day.data.energy=850 if mode=='day' else 10
    s.world.color=(.20,.20,.20) if mode=='day' else (.04,.04,.04)
    s.render.filepath=str(out/(n+'-'+mode+'.png'));bpy.ops.render.render(write_still=True)
if a.variant=='A':
    # Dedicated furniture close-up in the actual room.
    s.camera=camera('Furniture close-up',(2.42,.50,1.42),(1.05,1.04,.58),43)
    s.render.filepath=str(out/'chair-table-detail.png');bpy.ops.render.render(write_still=True)
    # Child activity scene: five modules temporarily removed; storage location not known.
    from mathutils import Matrix
    for group in table_assets[:5]:
        for o in group:o.hide_render=True
    for i,(group,old) in enumerate(chair_assets[:20]):
        if i>=12:
            for o in group:o.hide_render=True
            continue
        angle=math.radians(-70+140*i/11)
        # Broad semicircle facing W1 family board; away from the kitchen swing.
        x=1.55+1.50*math.cos(angle);y=5.20+1.35*math.sin(angle)
        heading=math.atan2(-(x-.35),y-5.30)
        new=Matrix.Translation((x,y,0)) @ Matrix.Rotation(heading,4,'Z')
        for o in group:o.matrix_world=new @ old.inverted() @ o.matrix_world
    bpy.context.view_layer.update()
    s.camera=camera('Children activity view',(4.75,2.65,1.70),(.35,5.30,1.32),25)
    s.render.filepath=str(out/'child-activity.png');bpy.ops.render.render(write_still=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(out/'child-activity.blend'))
(out/'parameters.json').write_text(json.dumps(dict(width=W,length=L,portal_start=P,portal_depth=D,low_height_assumed=H,high_height_assumed=HH,portal_clear_height_assumed=clear,kitchen_door_y_assumed=DOOR_Y,window_sill_assumed=SILL,nominal_seats=30 if a.variant!='N' else 0,verified_capacity=False,reference_photos_verified=False,version='0.4',concept=a.variant,child_activity_seats=12 if a.variant=='A' else None),indent=2))
