"""V0.5: visual refinement of V0.4, preserving provisional room geometry.
Source archive reviewed visually; not a measured construction model."""
import bpy, math, sys, json, argparse
from pathlib import Path
from mathutils import Vector
p=argparse.ArgumentParser()
p.add_argument('--variant',choices=['A','B'],required=True)
p.add_argument('--output',type=Path,required=True)
p.add_argument('--preview',action='store_true')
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
        bump=n.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.14;bump.inputs['Distance'].default_value=.018;l.new(tex.outputs['Fac'],bump.inputs['Height']);l.new(bump.outputs['Normal'],bs.inputs['Normal'])
    return m
wall=mat('Warm mineral plaster','D1C6B4',.82);white=mat('Warm chalk ceiling','E9E3D8',.8);oak=mat('Sealed medium walnut oak','806044',.5,wood=True);chairmat=mat('Existing chair medium brown stained timber','74553C',.55,wood=True)
dark=mat('Graphite matte paint / track','303332');felt=mat('Absorber - schematic','393833');stone=mat('Pale warm limestone tile','C9B89D',.84);brick=mat('Dusty terracotta brick','98705C',.85);brick2=mat('Muted lighter brick','B38F77',.85);joint=mat('Warm grey joints','A3998A');potmat=mat('Neutral ceramic','D8D0BE');floor=mat('Existing diagonal grey beige tile','A29C90',.54);grout=mat('Grout','77736B');glass=mat('Glazing blue grey','647985',.32);green=mat('Olive foliage','69765E');green2=mat('Dark foliage','40583A');cream=mat('Art paper','E5D9C3');rad=mat('Radiator','E9E9E4');lightmat=mat('Opal','FFF0CC')
bs=lightmat.node_tree.nodes.get('Principled BSDF')
if 'Emission Color' in bs.inputs:bs.inputs['Emission Color'].default_value=(1,.88,.72,1);bs.inputs['Emission Strength'].default_value=.8
def mineral_texture(m,scale,dist):
    n=m.node_tree.nodes;l=m.node_tree.links;bs=n.get('Principled BSDF')
    c=tuple(bs.inputs['Base Color'].default_value)
    tex=n.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=scale;tex.inputs['Detail'].default_value=4
    pos=n.new('ShaderNodeTexCoord');l.new(pos.outputs['Object'],tex.inputs['Vector'])
    ramp=n.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color=tuple(v*.77 for v in c[:3])+(1,)
    ramp.color_ramp.elements[1].color=tuple(min(1,v*1.14) for v in c[:3])+(1,)
    l.new(tex.outputs['Fac'],ramp.inputs[0]);l.new(ramp.outputs[0],bs.inputs['Base Color'])
    bump=n.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.25;bump.inputs['Distance'].default_value=dist
    l.new(tex.outputs['Fac'],bump.inputs['Height']);l.new(bump.outputs['Normal'],bs.inputs['Normal'])
