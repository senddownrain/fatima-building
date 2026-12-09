"""V0.6: Pierre, Bois & Enfance derived from V0.5, preserving geometry and furniture.
Source archive reviewed visually; not a measured construction model."""
import bpy, math, sys, json, argparse
from pathlib import Path
from mathutils import Vector
p=argparse.ArgumentParser()
p.add_argument('--variant',choices=['A','B','C'],required=True)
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
wall=mat('Warm mineral plaster','E0D9C9',.82);white=mat('Warm chalk ceiling','E9E3D8',.8);oak=mat('Sealed medium walnut oak','806044',.5,wood=True);chairmat=mat('Existing chair medium brown stained timber','74553C',.55,wood=True)
dark=mat('Graphite matte paint / track','303332');felt=mat('Absorber - schematic','393833');stone=mat('Textured light cream grey limestone veneer','CFC5B4',.83);brick=mat('Limestone muted alternate','D6CCBA',.82);brick2=mat('Limestone pale alternate','C9BEAC',.84);joint=mat('Fine warm grey joints','B7AE9E');potmat=mat('Neutral ceramic','D8D0BE');floor=mat('Existing diagonal grey beige tile','A29C90',.54);grout=mat('Grout','77736B');glass=mat('Glazing blue grey','647985',.32);green=mat('Olive foliage','69765E');green2=mat('Dark foliage','40583A');cream=mat('Art paper','E5D9C3');rad=mat('Radiator','E9E9E4');lightmat=mat('Opal','FFF0CC')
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
for m in [wall,white,stone,brick,brick2]:mineral_texture(m,32 if m in [stone,brick,brick2] else 55,.017 if m in [stone,brick,brick2] else .007)
olive=mat('Washable muted olive smooth panel','8C967B',.46);sage=mat('Washable painted sage boards','A4B0A0',.50);smoothstone=mat('Smooth matte limestone impact tile','D3C9B9',.46);mineral_texture(smoothstone,55,.003)
veneer=mat('Large sealed veneer panel','987D60',.48,wood=True);rail=mat('Muted warm grey impact cap','AAA496',.5);chalk=mat('Matte olive writing board','556A52',.65);paperblue=mat('Muted blue paper','A5BBC2');paperrose=mat('Muted rose paper','CBA5A0');paperochre=mat('Muted ochre paper','D6BA77')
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
    # Common impact datum 1.10 m; lower finish zoned by uninterrupted wall spans.
    finishes={
      'A':{'W1':'olive','W2':'tile','entrance':'olive','family':'boards','window':'olive'},
      'B':{'W1':'tile','W2':'tile','entrance':'veneer','family':'veneer','window':'boards'},
      'C':{'W1':'sage','W2':'sage','entrance':'tile','family':'boards','window':'boards'}
    }[a.variant]
    dado=1.10
    def facing(name,axis,fixed,u0,u1,z0,z1,thick,m,bev=0,offset=0):
        face=1 if fixed<.5 else -1
        center=fixed+face*(thick/2+offset)
        if axis=='x':return box(name,center,(u0+u1)/2,(z0+z1)/2,thick,u1-u0,z1-z0,m,bev)
        return box(name,(u0+u1)/2,center,(z0+z1)/2,u1-u0,thick,z1-z0,m,bev)
    def courses(name,axis,fixed,u0,u1,z0,z1,tw,th,material,depth=.014,stagger=False):
        facing(name+' thin joint bed',axis,fixed,u0,u1,z0,z1,.006,joint)
        for row in range(math.ceil((z1-z0)/th)):
            b=z0+row*th;t=min(b+th,z1)
            start=u0-(tw/2 if stagger and row%2 else 0)
            for k in range(math.ceil((u1-start)/tw)):
                l=max(u0,start+k*tw);r=min(u1,start+(k+1)*tw)
                if r-l<.012 or t-b<.012:continue
                m=material if not stagger else [material,material,brick,material,brick2][(k+row*2)%5]
                facing(name+' tile',axis,fixed,l+.0015,r-.0015,b+.0015,t-.0015,depth,m,.001,.006)
    def protect(axis,fixed,u0,u1,kind):
        if u1-u0<.04:return
        m={'olive':olive,'sage':sage,'boards':oak,'veneer':veneer,'tile':smoothstone}[kind]
        if kind=='tile':
            courses('Smooth limestone impact cladding',axis,fixed,u0,u1,.045,dado,.60,.36,m)
        else:
            width={'olive':.90,'sage':.14,'boards':.115,'veneer':1.05}[kind]
            facing('Impact panel seam backing',axis,fixed,u0,u1,.045,dado,.012,m)
            for k in range(math.ceil((u1-u0)/width)):
                l=u0+k*width;r=min(u1,l+width)
                if r-l>.012:facing(kind+' protective panel',axis,fixed,l+.0015,r-.0015,.045,dado,.022,m,.003,.012)
        cap=oak if kind in ['boards','veneer'] else rail
        facing('Rounded impact top cap',axis,fixed,u0,u1,dado,dado+.036,.045,cap,.006)
        facing('Washable base trim',axis,fixed,u0,u1,.008,.047,.034,cap,.003)
    for fixed,spans,key in [(0,[(0,DOOR_Y-.48),(5.48,P)],'W1'),(W,[(0,2.10),(3.30,P)],'W2')]:
        for u0,u1 in spans:
            if a.variant=='B' and key=='W1' and u0>5:protect('x',fixed,u0,u1,'veneer')
            elif a.variant=='C' and key=='W2' and u0>3:
                protect('x',fixed,u0,4.14,'sage');protect('x',fixed,4.14,u1,'tile')
            else:protect('x',fixed,u0,u1,finishes[key])
        protect('x',fixed,P+D,L,finishes['family'])
    for fixed,opening,key in [(0,ENTRY,'entrance'),(L,WIN,'window')]:
        for u0,u1 in [(0,(W-opening)/2),((W+opening)/2,W)]:protect('y',fixed,u0,u1,finishes[key])
    for y in [DOOR_Y-DOOR_W/2-.025,DOOR_Y+DOOR_W/2+.025]:
        box('Kitchen narrow timber casing',.028,y,1.05,.055,.05,2.10,oak,.004)
    for x in [W/2-ENTRY/2-.025,W/2+ENTRY/2+.025]:
        box('Entrance narrow timber casing',x,.028,1.175,.05,.055,2.35,oak,.004)
    for x in [.255,W-.275]:box('P1 timber inner reveal',x,P+D/2,clear/2,.025,D,clear,oak)
    box('P1 timber soffit',W/2,P+D/2,clear-.015,W-.52,D,.03,oak)
    def portal_face(name,u0,u1,z0,z1,yy,front):
        sign=-1 if front else 1;tw=.45 if a.variant=='B' else .34;th=.18 if a.variant=='B' else .135
        box(name+' joint bed',(u0+u1)/2,yy,(z0+z1)/2,u1-u0,.006,z1-z0,joint)
        for row in range(math.ceil((z1-z0)/th)):
            b=z0+row*th;t=min(b+th,z1);start=u0-(tw/2 if row%2 else 0)
            for k in range(math.ceil((u1-start)/tw)):
                l=max(u0,start+k*tw);r=min(u1,start+(k+1)*tw)
                if r-l>.012 and t-b>.012:
                    m=[stone,stone,brick,stone,brick2][(k+row*2)%5]
                    box(name+' veneer',(l+r)/2,yy+sign*.007,(b+t)/2,r-l-.004,.013,t-b-.004,m,.001)
    for yy,top,front in [(P-.006,H,True),(P+D+.006,HH,False)]:
        for x0,x1 in [(0,.25),(W-.27,W)]:
            box('P1 smooth limestone lower jamb',(x0+x1)/2,yy,.55,x1-x0,.014,1.10,smoothstone,.002)
            if a.variant!='C':portal_face('P1 upper jamb',x0,x1,1.10,clear,yy,front)
        if a.variant=='C':portal_face('P1 local header limestone',.26,W-.28,clear,min(top,clear+.25),yy,front)
        else:portal_face('P1 full stone lintel',0,W,clear,top,yy,front)
        sign=-1 if front else 1
        for xx in [.27,W-.29]:box('Portal timber edge trim',xx,yy+sign*.014,clear/2,.035,.025,clear,oak,.004)
        box('Portal timber header trim',W/2,yy+sign*.014,clear-.025,W-.54,.025,.05,oak,.004)
    if a.variant=='B':courses('Gallery limestone accent','x',W,4.14,5.97,1.16,2.54,.40,.16,stone,.014,True)

    # Integrated acoustic fields above protected dado, grouped into architectural bays.
    bays=[(.055,.25,1.98),(.055,2.23,3.83),(W-.055,.25,2.08),(.055,7.05,8.52),(W-.055,7.05,8.52)]
    if a.variant in ['A','C']:bays.append((W-.055,4.14,5.97))
    else:pass # B compensates with three ceiling absorbers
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

    # Workshop at entrance left: x=.12–1.78, y=0, flush wall-mounted.
    def front_text(name,body,x,y,z,size,material=dark):
        cu=bpy.data.curves.new(name,'FONT');cu.body=body;cu.align_x='CENTER';cu.align_y='CENTER';cu.size=size;cu.extrude=.0003
        fp=Path('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf')
        if fp.exists():cu.font=bpy.data.fonts.load(str(fp))
        o=bpy.data.objects.new(name,cu);bpy.context.collection.objects.link(o);o.location=(x,y,z);o.rotation_euler=(math.pi/2,0,math.pi);cu.materials.append(material);return o
    box('Workshop continuous timber frame',.95,.055,1.55,1.66,.038,1.30,oak,.006)
    box('Workshop title panel',.95,.080,2.09,1.55,.018,.19,cream,.003)
    front_text('Editable workshop title','Маленькія ўчынкі',.95,.092,2.13,.052)
    front_text('Editable workshop title line 2','вялікай любові',.95,.092,2.055,.052)
    box('Child-height washable writing surface',.66,.082,1.37,.96,.020,.98,chalk,.003)
    box('Drawing and intentions field',1.45,.082,1.37,.53,.020,.98,cream,.003)
    front_text('Writing prompt','Каму сёння я магу дапамагчы?',.66,.096,1.77,.035,cream)
    front_text('Drawing heading','Мае ўчынкі',1.45,.098,1.80,.035)
    front_text('Intentions heading','Малюся за…',1.45,.098,1.29,.033)
    for x,z,m in [(1.31,1.60,paperblue),(1.57,1.60,paperochre),(1.31,1.07,paperrose),(1.57,1.07,white)]:
        box('Replaceable paper art card',x,.099,z,.19,.003,.20,m,.001)
    def stroke(name,pts,material,depth=.003):
        cu=bpy.data.curves.new(name,'CURVE');cu.dimensions='3D';cu.bevel_depth=depth;cu.bevel_resolution=1
        sp=cu.splines.new('POLY');sp.points.add(len(pts)-1)
        for p,(x,z) in zip(sp.points,pts):p.co=(x,.106,z,1)
        o=bpy.data.objects.new(name,cu);bpy.context.collection.objects.link(o);cu.materials.append(material)
    stroke('Child drawing house',[(1.25,1.56),(1.25,1.63),(1.31,1.68),(1.37,1.63),(1.37,1.56),(1.25,1.56)],dark)
    stroke('Child drawing flower',[(1.57,1.52),(1.57,1.65),(1.61,1.69),(1.57,1.71),(1.53,1.69),(1.57,1.65)],green2)
    stroke('Chalk heart',[(.61,1.30),(.48,1.45),(.48,1.52),(.54,1.55),(.61,1.49),(.68,1.55),(.74,1.52),(.74,1.45),(.61,1.30)],cream,.004)
    front_text('Child task sample','Дзякуй!',.66,.096,1.12,.065,cream)
    box('Anchored closed workshop storage',.40,.14,.40,.62,.26,.78,veneer,.012)
    for x in [.25,.55]:
        box('Flush closed cabinet front',x,.275,.40,.285,.022,.69,olive if a.variant=='A' else sage if a.variant=='C' else veneer,.005)
        box('Recessed cabinet pull shadow',x,.289,.57,.10,.003,.018,dark,.002)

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
    def plant(x,y,height,r):
        cyl('Matte ceramic planter',x,y,.18,r,.36,potmat)
        for k in range(13):
            ang=k*2.39996;z=.39+height*(.18+.75*k/12)
            spread=r*(.45+.50*math.sin(math.pi*k/13))
            bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=8,radius=1,location=(x+spread*math.cos(ang),y+spread*math.sin(ang),z))
            o=bpy.context.object;o.name='Botanical leaf';o.scale=(.035,.10,.14);o.rotation_euler=(.6,.6,ang);o.data.materials.append(green if k%2 else green2)
        cyl('Plant central stem',x,y,.36+height*.35,.011,height*.70,green2)
    plant(.35,8.86,1.02,.16);plant(4.94,8.87,.86,.16);plant(.25,5.83,.77,.13)

    if a.variant in ['A','B','C']:
        # Limited acoustic ceiling field; pendants attach to real ceiling, not a faux beam.
        for xc in ([1.03,4.27] if a.variant!='B' else [.83,2.65,4.47]):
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
    lights.append(spot('P1 texture grazing downlight',(x,P+D/2,clear-.058),(x,P+D+.24,1.20),34,.85))
