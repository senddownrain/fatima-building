"""Preliminary architecture, not for construction. Source: room.json."""
import argparse
import json
import math
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--preview", action="store_true")
    parser.add_argument("--render", action="store_true")
    parser.add_argument("--output", type=Path, default=ROOT / "02_Архитектура" / "preview.blend")
    args = parser.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else sys.argv[1:])
    data = json.loads((ROOT / "01_Обмеры" / "room.json").read_text(encoding="utf-8"))
    dims, a = data["dimensions"], data["preview_assumptions"]
    assert data["units"] == "mm"
    for k,item in dims.items():
        v,s = item["mm"],item["status"]
        assert s in {"reported","sketch","estimate","unknown","verified"}, k
        assert (v is None) == (s == "unknown"), k
        assert v is None or (type(v) in (int,float) and math.isfinite(v) and v > 0), k
    def m(k):
        return dims[k]["mm"]/1000
    w,lo,hi,h,H = (m(k) for k in ("width","low_length","hall_length","low_height","hall_height"))
    T = lo+hi
    t,sl = a["wall_thickness_mm"]/1000,a["slab_thickness_mm"]/1000
    pw,ph,pd = (m(k) for k in ("portal_length","portal_height","portal_depth"))
    ps = (lo-pw)/2 if a["portal_centered"] else m("portal_start")
    cw,ch,cl = (m(k) for k in ("corridor_opening","corridor_height","corridor_length"))
    dw,dh,do = (m(k) for k in ("church_door_width","church_door_height","church_door_offset"))
    ww,wh,ws,wo = (m(k) for k in ("window_width","window_height","window_sill","window_offset"))
    lw,sw,lr,sr,ll,lb,lh = (m(k) for k in ("long_stair_width","short_stair_width","long_stair_run","short_stair_run","landing_length","landing_width","landing_height"))
    n1,n2 = a["long_risers"],a["short_risers"]
    run = lr-ll if a["landing_in_long_run"] else lr
    y0 = T-ll-run
    assert 0<=ps and ps+pw<=lo and ph<=h
    assert y0>=lo-1e-8 and run>0 and n1>0 and n2>0 and lb+sr<=w
    assert do+dw<=hi and dh<=H and wo+ww<=hi and ws+wh<=H
    assert cw<w and ch<=h
    print(f"PREVIEW ONLY: long run {run:.3f}m, risers {n1}, step {run/n1:.3f}m, rise {lh/n1:.3f}m")
    print("Local reported headroom is not verified by schematic stairs.")
    if args.check:
        return
    if not args.preview:
        parser.error("Only preliminary preview is supported.")
    import bpy
    from mathutils import Vector
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene
    s.unit_settings.system="METRIC"
    s["model_status"]="PRELIMINARY / NOT FOR CONSTRUCTION"
    s["assumptions"]=json.dumps(a,ensure_ascii=False)
    def material(name,color):
        mat=bpy.data.materials.new(name)
        mat.diffuse_color=(*color,1)
        return mat
    floor=material("Floor",(.55,.53,.49))
    wall=material("Walls",(.77,.74,.68))
    concrete=material("Approximate stair",(.34,.38,.42))
    roof=material("Ceiling datum",(.62,.67,.70))
    cut=[]
    def box(name,x0,x1,y0,y1,z0,z1,mat,hide=False):
        if min(x1-x0,y1-y0,z1-z0)<=1e-8: return
        bpy.ops.mesh.primitive_cube_add(size=1,location=((x0+x1)/2,(y0+y1)/2,(z0+z1)/2))
        ob=bpy.context.object
        ob.name=name
        ob.dimensions=(x1-x0,y1-y0,z1-z0)
        bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
        ob.data.materials.append(mat)
        if hide: cut.append(ob)
        return ob
    box("Low floor",0,w,0,lo,-.1,0,floor)
    box("Hall floor",0,w,lo,T,-.1,0,floor)
    box("Corridor floor",w-cw,w,-cl,0,-.1,0,floor)
    box("Portal recess floor",-pd,0,ps,ps+pw,-.1,0,floor)
    # Low left wall and existing recessed portal.
    box("Low left before portal",-t,0,0,ps,0,h,wall)
    box("Low left after portal",-t,0,ps+pw,lo,0,h,wall)
    box("Portal lintel",-t,0,ps,ps+pw,ph,h,wall)
    box("Recess back",-pd-t,-pd,ps,ps+pw,0,ph,wall)
    box("Recess return 1",-pd,0,ps-t,ps,0,ph,wall)
    box("Recess return 2",-pd,0,ps+pw,ps+pw+t,0,ph,wall)
    box("Low right",w,w+t,0,lo,0,h,wall,True)
    box("Low end",0,w-cw,-t,0,0,h,wall,True)
    box("Corridor left",w-cw-t,w-cw,-cl,0,0,ch,wall)
    box("Corridor right",w,w+t,-cl,0,0,ch,wall,True)
    # High left window; semicircular upper edge, approximated with small segments.
    ya=T-wo-ww; yb=T-wo; radius=ww/2
    spring=ws+wh-radius
    box("Hall left before window",-t,0,lo,ya,0,H,wall)
    box("Hall left after window",-t,0,yb,T,0,H,wall)
    box("Window sill wall",-t,0,ya,yb,0,ws,wall)
    for i in range(24):
        l=ya+ww*i/24; r=ya+ww*(i+1)/24
        z=spring+math.sqrt(max(0,radius**2-((l+r)/2-(ya+yb)/2)**2))
        box("Arch wall %02d"%i,-t,0,l,r,z,H,wall)
    da=T-do-dw; db=T-do
    box("Hall right before door",w,w+t,lo,da,0,H,wall,True)
    box("Hall right after door",w,w+t,db,T,0,H,wall,True)
    box("Door lintel",w,w+t,da,db,dh,H,wall,True)
    box("High end",0,w,T,T+t,0,H,wall)
    ceiling=box("Low ceiling removable",0,w,0,lo,h,h+sl,roof,True)
    if ceiling: ceiling.hide_set(True)
    # Conceptual concrete stairs: individual treads with thin underside,
    # not a solid block that falsely fills the space under the flight.
    for i in range(n1):
        z=lh*(i+1)/n1
        box("Long stair estimated %02d"%(i+1),0,lw,y0+run*i/n1,y0+run*(i+1)/n1,z-sl,z,concrete)
    box("Landing estimated",0,lb,T-ll,T,lh-sl,lh,concrete)
    for i in range(n2):
        z=lh+(i+1)*a["short_riser_mm"]/1000
        box("Short stair estimated %02d"%(i+1),lb+sr*i/n2,lb+sr*(i+1)/n2,T-sw,T,z-sl,z,concrete)
    def camera(name,location,target,scale=None):
        c=bpy.data.cameras.new(name)
        if scale:
            c.type="ORTHO"; c.ortho_scale=scale
        else: c.lens=22
        ob=bpy.data.objects.new(name,c); s.collection.objects.link(ob)
        ob.location=location
        ob.rotation_euler=(Vector(target)-ob.location).to_track_quat("-Z","Y").to_euler()
        return ob
    plan=camera("01 Plan",(w/2,(T-cl)/2,35),(w/2,(T-cl)/2,0),(T+cl)*1.12)
    axon=camera("02 Axon",(w*2.7,-T*.65,19),(w/2,lo*.85,2.4),(T+cl)*1.18)
    cam3=camera("03 From low room",(w*.7,1.0,1.65),(w*.38,T-1,2.5))
    cam4=camera("04 From high hall",(w*.72,T-1.0,1.65),(w*.5,1.5,1.5))
    s.camera=axon
    s.render.engine="CYCLES"; s.cycles.device="CPU"; s.cycles.samples=24
    s.cycles.use_denoising=False  # Ubuntu Blender lacks OpenImageDenoiser
    s.world=bpy.data.worlds.new("Preview sky")
    s.world.use_nodes=True
    s.world.node_tree.nodes["Background"].inputs[0].default_value=(.75,.78,.85,1)
    s.world.node_tree.nodes["Background"].inputs[1].default_value=.65
    for name,loc,power,size in [("Hall soft light",(w/2,lo+hi/2,8),1800,5),("Low soft light",(w/2,lo/2,2.7),900,4),("Exterior fill",(10,0,12),3500,8)]:
        light=bpy.data.lights.new(name,"AREA"); light.energy=power; light.shape="DISK"; light.size=size
        ob=bpy.data.objects.new(name,light);s.collection.objects.link(ob);ob.location=loc
    s.render.resolution_x=1000;s.render.resolution_y=1000;s.render.resolution_percentage=100
    out=args.output.resolve();out.parent.mkdir(parents=True,exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(out))
    if args.render:
        for i,cam in enumerate((plan,axon,cam3,cam4)):
            for ob in cut: ob.hide_render=(i<2 or ob==ceiling)
            s.camera=cam
            s.render.filepath=str(out.parent/("view-%02d.png"%(i+1)))
            bpy.ops.render.render(write_still=True)
    print("Saved PRELIMINARY architecture:",out)

if __name__=="__main__":
    main()