for m in [wall,white,stone,brick,brick2]:mineral_texture(m,32 if m in [stone,brick,brick2] else 55,.035 if m in [stone,brick,brick2] else .009)
# World-position diagonal tile shader; grid does not alter floor height.
n=floor.node_tree.nodes;l=floor.node_tree.links;bs=n.get('Principled BSDF')
geo=n.new('ShaderNodeNewGeometry');rot=n.new('ShaderNodeVectorRotate');rot.rotation_type='AXIS_ANGLE';rot.inputs['Axis'].default_value=(0,0,1);rot.inputs['Angle'].default_value=math.pi/4
l.new(geo.outputs['Position'],rot.inputs['Vector'])
bt=n.new('ShaderNodeTexBrick');bt.offset=0;bt.inputs['Scale'].default_value=1;bt.inputs['Brick Width'].default_value=.60;bt.inputs['Row Height'].default_value=.60;bt.inputs['Mortar Size'].default_value=.004;bt.inputs['Mortar Smooth'].default_value=.002
bt.inputs['Color1'].default_value=(.28,.265,.235,1);bt.inputs['Color2'].default_value=(.38,.36,.33,1);bt.inputs['Mortar'].default_value=(.095,.09,.08,1)
l.new(rot.outputs[0],bt.inputs['Vector']);l.new(bt.outputs['Color'],bs.inputs['Base Color'])
bump=n.new('ShaderNodeBump');bump.invert=True;bump.inputs['Distance'].default_value=.009;bump.inputs['Strength'].default_value=.3;l.new(bt.outputs['Fac'],bump.inputs['Height']);l.new(bump.outputs['Normal'],bs.inputs['Normal'])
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
# Existing diagonal tile confirmed from source photos; no new flooring or level change.
box('Existing floor slab',W/2,L/2,-.08,W+.20,L+.20,.16,grout)
box('Existing diagonal grey beige tile surface',W/2,L/2,.006,W,L,.012,floor)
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
windowmat=mat('Window daylight/night background schematic','708A99',.4)
windowbs=windowmat.node_tree.nodes.get('Principled BSDF')
windowbs.inputs['Emission Color'].default_value=(.24,.35,.46,1)
windowbs.inputs['Emission Strength'].default_value=.22
box('Window glazing schematic',W/2,L+.04,(SILL+2.50)/2,WIN,.025,2.50-SILL,windowmat)
for x in [W/2-WIN/2+.03,W/2-WIN/6,W/2+WIN/6,W/2+WIN/2-.03]:box('Window mullion',x,L-.01,1.70,.055,.10,1.60,white)
for z in [SILL,2.50]:box('Window frame',W/2,L-.01,z,WIN,.10,.055,white)
# Doors: closed schematic leafs, glass panels and transom
for x in [W/2-ENTRY/4,W/2+ENTRY/4]:
    box('Entrance door leaf',x,-.025,1.02,ENTRY/2-.025,.055,2.04,oak)
    box('Entrance door glass',x,.01,1.35,ENTRY/2-.17,.018,1.08,glass)
box('Entrance transom',W/2,-.015,2.19,ENTRY-.06,.06,.24,glass)
for xx in [W/2-ENTRY/3,W/2,W/2+ENTRY/3]:box('Transom timber divider',xx,.023,2.19,.035,.038,.24,oak)
for xx in [W/2-ENTRY/4,W/2+ENTRY/4]:
    box('Entrance glazing vertical muntin',xx,.031,1.35,.035,.025,1.08,oak)
    for zz in [1.12,1.51]:box('Entrance glazing horizontal muntin',xx,.031,zz,ENTRY/2-.17,.025,.035,oak)