for x in [1.75,2.65,3.55]:
    cyl('Pendant black cable',x,7.93,(HH+2.52)/2,.008,HH-2.52,dark)
    shade('French black bell pendant',x,7.93,2.43)
    cyl('Pendant warm opal',x,7.93,2.38,.075,.014,lightmat)
    lights.append(area('Pendant pool',(x,7.93,2.36),(x,7.93,.75),85,.22,(1,.91,.80)))
for x in [1.35,3.95]:
    box('Black longitudinal ceiling track',x,P/2,H-.025,.055,P-.45,.045,dark,.003)
    for j,y in enumerate([.70,1.65,2.75,3.85,4.85,5.55]):
        target=((.12 if x<2 else W-.12),y,1.75) if j%2==0 else (x,y,.78)
        loc=Vector((x,y,H-.13));direction=(Vector(target)-loc).normalized()
        o=cyl('Aimable graphite track head',*loc,.048,.15,dark);o.rotation_euler=direction.to_track_quat('Z','Y').to_euler()
        end=loc+direction*.079
        o=cyl('Recessed spotlight lens',*end,.034,.009,lightmat);o.rotation_euler=direction.to_track_quat('Z','Y').to_euler()
        lights.append(spot('Gallery or table directional track',tuple(end+direction*.013),target,75 if j%2==0 else 88,1.03,(1,.94,.84)))
