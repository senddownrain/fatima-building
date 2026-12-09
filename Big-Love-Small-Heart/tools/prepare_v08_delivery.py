"""Assemble review plates and a portable V0.8 handoff from locally rendered PNGs."""
import argparse
import hashlib
import json
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from PIL import Image, ImageDraw, ImageFont, ImageOps

PROJECT=Path(__file__).resolve().parents[1]
FONT=PROJECT/"assets"/"v08"/"fonts"/"GentiumPlus-Regular.ttf"
FRAMES={
    "C1-day":"C1 · дневной сценарий",
    "C1-evening":"C1 · вечерний сценарий",
    "C2-day":"C2 · к входу",
    "C3-gallery":"C3 · галерея",
    "C4-portal":"C4 · каменный портал",
    "C5-family":"C5 · семейный стол",
    "workshop-detail":"Мастерская · доска и выставка",
    "workshop-activity":"Мастерская · занятие за столами",
    "material-detail":"Известняк, откос и деревянный стул",
}


def sheet(path, title, panels, tile_width):
    width=tile_width*2+72
    height=tile_width*2//3
    rows=(len(panels)+1)//2
    canvas=Image.new("RGB",(width,82+rows*(height+60)+17),"#282720")
    draw=ImageDraw.Draw(canvas)
    heading=ImageFont.truetype(FONT,43)
    caption=ImageFont.truetype(FONT,27)
    draw.text((24,16),title,font=heading,fill="#f0e8d8")
    for i,(frame,label) in enumerate(panels):
        x=24+(i%2)*(tile_width+24)
        y=82+(i//2)*(height+60)
        preview=ImageOps.contain(frame,(tile_width,height),Image.Resampling.LANCZOS)
        canvas.paste(preview,(x+(tile_width-preview.width)//2,y+(height-preview.height)//2))
        draw.text((x,y+height+6),label,font=caption,fill="#e1d5be")
    canvas.save(path,quality=92,optimize=True)


def load_renders(output):
    records=json.loads((output/"render-settings.json").read_text(encoding="utf-8"))
    frames={}
    for name in FRAMES:
        info=records[name]
        with Image.open(output/(name+".png")) as opened:
            if opened.format!="PNG" or opened.size!=tuple(info["pixels"]):
                raise ValueError(f"Unexpected image format or size: {name}")
            frames[name]=opened.convert("RGB")
    return frames


def build_previews(output, previews):
    frames=load_renders(output)
    reference=PROJECT/"references"/"v07-review"/"day-evening.jpg"
    with Image.open(reference) as old:
        if old.size!=(1440,524):
            raise ValueError("Unexpected V0.7 comparison source dimensions")
        v07_day=old.crop((7,36,711,505)).convert("RGB")
        v07_evening=old.crop((727,36,1431,505)).convert("RGB")
    sheet(output/"comparison-v07-v08.jpg","C1 · V0.7 → V0.8",
          [(v07_day,"V0.7 · день · архивный лист"),(frames["C1-day"],"V0.8 · день"),
           (v07_evening,"V0.7 · вечер · архивный лист"),(frames["C1-evening"],"V0.8 · вечер")],1000)
    sheet(output/"day-evening.jpg","Один ракурс · два сценария",
          [(frames[k],FRAMES[k]) for k in ("C1-day","C1-evening")],1180)
    details=("C3-gallery","C4-portal","C5-family","material-detail","workshop-detail","workshop-activity")
    sheet(output/"details.jpg","Галерея, материалы и мастерская",
          [(frames[k],FRAMES[k]) for k in details],900)
    previews.mkdir(parents=True,exist_ok=True)
    for k in ("C1-day","C1-evening","C3-gallery","C4-portal","C5-family","workshop-activity"):
        image=ImageOps.contain(frames[k],(1500,1000),Image.Resampling.LANCZOS)
        image.save(previews/(k+".jpg"),quality=89,optimize=True)


def archive(output):
    package=output/"hall-v08-local-final.zip"
    deliverables=["model.blend","parameters.json","cameras.json","render-settings.json"]
    images=[k+".png" for k in FRAMES]+["comparison-v07-v08.jpg","day-evening.jpg","details.jpg"]
    source_files=[
        "README_V08.md","references-manifest.md","references/v07-review/day-evening.jpg",
        "references/v07-review/SOURCE.md","tools/render_hall_v07.py","tools/render_local.py",
        "tools/hall_v08_surfaces.py","tools/render-local.ps1","tools/prepare_v08_delivery.py",
    ]
    with ZipFile(package,"w",compression=ZIP_DEFLATED,compresslevel=5) as z:
        for name in deliverables:
            z.write(output/name,name)
        for name in images:
            z.write(output/name,"renders/"+name)
        for name in source_files:
            z.write(PROJECT/name,name)
        for path in sorted((PROJECT/"assets"/"v08").rglob("*")):
            if path.is_file():
                z.write(path,path.relative_to(PROJECT).as_posix())
    with ZipFile(package) as z:
        corrupt=z.testzip()
        if corrupt:
            raise OSError(f"Invalid archive entry: {corrupt}")
    with package.open("rb") as f:
        digest=hashlib.file_digest(f,"sha256").hexdigest()
    (output/"hall-v08-local-final.sha256").write_text(f"{digest}  {package.name}\n",encoding="ascii")
    print(f"{package.name} · {package.stat().st_size} bytes · SHA-256 {digest}")


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path,default=PROJECT/"output"/"v08")
    parser.add_argument("--previews",type=Path,default=PROJECT/"previews"/"v08")
    args=parser.parse_args()
    build_previews(args.output,args.previews)
    archive(args.output)


if __name__=="__main__":
    main()