box('Kitchen glazed leaf',.008,DOOR_Y,1.05,.055,DOOR_W-.025,2.10,oak)
box('Kitchen glass panel',.04,DOOR_Y,1.46,.018,DOOR_W-.16,.95,glass)
box('Kitchen glazing vertical muntin',.058,DOOR_Y,1.46,.025,.035,.95,oak)
for zz in [1.20,1.48,1.77]:box('Kitchen glazing horizontal muntin',.058,DOOR_Y,zz,.025,DOOR_W-.16,.035,oak)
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
# Source 1000105368 shows a second radiator immediately past kitchen doorway.
radiator(.10,5.16,.52,math.pi/2)
# Existing crucifix represented schematically (position not measured).
box('Crucifix upright',W-.055,3.70,2.00,.04,.075,.60,chairmat)
box('Crucifix horizontal',W-.055,3.70,2.09,.04,.36,.065,chairmat)
if a.variant!='N':
    # Wall protection, segmented around door and radiator.
    for x,segments in [(.035,[(0,DOOR_Y-.48),(5.48,P),(P+D,L)]),(W-.035,[(0,2.10),(3.30,P),(P+D,L)])]:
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
        tilew,tileh=(.34,.115) if a.variant=='A' else (.215,.065)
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
    # Narrow black shadow seam and timber lining finish both portal faces.
    for yy in [P-.028,P+D+.028]:
        for xx in [.27,W-.29]:box('Portal timber edge trim',xx,yy,clear/2,.035,.028,clear,oak,.004)
        box('Portal timber header trim',W/2,yy,clear-.025,W-.54,.028,.05,oak,.004)
    # A: entry limestone echo; B: more substantial brick gallery wall, without changing architecture.
    if a.variant=='A':
        mineral_face('Entry limestone accent',.35,1.55,1.19,2.38,.018)
    else:
        y0,y1,z0,z1=4.16,5.98,1.19,2.54
        box('Brick gallery joint backing',W-.016,(y0+y1)/2,(z0+z1)/2,.022,y1-y0,z1-z0,joint)
        for row in range(math.ceil((z1-z0)/.065)):
            zb=z0+row*.065;zt=min(zb+.065,z1)
            start=y0-(.108 if row%2 else 0)
            for k in range(math.ceil((y1-start)/.215)):
                yl=max(y0,start+k*.215);yr=min(y1,start+(k+1)*.215)
                if yr-yl>.018 and zt-zb>.012:box('Gallery shallow brick',W-.033,(yl+yr)/2,(zb+zt)/2,.02,yr-yl-.006,zt-zb-.006,brick2 if (row+3*k)%8==0 else brick,.001)
    # Integrated acoustic fields above protected dado, grouped into architectural bays.
    bays=[(.055,.25,1.98),(.055,2.23,3.83),(W-.055,.25,2.08),(.055,7.05,8.52),(W-.055,7.05,8.52)]
    if a.variant=='A':bays.append((W-.055,4.14,5.97))
    else:bays.append((W-.055,3.24,4.02))
    acoustic_area=0
    for x,y0,y1 in bays:
        face=1 if x<1 else -1
        box('Integrated acoustic felt backing',x,(y0+y1)/2,1.90,.035,y1-y0,1.29,felt,.002)
        acoustic_area+=(y1-y0)*1.29
        for k in range(int((y1-y0)/.057)):
            box('Vertical timber acoustic slat',x+face*.028,y0+.025+k*.057,1.90,.035,.032,1.29,oak,.002)
    # Original stylized portrait panels generated as packed procedural artwork.
    # No identity, names, quotations or extracted AI faces.
    def portrait_material(i):
        import numpy as np
        sz=256
        yy,xx=np.mgrid[0:sz,0:sz]/(sz-1)
        rng=np.random.default_rng(77+i)
        # Restrained portrait illustration: muted painted background, oval head, hair and clothing.
        colors=[(.30,.23,.17),(.21,.26,.23),(.31,.26,.20),(.29,.22,.21),(.25,.28,.24),(.32,.27,.20),(.24,.23,.28),(.29,.25,.20)]
        img=np.empty((sz,sz,4),dtype=np.float32);img[:,:,:3]=np.array(colors[i%8]);img[:,:,3]=1
        shade=.85+.22*(1-((xx-.5)**2+(yy-.57)**2))+rng.normal(0,.018,(sz,sz))
        img[:,:,:3]*=shade[:,:,None]
        def fill(mask,c):img[mask,:3]=np.array(c)
        # Shoulders, face, neck and simple hair silhouette; abstract anonymous child/young adult.
        fill(((xx-.5)/.37)**2+((yy-.19)/.29)**2<1,(.13+.035*(i%3),.15,.12+.04*(i%2)))
        fill((abs(xx-.5)<.084)&(yy>.31)&(yy<.48),(.57,.40,.29))
        fill(((xx-.5)/.235)**2+((yy-.65)/.285)**2<1,(.105,.075,.05))
        fill(((xx-.5)/.177)**2+((yy-.625)/.226)**2<1,(.69,.49,.35))
        fill(((xx-.43)/.125)**2+((yy-.795)/.10)**2<1,(.12,.08,.05))
        for ex in [.437,.563]:fill(((xx-ex)/.020)**2+((yy-.65)/.009)**2<1,(.115,.08,.055))
        fill(((xx-.50)/.045)**2+((yy-.54)/.006)**2<1,(.35,.20,.14))
        img[:,:,:3]*=(1+rng.normal(0,.02,(sz,sz)))[:,:,None];np.clip(img,0,1,out=img)
        tex=bpy.data.images.new('Anonymous painted study %02d'%(i+1),width=sz,height=sz,alpha=True)
        tex.pixels.foreach_set(img.ravel());tex.update();tex.pack()
        m=mat('Anonymous portrait study %02d'%(i+1),'B59B80',.86)
        n=m.node_tree.nodes;l=m.node_tree.links;im=n.new('ShaderNodeTexImage');im.image=tex
        l.new(im.outputs['Color'],n.get('Principled BSDF').inputs['Base Color']);return m
    frame=dark
    def art_plane(name,x,y,z,w,h,m,face):
        # UV coordinates explicitly defined, portrait upright on either long wall.
        ys=[y-w/2,y+w/2] if face==1 else [y+w/2,y-w/2]
        mesh=bpy.data.meshes.new(name);mesh.from_pydata([(x,ys[0],z-h/2),(x,ys[1],z-h/2),(x,ys[1],z+h/2),(x,ys[0],z+h/2)],[],[(0,1,2,3)]);mesh.update()
        uv=mesh.uv_layers.new(name='Portrait UV')
        for k,co in enumerate([(0,0),(1,0),(1,1),(0,1)]):uv.data[k].uv=co
        o=bpy.data.objects.new(name,mesh);bpy.context.collection.objects.link(o);o.data.materials.append(m)
    gallery=[(.12,.77),(.12,1.52),(W-.12,.78),(W-.12,1.56),(W-.12,4.65),(W-.12,5.45),(.12,7.75),(W-.12,7.75)]
    for i,(x,yc) in enumerate(gallery):
        face=1 if x<1 else -1
        box('Gallery black timber frame',x,yc,1.83,.045,.58,.76,frame,.006)
        box('Warm paper mat',x+face*.026,yc,1.83,.009,.52,.70,cream,.001)
        art_plane('Anonymous portrait illustration',x+face*.033,yc,1.86,.42,.55,portrait_material(i),face)
        box('Replaceable child question card',x+face*.032,yc,1.32,.012,.39,.11,cream,.003)
    def wall_text(name,body,x,y,z,size,face,material=dark):
        cu=bpy.data.curves.new(name,'FONT');cu.body=body;cu.align_x='CENTER';cu.align_y='CENTER';cu.size=size;cu.extrude=.0005
        fp=Path('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf')
        if fp.exists():cu.font=bpy.data.fonts.load(str(fp))
        elif any(ord(ch)>127 for ch in body):return
        o=bpy.data.objects.new(name,cu);bpy.context.collection.objects.link(o);o.location=(x,y,z);o.rotation_euler=(math.pi/2,0,face*math.pi/2);cu.materials.append(material)
        return o
    wall_text('Editable Belarusian hall name','Вялікая любоў у маленькім сэрцы',W-.085,3.70,2.47,.070,-1)
    wall_text('Original child question','Каму сёння я магу дапамагчы?',.168,.77,1.32,.021,1)

    # Family board beyond the kitchen door swing, accessible when tables are shifted.
    box('Family board wood frame',.075,5.75,1.58,.065,.60,.66,frame,.008)
    box('Family board quiet olive surface',.112,5.75,1.58,.012,.53,.58,green)
    for y,z,w,h in [(5.64,1.73,.18,.18),(5.86,1.73,.18,.17),(5.75,1.45,.24,.16)]:
        box('Replaceable family drawing paper',.123,y,z,.008,w,h,cream,.002)
    box('Low closed children materials cabinet',.21,5.76,.38,.38,.60,.74,oak,.012)
    for y in [5.62,5.90]:
        box('Closed cabinet door',.411,y,.39,.025,.26,.63,oak,.006)
        box('Recessed-look handle',.427,y,.56,.018,.12,.024,dark,.004)
    # Clean field over window; title remains a single neutral editable panel on W2.
    # Window wall remains clean; editable title is beside the crucifix.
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
        part('Chair solid rectangular wood seat',0,0,.455,.44,.43,.045)
        def beam(n,x,y0,z0,y1,z1,w,d):
            dy=y1-y0;dz=z1-z0
            o=part(n,x,(y0+y1)/2,(z0+z1)/2,w,d,math.hypot(dy,dz))
            # local rear rake, then chair orientation; continuous rear leg/post.
            from mathutils import Matrix
            o.rotation_euler=(Matrix.Rotation(angle,3,'Z') @ Matrix.Rotation(-math.atan2(dy,dz),3,'X')).to_euler()
            return o
        for x in [-.185,.185]:
            part('Chair front solid square leg',x,-.175,.22,.055,.055,.44)
            beam('Chair continuous raked rear leg and back post',x,.175,.025,.245,.91,.053,.055)
            part('Chair low side stretcher',x,0,.17,.036,.36,.039)
        for z,y in [(.65,.224),(.755,.232)]:part('Chair narrow horizontal back slat',0,y,z,.39,.035,.055)
        part('Chair broad top back slat',0,.242,.873,.43,.045,.098)
        part('Chair low rear cross stretcher',0,.187,.17,.38,.039,.037)
        part('Chair low front cross stretcher',0,-.175,.17,.38,.039,.037)
        bpy.context.view_layer.update()
        prototype.extend((o,transform.inverted() @ o.matrix_world.copy()) for o in group)
        chair_assets.append((group,transform))
    def table(cx,cy,dx,dy):
        group=[box('Modular oak tabletop',cx,cy,.735,dx,dy,.045,oak,.012)]
        for sign in [-1,1]:
            group.append(box('Graphite painted wooden apron',cx,cy+sign*(dy/2-.08),.67,dx-.12,.04,.08,dark,.004))
            group.append(box('Graphite painted end apron',cx+sign*(dx/2-.08),cy,.67,.04,dy-.12,.08,dark,.004))
        for sx in [-1,1]:
            for sy in [-1,1]:
                group.append(box('Graphite painted wooden table leg',cx+sx*(dx/2-.09),cy+sy*(dy/2-.09),.35,.065,.065,.70,dark,.004))
        table_assets.append(group)
    centers=[(1.12,1.10),(4.15,1.10),(1.12,3.10),(4.15,3.10),(4.15,5.04)]
    for x,y in centers:
        table(x,y,.8,.8)
        for dx,dy,angle in [(0,.68,0),(0,-.68,math.pi),(.68,0,-math.pi/2),(-.68,0,math.pi/2)]:chair(x+dx,y+dy,angle)
    table(W/2,7.93,2.50,.85)
    for x in [1.73,2.34,2.96,3.57]:
        chair(x,7.93+.70,0);chair(x,7.93-.70,math.pi)
    chair(1.12,7.93,math.pi/2);chair(4.18,7.93,-math.pi/2)
    # Small corner plant accents, clear of openings/radiators.
    for x,y in [(.35,8.86),(4.94,8.87)]:
        cyl('Plant pot',x,y,.19,.15,.38,potmat)
        for k in range(9):
            ang=k*2.4; bpy.ops.mesh.primitive_uv_sphere_add(segments=12,ring_count=6,radius=1,location=(x+.12*math.cos(ang),y+.12*math.sin(ang),.46+.045*k))
            o=bpy.context.object;o.name='Foliage';o.scale=(.08,.12,.19);o.rotation_euler=(.3,.5,ang);o.data.materials.append(green if k%2 else green2)
    if a.variant=='B':
        # Limited acoustic ceiling field; pendants attach to real ceiling, not a faux beam.
        for xc in [1.03,4.27]:
            box('High zone acoustic ceiling backing',xc,8.0,HH-.025,1.05,1.75,.035,felt)
            for k in range(15):
                box('Ceiling oak acoustic slat',xc-.49+k*.07,8.0,HH-.06,.04,1.75,.035,oak,.003)
            acoustic_area+=1.05*1.75