for x,face in [(.12,1),(W-.12,-1)]:
    yy=8.28
    box('Black high zone wall sconce',x,yy,2.22,.13,.17,.21,dark,.018)
    for dz in [-1,1]:
        lights.append(spot('High zone wall graze',(x+face*.08,yy,2.22+dz*.11),(x-face*.04,yy,2.22+dz*.65),22,.95))
# Low ambient plus directional window contribution; exposure intentionally lower than V0.4.
day=area('Window daylight',(W/2,L-.18,1.85),(W/2,3.5,1.2),440,1.85,(.92,.96,1))
for yy in [1.40,3.70,5.45]:
    area('Broad task fill',(W/2,yy,H-.09),(W/2,yy,.8),95,1.35,(1,.95,.86))
area('Workshop wash',(1.0,1.0,2.43),(.95,.05,1.42),70,.55,(1,.95,.87))
area('Portal facade wash',(W/2,5.15,H-.12),(W/2,P,2.35),70,.85,(1,.93,.82))

s=bpy.context.scene
s.render.engine='CYCLES';s.cycles.samples=28 if not a.preview else 12;s.cycles.use_denoising=False
s.render.resolution_x=1200;s.render.resolution_y=800;s.render.resolution_percentage=50 if a.preview else 100
s.view_settings.exposure=.10
s.world.use_nodes=True
worldbg=s.world.node_tree.nodes.get('Background')
worldbg.inputs['Color'].default_value=(.62,.67,.75,1)
worldbg.inputs['Strength'].default_value=.18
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
'C5':camera('C5 high zone',(1.0,6.27,1.70),(3.05,8.60,1.35),25),
'C6':camera('C6 workshop at entrance',(2.30,2.12,1.55),(.95,.06,1.42),28),
'C7':camera('C7 W1 material detail',(2.30,2.50,1.18),(.05,2.10,1.10),42)}
modes=[('C1','day'),('C2','day'),('C3','day'),('C7','day')]
if a.variant=='A':modes += [('C1','evening'),('C4','day'),('C5','day'),('C6','day')]
s.camera=cams['C1']
if a.preview:modes=[('C1','day'),('C6','day')]
else:
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(out/'model.blend'))
for n,mode in modes:
    s.camera=cams[n];day.data.energy=440 if mode=='day' else 12
    worldbg.inputs['Strength'].default_value=.18 if mode=='day' else .07
    windowbs.inputs['Emission Strength'].default_value=.22 if mode=='day' else .015
    s.render.filepath=str(out/(n+'-'+mode+'.png'));bpy.ops.render.render(write_still=True)
