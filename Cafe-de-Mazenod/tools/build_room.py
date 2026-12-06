"""Stage 1: non-authoritative envelope only; millimetres in, metres in Blender."""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--preview", action="store_true")
    parser.add_argument("--output", type=Path, default=ROOT / "02_Архитектура" / "preview.blend")
    args = parser.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else sys.argv[1:])
    data = json.loads((ROOT / "01_Обмеры" / "room.json").read_text(encoding="utf-8"))
    if data["units"] != "mm":
        parser.error("Expected mm")
    dims = data["dimensions"]
    allowed = {"reported", "sketch", "estimate", "unknown", "verified"}
    for key, item in dims.items():
        v, status = item["mm"], item["status"]
        if status not in allowed or (v is not None and (type(v) not in (int, float) or v <= 0)):
            parser.error("Invalid dimension: " + key)
        if (v is None) != (status == "unknown"):
            parser.error("Unknown/value mismatch: " + key)
    print("Non-verified dimensions:", ", ".join(k for k,v in dims.items() if v["status"] != "verified"))
    if args.check:
        return
    if not args.preview:
        parser.error("Only envelope preview is implemented; verified model requires full measured geometry.")
    keys = ("width", "low_length", "hall_length", "low_height")
    if any(dims[k]["mm"] is None for k in keys):
        parser.error("Missing envelope dimension")
    w, lo, hi, h = [dims[k]["mm"]/1000 for k in keys]
    import bpy
    from mathutils import Vector
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene["model_status"] = "PRELIMINARY ENVELOPE / NOT FOR CONSTRUCTION"
    scene["omitted"] = "Stairs; openings; wall thickness; high ceiling; offsets; furniture"
    def mesh(name, verts, edges=(), faces=()):
        geometry = bpy.data.meshes.new(name)
        geometry.from_pydata(verts, edges, faces)
        geometry.update()
        obj = bpy.data.objects.new(name, geometry)
        scene.collection.objects.link(obj)
        return obj
    def rect(y0, y1, z):
        return [(0,y0,z),(w,y0,z),(w,y1,z),(0,y1,z)]
    mesh("PREVIEW low floor",rect(0,lo,0),faces=[(0,1,2,3)])
    mesh("PREVIEW high hall floor",rect(lo,lo+hi,0),faces=[(0,1,2,3)])
    mesh("Low ceiling datum only",rect(0,lo,h),[(0,1),(1,2),(2,3),(3,0)])
    def camera(name, location, target, scale):
        c = bpy.data.cameras.new(name)
        c.type = "ORTHO"
        c.ortho_scale = scale
        obj = bpy.data.objects.new(name,c)
        scene.collection.objects.link(obj)
        obj.location = location
        obj.rotation_euler = (Vector(target)-obj.location).to_track_quat("-Z","Y").to_euler()
        return obj
    total=lo+hi
    scene.camera=camera("01 Plan preliminary",(w/2,total/2,30),(w/2,total/2,0),total*1.15)
    camera("02 Axon preliminary",(w*2,-total*0.65,total),(w/2,total/2,0),total*1.35)
    scene.render.resolution_x=1200
    scene.render.resolution_y=1200
    output=args.output.resolve()
    output.parent.mkdir(parents=True,exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(output))
    print("Saved conditional envelope:",output)

if __name__ == "__main__":
    main()