# Directed, restrained warm lighting; all fixtures are geometry plus actual light sources.
lights=[]
def spot(name,loc,target,power,angle=.8,color=(1,.90,.76)):
    d=bpy.data.lights.new(name,'SPOT');d.energy=power;d.spot_size=angle;d.spot_blend=.5;d.color=color;d.shadow_soft_size=.06
    o=bpy.data.objects.new(name,d);bpy.context.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();return o
def shade(name,x,y,z):
    # Lathed, open-bottom black pendant with ivory underside.
    verts=[];faces=[];profile=[(.035,.13),(.10,.105),(.155,.055),(.195,-.035),(.20,-.065),(.19,-.065),(.145,.045),(.085,.095),(.03,.12)]
    for r,h in profile:
        for i in range(48):
            t=i*2*math.pi/48;verts.append((x+r*math.cos(t),y+r*math.sin(t),z+h))
    for j in range(len(profile)-1):
        for i in range(48):faces.append((j*48+i,j*48+(i+1)%48,(j+1)*48+(i+1)%48,(j+1)*48+i))
    mesh=bpy.data.meshes.new(name);mesh.from_pydata(verts,[],faces);mesh.update();o=bpy.data.objects.new(name,mesh);bpy.context.collection.objects.link(o);mesh.materials.append(dark);mesh.materials.append(cream)
    for poly in mesh.polygons:poly.use_smooth=True;poly.material_index=1 if poly.index>=5*48 else 0