if a.variant=='A' and not a.preview:
    from mathutils import Matrix
    # Keep all six tables and thirty chairs; shift first table's entrance-facing chair.
    group,old=chair_assets[1]
    new=Matrix.Translation((.85,5.63,0)) @ Matrix.Rotation(math.pi/2,4,'Z')
    for o in group:o.matrix_world=new @ old.inverted() @ o.matrix_world
    for cx,cy in centers[:2]:
        for dx,dy,m in [(-.12,.08,cream),(.12,-.07,paperblue),(.03,.16,paperrose)]:
            box('Activity drawing paper',cx+dx,cy+dy,.762,.20,.14,.003,m,.001,.12)
        for k,m in enumerate([paperochre,paperrose,green2]):
            box('Large supervised craft pencil',cx-.15+k*.06,cy-.18,.773,.012,.12,.012,m,.003,.2)
    bpy.context.view_layer.update()
    s.camera=camera('Workshop activity with retained tables',(2.72,2.48,1.77),(1.35,.65,1.12),25)
    s.render.filepath=str(out/'child-activity.png');bpy.ops.render.render(write_still=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(out/'child-activity.blend'))

(out/'cameras.json').write_text(json.dumps({k:dict(location=list(o.location),rotation=list(o.rotation_euler),lens_mm=o.data.lens) for k,o in cams.items()},indent=2))
(out/'materials.json').write_text(json.dumps({m.name:dict(diffuse=list(m.diffuse_color),roughness=m.node_tree.nodes.get('Principled BSDF').inputs['Roughness'].default_value) for m in bpy.data.materials if m.use_nodes and m.node_tree.nodes.get('Principled BSDF')},indent=2))
(out/'parameters.json').write_text(json.dumps(dict(width=W,length=L,portal_start=P,portal_depth=D,low_height_assumed=H,high_height_assumed=HH,portal_clear_height_assumed=clear,kitchen_door_y_assumed=DOOR_Y,window_sill_assumed=SILL,nominal_seats=30 if a.variant!='N' else 0,verified_capacity=False,reference_photos_reviewed_visually=True,dimensions_verified=False,acoustic_wall_and_ceiling_gross_area_m2=round(acoustic_area,2),version='0.6',concept=a.variant,lower_finish_by_zone=finishes,workshop_width_m=1.66,workshop_location='entrance left end wall',activity_all_furniture_retained=True,activity_relocated_chairs=1 if a.variant=='A' else 0),indent=2))
