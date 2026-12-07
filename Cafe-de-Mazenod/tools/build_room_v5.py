"""V5 architecture hypothesis. Source: unchanged room.json, explicit riser override. Not for construction."""
import argparse
import json
import math
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--long-risers", type=int, choices=(12,16), default=12)
    parser.add_argument("--preview", action="store_true")
    parser.add_argument("--render", action="store_true")
    parser.add_argument("--output", type=Path, default=ROOT / "02_Архитектура" / "preview.blend")
    args = parser.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else sys.argv[1:])
    data = json.loads((ROOT / "01_Обмеры" / "room.json").read_text(encoding="utf-8"))
    dims, a = data["dimensions"], data["preview_assumptions"]
    assert data["units"] == "mm"
    for k,item in dims.items():
        v,s = item["mm"],item["status"]
        assert s in {"reported","sketch","estimate","calculated","unknown","verified"}, k
        assert (v is None) == (s == "unknown"), k
        assert v is None or (type(v) in (int,float) and math.isfinite(v) and v > 0), k
    def m(k):
        return dims[k]["mm"]/1000
    w,lo,hi,h,H = (m(k) for k in ("width","low_length","hall_length","low_height","hall_height"))
    T = lo+hi
    t,sl = a["wall_thickness_mm"]/1000,a["slab_thickness_mm"]/1000
    pw,ph,pd = (m(k) for k in ("portal_length","portal_height","portal_depth"))
    ps = m("portal_start_calculated") if dims["portal_start"]["mm"] is None else m("portal_start")
    hw,ow,oh = (m(k) for k in ("hall_width","stair_opening_width","stair_opening_height"))
    assert abs(hw-w)<1e-8 and data["architecture"]["upper_wall"]
    assert abs(lo-ps-pw-m("ceiling_edge_to_projection"))<1e-8
    assert abs(ph+m("beam_height")-h)<1e-8
    cw,ch,cl = (m(k) for k in ("corridor_opening","corridor_height","corridor_length"))
    dw,dh,do = (m(k) for k in ("church_door_width","church_door_height","church_door_offset"))
    ww,wh,ws,wo = (m(k) for k in ("window_width","window_height","window_sill","window_offset"))
    lw,sw,lr,sr,ll,lb,lh = (m(k) for k in ("long_stair_width","short_stair_width","long_stair_run","short_stair_run","landing_length","landing_width","landing_height"))
    bottom,top = m("lower_landing_height"),m("stair_rise_total")
    target = a["short_riser_mm"]/1000
    n1,n2 = max(1,round((top-bottom)/target)),max(1,round(bottom/target))
    assert (n1,n2)==(a["long_risers"],a["short_risers"])
    n1=args.long_risers
    a=dict(a, long_risers_visual_hypothesis=n1, long_risers_status="unverified count interpretation; unchanged levels")
    run = lr-ll if a["landing_in_long_run"] else lr
    y0 = T-ll-run
    assert 0<=ps and ps+pw<=lo and ph<=h
    assert y0>=lo-1e-8 and run>0 and n1>0 and n2>0 and lb+sr<=w
    assert do+dw<=hi and dh<=H and wo+ww<=hi and ws+wh<=H
    assert cw<w and ch<=h
    assert 0<bottom<top and abs(top-h)<1e-8 and abs(ow-lw)<1e-8
    assert top+oh<H and abs(y0-lo)<1e-8
    assert abs(bottom-n2*a["short_riser_mm"]/1000)<1e-8
    print(f"PREVIEW ONLY: long run {run:.3f}m, risers {n1}, step {run/n1:.3f}m, rise {(top-bottom)/n1:.3f}m; lower landing {bottom:.3f}m, upper floor {top:.3f}m")
    print("Local reported headroom is not verified by schematic stairs.")
    print(f"WARNING: short rise {bottom/n2*1000:.1f} mm, long rise {(top-bottom)/n1*1000:.1f} mm; check tread vs riser count and levels on site.")
    if args.check:
        return
    if not args.preview:
        parser.error("Only preliminary preview is supported.")
    import bpy
    from mathutils import Vector
    import bmesh
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene
    s.unit_settings.system="METRIC"
    s["model_status"]="PRELIMINARY / NOT FOR CONSTRUCTION"
    s["assumptions"]=json.dumps(a,ensure_ascii=False)
    collections={}
    for name in ("Floors","Walls","Ceilings","Upper wall","Stair","Railings","Openings","Portal","Provisional projections","Cameras","Lights","Furniture"):
        c=bpy.data.collections.new(name);s.collection.children.link(c);collections[name]=c
    group="Floors"
    def move(ob,name):
        c=collections[name]
        if ob.name not in c.objects: c.objects.link(ob)
        for source in list(ob.users_collection):
            if source!=c: source.objects.unlink(ob)
        return ob
    def material(name,color):
        mat=bpy.data.materials.new(name)
        mat.diffuse_color=(*color,1)
        mat.use_nodes=True
        bsdf=mat.node_tree.nodes.get("Principled BSDF")
        bsdf.inputs["Base Color"].default_value=(*color,1)
        bsdf.inputs["Roughness"].default_value=.8
        return mat
    floor=material("Floor tile",(.32,.30,.27))
    wall=material("Neutral warm plaster",(.70,.65,.56))
    concrete=material("Concrete stairs",(.40,.39,.36))
    roof=material("Neutral ceiling",(.64,.62,.58))
    metal=material("Black railings",(.025,.025,.025))
    wood=material("Church door",(.22,.11,.055))
    glass=material("Schematic glazing",(.19,.32,.38))
    glass.node_tree.nodes.get("Principled BSDF").inputs["Roughness"].default_value=.24
    trim=material("White window frame",(.88,.87,.82))
    tile_nodes=floor.node_tree.nodes
    tile_links=floor.node_tree.links
    pos=tile_nodes.new("ShaderNodeNewGeometry")
    tile=tile_nodes.new("ShaderNodeTexBrick")
    tile.offset=0
    tile.inputs["Color1"].default_value=(.30,.28,.25,1)
    tile.inputs["Color2"].default_value=(.35,.33,.30,1)
    tile.inputs["Mortar"].default_value=(.17,.16,.15,1)
    tile.inputs["Scale"].default_value=1
    tile.inputs["Mortar Size"].default_value=.003
    tile.inputs["Brick Width"].default_value=.60
    tile.inputs["Row Height"].default_value=.60
    tile_links.new(pos.outputs["Position"],tile.inputs["Vector"])
    tile_links.new(tile.outputs["Color"],tile_nodes.get("Principled BSDF").inputs["Base Color"])
    cut=[]
    def box(name,x0,x1,y0,y1,z0,z1,mat,hide=False):
        if min(x1-x0,y1-y0,z1-z0)<=1e-8: return
        bpy.ops.mesh.primitive_cube_add(size=1,location=((x0+x1)/2,(y0+y1)/2,(z0+z1)/2))
        ob=bpy.context.object
        ob.name=name
        ob.dimensions=(x1-x0,y1-y0,z1-z0)
        bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
        ob.data.materials.append(mat)
        move(ob,group)
        if hide: cut.append(ob)
        return ob
    box("Low floor",0,w,0,lo,-.1,0,floor)
    box("Hall floor",0,w,lo,T,-.1,0,floor)
    box("Corridor floor",w-cw,w,-cl,0,-.1,0,floor)
    box("Portal recess floor",-pd,0,ps,ps+pw,-.1,0,floor)
    group="Walls"
    box("Low left before portal",-t,0,0,ps,0,h,wall)
    box("Low left after portal",-t,0,ps+pw,lo,0,h,wall)
    box("Low right",w,w+t,0,lo,0,h,wall,True)
    box("Low end",0,w-cw,-t,0,0,h,wall,True)
    box("Corridor left",w-cw-t,w-cw,-cl,0,0,ch,wall)
    box("Corridor right",w,w+t,-cl,0,0,ch,wall,True)
    # Recess behind the primary wall. No coincident lintel/roof volumes.
    group="Portal"
    box("Portal lintel",-pd,0,ps,ps+pw,ph,h,wall)
    box("Recess back",-pd-t,-pd,ps-t,ps+pw+t,0,h,wall)
    box("Recess return 1",-pd,-t,ps-t,ps,0,h,wall)
    box("Recess return 2",-pd,-t,ps+pw,ps+pw+t,0,h,wall)
    group="Provisional projections"
    pa,pb,ep,eb,off=(m(k) for k in ("projection_a","projection_b","end_projection","end_projection_second","opposite_wall_offset"))
    box("ASSUMED intermediate projection at portal edge",0,pa,ps+pw-pb,ps+pw,0,ph,wall)
    box("ASSUMED end projection",0,ep,0,eb,0,h,wall)
    box("ASSUMED opposite wall local offset",w-off,w,lo-.38,lo,0,h,wall,True)
    group="Walls"
    def extrude(name,points,across,axis,mat,hide=False):
        # points are (along-axis, z); across is the perpendicular interval.
        def point(u,z,v): return (v,u,z) if axis=="y" else (u,v,z)
        n=len(points)
        verts=[point(u,z,v) for v in across for u,z in points]
        faces=[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]
        faces.extend((i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n))
        mesh=bpy.data.meshes.new(name);mesh.from_pydata(verts,[],faces);mesh.update()
        bm=bmesh.new();bm.from_mesh(mesh);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(mesh);bm.free()
        ob=bpy.data.objects.new(name,mesh);collections[group].objects.link(ob);ob.data.materials.append(mat)
        if hide:cut.append(ob)
        return ob
    # Arch opening and white continuous trim, preserved V2 dimensions.
    ya=T-wo-ww; yb=T-wo; radius=ww/2
    spring=ws+wh-radius; mid=(ya+yb)/2
    def arc(r):
        return [(mid-r*math.cos(math.pi*i/48),spring+r*math.sin(math.pi*i/48)) for i in range(49)]
    outer=arc(radius)
    box("Hall left before window",-t,0,lo,ya,0,H,wall)
    box("Hall left after window",-t,0,yb,T,0,H,wall)
    box("Window sill wall",-t,0,ya,yb,0,ws,wall)
    extrude("Wall above curved arch",outer+[(yb,H),(ya,H)],(-t,0),"y",wall)
    group="Openings"
    inner=arc(radius-.055)
    extrude("Arched window pane",[(ya+.055,ws+.055),(yb-.055,ws+.055)]+list(reversed(inner)),(-.085,-.055),"y",glass)
    extrude("White curved window frame",outer+list(reversed(inner)),(-.10,.035),"y",trim)
    box("Window left frame",-.10,.035,ya,ya+.055,ws,spring,trim)
    box("Window right frame",-.10,.035,yb-.055,yb,ws,spring,trim)
    box("Window bottom frame",-.10,.035,ya,yb,ws,ws+.055,trim)
    box("Window transom",-.10,.035,ya+.055,yb-.055,spring-.025,spring+.025,trim)
    box("Window vertical mullion",-.10,.035,mid-.022,mid+.022,ws+.055,spring-.025,trim)
    group="Walls"
    da=T-do-dw; db=T-do
    box("Hall right before door",w,w+t,lo,da,0,H,wall,True)
    box("Hall right after door",w,w+t,db,T,0,H,wall,True)
    box("Door lintel",w,w+t,da,db,dh,H,wall,True)
    group="Openings"
    x0,x1=w+.015,w+.095
    box("Door jamb left",w,w+.12,da,da+.065,0,dh,wood,True)
    box("Door jamb right",w,w+.12,db-.065,db,0,dh,wood,True)
    box("Door header",w,w+.12,da+.065,db-.065,dh-.065,dh,wood,True)
    mid=(da+db)/2
    for i,(l,r) in enumerate(((da+.065,mid-.008),(mid+.008,db-.065)),1):
        p=f"Door leaf {i}"
        box(p+" left stile",x0,x1,l,l+.085,0,dh-.065,wood,True)
        box(p+" right stile",x0,x1,r-.085,r,0,dh-.065,wood,True)
        box(p+" top rail",x0,x1,l+.085,r-.085,dh-.15,dh-.065,wood,True)
        box(p+" bottom panel",x0,x1,l+.085,r-.085,0,.62,wood,True)
        box(p+" glass",x0+.025,x1-.025,l+.085,r-.085,.62,dh-.15,glass,True)
        box(p+" mid rail",x0,x1,l+.085,r-.085,1.08,1.15,wood,True)
    group="Walls"
    box("High end",0,w,T,T+t,0,H,wall)
    group="Ceilings"
    depth=a["upper_threshold_depth_mm"]/1000
    box("Low ceiling main",0,w,0,lo-depth,h,h+sl,roof)
    box("Low ceiling at hall edge",ow,w,lo-depth,lo,h,h+sl,roof)
    box("Hall ceiling",0,w,lo,T,H,H+sl,roof)
    box("Corridor ceiling",w-cw,w,-cl,0,ch,ch+sl,roof)
    group="Upper wall"
    box("Upper wall solid above slab edge",ow,w,lo-t,lo,h+sl,H,wall)
    box("Upper wall above stair opening",0,ow,lo-t,lo,top+oh,H,wall)
    group="Stair"
    box("Local upper threshold at 2900",0,ow,lo-depth,lo,top-sl,top,concrete)
    # Stepped top and continuous sloping underside in one closed mesh per flight.
    def flight(name,start,end,zstart,zend,n,across,axis,underside_start):
        points=[]
        for i in range(n):
            u0=start+(end-start)*i/n;u1=start+(end-start)*(i+1)/n
            z=zstart+(zend-zstart)*(i+1)/n
            points.extend([(u0,z),(u1,z)])
        points.extend([(end,zend-sl),(start,underside_start)])
        return extrude(name,points,across,axis,concrete)
    flight("Short lower concrete flight",lb+sr,lb,0,bottom,n2,(T-sw,T),"x",0)
    box("Lower landing",0,lb,T-ll,T,bottom-sl,bottom,concrete)
    flight("Long concrete flight toward low hall",T-ll,y0,bottom,top,n1,(0,lw),"y",bottom-sl)
    group="Railings"
    # Railings on exposed side, photo-inspired horizontal bars, not a safety specification.
    rail=a["rail_height_mm"]/1000
    def rod(name,p,q,r=.022):
        v=Vector(q)-Vector(p)
        if v.length<1e-6:return
        bpy.ops.mesh.primitive_cylinder_add(vertices=10,radius=r,depth=v.length,location=(Vector(p)+Vector(q))/2)
        ob=bpy.context.object;ob.name=name
        ob.rotation_euler=v.to_track_quat("Z","Y").to_euler()
        ob.data.materials.append(metal)
        move(ob,group)
    def railing(name,p,q):
        p,q=Vector(p),Vector(q)
        count=max(1,math.ceil((q-p).length/.85))
        for i in range(count+1):
            v=p.lerp(q,i/count)
            rod(name+" post",v,v+Vector((0,0,rail)),.026)
        for k in (.24,.46,.68,rail):
            rod(name+" horizontal",p+Vector((0,0,k)),q+Vector((0,0,k)),.028 if k==rail else .012)
    railing("Long railing",(lw-.04,T-ll,bottom),(lw-.04,y0,top))
    railing("Lower turn railing",(lb+sr,T-sw+.04,0),(lb,T-sw+.04,bottom))
    rod("Lower turn railing connector",(lb,T-sw+.04,bottom+rail),(lw-.04,T-ll,bottom+rail),.028)
    def camera(name,location,target,scale=None):
        c=bpy.data.cameras.new(name)
        if scale:
            c.type="ORTHO"; c.ortho_scale=scale
        else: c.lens=19
        ob=bpy.data.objects.new(name,c); collections["Cameras"].objects.link(ob)
        ob.location=location
        ob.rotation_euler=(Vector(target)-ob.location).to_track_quat("-Z","Y").to_euler()
        return ob
    plan=camera("01 Plan",(w/2,(T-cl)/2,35),(w/2,(T-cl)/2,0),(T+cl)*1.12)
    axon=camera("02 Axon",(w*3.1,lo+hi*.12,24),(w/2,(T-cl)/2,2.4),(T+cl)*1.12)
    cam3=camera("03 From low hall",(w*.72,lo-2.0,1.65),(w*.30,T-1.3,3.0))
    cam4=camera("04 From high hall",(w*.74,T-1.0,1.65),(w*.45,3.0,2.0))
    cam5=camera("05 Under stair",(w*.59,lo+hi*.73,1.42),(.55,lo+1.4,1.8))
    cam6=camera("06 Portal and ceiling edge",(w*.76,lo-4.1,1.58),(.1,lo-.9,2.25))
    cameras=(plan,axon,cam3,cam4,cam5,cam6)
    s.camera=cam3
    s.render.engine="CYCLES"; s.cycles.device="CPU"; s.cycles.samples=24
    s.cycles.use_denoising=False  # Ubuntu Blender lacks OpenImageDenoiser
    s.world=bpy.data.worlds.new("Preview sky")
    s.world.use_nodes=True
    s.world.node_tree.nodes["Background"].inputs[0].default_value=(.75,.78,.85,1)
    s.world.node_tree.nodes["Background"].inputs[1].default_value=.65
    for name,loc,power,size in [("Hall soft light",(w/2,lo+hi/2,8.5),3000,5),("Low soft light",(w/2,lo/2,2.75),900,3.5),("Low hall edge fill",(w*.65,lo-1.3,2.75),480,2.5),("Stair side fill",(w*.76,lo+hi*.63,4.2),800,2.5),("Exterior fill",(10,0,12),2500,8)]:
        light=bpy.data.lights.new(name,"AREA"); light.energy=power; light.shape="DISK"; light.size=size
        ob=bpy.data.objects.new(name,light);collections["Lights"].objects.link(ob);ob.location=loc
        if name=="Stair side fill": ob.rotation_euler=(Vector((.4,lo+2,1.6))-ob.location).to_track_quat("-Z","Y").to_euler()
    s.render.resolution_x=1000;s.render.resolution_y=1000;s.render.resolution_percentage=100
    out=args.output.resolve();out.parent.mkdir(parents=True,exist_ok=True)
    # Save the complete model, not the cutaway render state.
    bpy.ops.wm.save_as_mainfile(filepath=str(out))
    failures=[]
    try:
        bpy.ops.export_scene.gltf(filepath=str(out.with_suffix(".glb")),export_format="GLB",export_cameras=False,export_lights=False)
    except Exception as exc:
        failures.append(f"GLB: {exc}")
    if args.render:
        for i,cam in enumerate(cameras):
            for ob in collections["Ceilings"].objects: ob.hide_render=i<2
            for ob in collections["Upper wall"].objects: ob.hide_render=i==0
            for ob in cut: ob.hide_render=i==1
            s.camera=cam
            s.render.filepath=str(out.parent/("view-%02d.png"%(i+1)))
            try:
                bpy.ops.render.render(write_still=True)
            except Exception as exc:
                failures.append(f"view-{i+1:02d}: {exc}")
    for ob in s.objects: ob.hide_render=False
    if failures: raise RuntimeError("; ".join(failures))
    print("Saved PRELIMINARY architecture:",out)

if __name__=="__main__":
    main()