for x in [.70,1.68,2.65,3.62,4.60]:
    cyl('P1 recessed dark trim',x,P+D/2,clear-.033,.052,.016,dark)
    cyl('P1 recessed opal',x,P+D/2,clear-.045,.035,.009,lightmat)
    lights.append(spot('P1 texture grazing downlight',(x,P+D/2,clear-.058),(x,P+D+.24,1.20),20,.85))
for x in [1.75,2.65,3.55]:
    cyl('Pendant black cable',x,7.93,(HH+2.52)/2,.008,HH-2.52,dark)
    shade('French black bell pendant',x,7.93,2.43)
    cyl('Pendant warm opal',x,7.93,2.38,.075,.014,lightmat)
    lights.append(area('Pendant pool',(x,7.93,2.36),(x,7.93,.75),50,.22,(1,.88,.73)))
for x in [1.35,3.95]:
    box('Black longitudinal ceiling track',x,P/2,H-.025,.055,P-.45,.045,dark,.003)
    for j,y in enumerate([.70,1.65,2.75,3.85,4.85,5.55]):
        target=((.12 if x<2 else W-.12),y,1.75) if j%2==0 else (x,y,.78)
        loc=Vector((x,y,H-.13));direction=(Vector(target)-loc).normalized()
        o=cyl('Aimable graphite track head',*loc,.048,.15,dark);o.rotation_euler=direction.to_track_quat('Z','Y').to_euler()
        end=loc+direction*.079
        o=cyl('Recessed spotlight lens',*end,.034,.009,lightmat);o.rotation_euler=direction.to_track_quat('Z','Y').to_euler()
        lights.append(spot('Gallery or table directional track',tuple(end+direction*.013),target,35 if j%2==0 else 47,.84,(1,.92,.80)))
for x,face in [(.12,1),(W-.12,-1)]:
    yy=8.28
    box('Black high zone wall sconce',x,yy,2.22,.13,.17,.21,dark,.018)
    for dz in [-1,1]:
        lights.append(spot('High zone wall graze',(x+face*.08,yy,2.22+dz*.11),(x-face*.04,yy,2.22+dz*.65),13,.95))
# Low ambient plus directional window contribution; exposure intentionally lower than V0.4.
day=area('Window daylight',(W/2,L-.18,1.85),(W/2,3.5,1.2),320,1.85,(.88,.94,1))

s=bpy.context.scene
s.render.engine='CYCLES';s.cycles.samples=32 if not a.preview else 10;s.cycles.use_denoising=False
s.render.resolution_x=1320;s.render.resolution_y=880;s.render.resolution_percentage=48 if a.preview else 100
s.view_settings.exposure=-.65
s.world.use_nodes=True
worldbg=s.world.node_tree.nodes.get('Background')
worldbg.inputs['Color'].default_value=(.62,.67,.75,1)
worldbg.inputs['Strength'].default_value=.12
try:
    s.view_settings.view_transform='AgX'
    s.view_settings.look='AgX - Medium High Contrast'
except (TypeError,ValueError):pass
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
s.camera=cams['C1']
if a.preview:modes=[('C1','day')]
else:
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(out/'model.blend'))
for n,mode in modes:
    s.camera=cams[n];day.data.energy=320 if mode=='day' else 4
    worldbg.inputs['Strength'].default_value=.12 if mode=='day' else .018
    windowbs.inputs['Emission Strength'].default_value=.22 if mode=='day' else .015
    s.render.filepath=str(out/(n+'-'+mode+'.png'));bpy.ops.render.render(write_still=True)
if a.variant=='A':
    # Dedicated furniture close-up in the actual room.
    s.camera=camera('Furniture close-up',(2.48,.46,1.42),(1.12,1.10,.58),43)
    s.render.filepath=str(out/'chair-table-detail.png');bpy.ops.render.render(write_still=True)
    s.camera=camera('Chair reverse detail',(2.45,2.43,1.20),(1.12,1.78,.53),45)
    s.render.filepath=str(out/'chair-rear-detail.png');bpy.ops.render.render(write_still=True)
    if not a.preview:
        # Child activity scene: five modules temporarily removed; storage location not known.
        from mathutils import Matrix
        for group in table_assets[:5]:
            for o in group:o.hide_render=True
        for i,(group,old) in enumerate(chair_assets[:20]):
            if i>=12:
                for o in group:o.hide_render=True
                continue
            row=i//6;col=i%6
            # Two spaced rows face family board, away from kitchen door sector.
            x=1.65+row*.83;y=2.90+col*.54
            heading=-math.pi/2
            new=Matrix.Translation((x,y,0)) @ Matrix.Rotation(heading,4,'Z')
            for o in group:o.matrix_world=new @ old.inverted() @ o.matrix_world
        bpy.context.view_layer.update()
        s.camera=camera('Children activity view',(4.75,2.65,1.70),(.35,5.75,1.32),25)
        # Add a freestanding lightweight teaching surface clear of kitchen door.
        box('Temporary teaching easel board',.65,3.55,1.45,.045,.58,.47,cream,.008)
        box('Temporary easel base',.65,3.55,.65,.38,.48,.045,dark,.005)
        s.render.filepath=str(out/'child-activity.png');bpy.ops.render.render(write_still=True)
        bpy.ops.wm.save_as_mainfile(filepath=str(out/'child-activity.blend'))
(out/'cameras.json').write_text(json.dumps({k:dict(location=list(o.location),rotation=list(o.rotation_euler),lens_mm=o.data.lens) for k,o in cams.items()},indent=2))
(out/'materials.json').write_text(json.dumps({m.name:dict(diffuse=list(m.diffuse_color),roughness=m.node_tree.nodes.get('Principled BSDF').inputs['Roughness'].default_value) for m in bpy.data.materials if m.use_nodes and m.node_tree.nodes.get('Principled BSDF')},indent=2))
(out/'parameters.json').write_text(json.dumps(dict(width=W,length=L,portal_start=P,portal_depth=D,low_height_assumed=H,high_height_assumed=HH,portal_clear_height_assumed=clear,kitchen_door_y_assumed=DOOR_Y,window_sill_assumed=SILL,nominal_seats=30 if a.variant!='N' else 0,verified_capacity=False,reference_photos_reviewed_visually=True,dimensions_verified=False,acoustic_wall_and_ceiling_gross_area_m2=round(acoustic_area,2),version='0.5',concept=a.variant,child_activity_seats=12 if a.variant=='A' else None),indent=2))
