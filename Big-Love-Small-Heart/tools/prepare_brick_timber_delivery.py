"""Assemble the Brick & Timber visual handoff after the render journal is complete."""
import argparse
import hashlib
import json
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from PIL import Image, ImageDraw, ImageFont, ImageOps

from prepare_v08_delivery import FONT, PROJECT, sheet

FRAMES={
    "C1-day":"C1 · дневной рабочий свет",
    "C1-evening":"C1 · семейный вечер",
    "C2-day":"C2 · входная стена и мастерская",
    "C3-gallery":"C3 · молодёжная галерея",
    "C4-portal":"C4 · кирпичная плитка и дубовый откос",
    "C5-family":"C5 · семейный стол у деревянной стены",
    "workshop-detail":"Мастерская · доска, рисунки и полка",
    "workshop-activity":"Мастерская · занятие за столами",
    "table-study":"T1 слева · T2 справа · тот же стул",
    "table-joined":"Два модуля T2, сдвинутые в ряд",
}
PORTRAITS=[
    ("francisco","св. Франсишку Марту","Пыльно-синий · 34 × 43 см"),
    ("jacinta","св. Жасинта Марту","Терракота · 38 × 48 см"),
    ("carlo","св. Карло Акутис","Бирюзовый · 52 × 65 см"),
    ("domenico","св. Доминик Савио","Васильковый · 42 × 52 см"),
    ("maria","св. Мария Горетти","Охристый · 36 × 45 см"),
    ("laura","бл. Лаура Викунья","Сливовый · 38 × 48 см"),
]
TESTS={
    "material-clay":"Пыльная терракота",
    "material-chalk":"Светлая известковая поверхность",
    "entry-frame":"Локальная дверная рамка",
    "entry-wide":"Расширенная облицовка",
}


def snapshot(path):
    with Image.open(path) as image:
        return image.convert("RGB")


def custom_gallery(path):
    image=Image.new("RGB",(1620,1595),"#282720")
    draw=ImageDraw.Draw(image)
    big=ImageFont.truetype(FONT,50)
    caption=ImageFont.truetype(FONT,30)
    note=ImageFont.truetype(FONT,24)
    draw.text((53,19),"Молодёжная галерея",font=big,fill="#f0e8d8")
    draw.text((55,76),"Шесть эскизов ImageGen · гуашь и пастель · подборка для согласования",
              font=caption,fill="#decdb1")
    for i,(key,name,color) in enumerate(PORTRAITS):
        x,y=55+i%3*524,134+i//3*712
        photo=snapshot(PROJECT/"assets"/"brick-timber"/"gallery"/(key+".jpg"))
        image.paste(ImageOps.contain(photo,(476,595)),(x,y))
        draw.text((x,y+601),name,font=caption,fill="#f5ebd9")
        draw.text((x,y+640),color,font=note,fill="#d9c6a9")
    image.save(path,quality=91,optimize=True)


def build_sheets(out,base,previews):
    records=json.loads((out/"render-settings.json").read_text(encoding="utf-8"))
    frames={}
    for name in FRAMES:
        path=out/(name+".png")
        with Image.open(path) as image:
            if image.format!="PNG" or image.size!=tuple(records[name]["pixels"]):
                raise ValueError(f"{name}: render and journal disagree")
            frames[name]=image.convert("RGB")
    sheet(out/"comparison-v08-brick-timber.jpg","C1 · известняк V0.8 и Brick & Timber",[
        (snapshot(base/"C1-day.png"),"V0.8 · день"),(frames["C1-day"],"Brick & Timber · день"),
        (snapshot(base/"C1-evening.png"),"V0.8 · вечер"),(frames["C1-evening"],"Brick & Timber · вечер"),
    ],1080)
    sheet(out/"table-chair-comparison.jpg","Столы · та же столешница и тот же стул",
          [(frames[k],FRAMES[k]) for k in ("table-study","table-joined")],1050)
    tests=[(snapshot(out/"preview"/(name+".png")),caption) for name,caption in TESTS.items()]
    sheet(out/"material-and-entry-tests.jpg","Пробы кирпича и варианты входа",tests,820)
    details=("C3-gallery","C4-portal","C5-family","C2-day","workshop-detail","workshop-activity")
    sheet(out/"details.jpg","Галерея, материалы и мастерская",[(frames[k],FRAMES[k]) for k in details],860)
    custom_gallery(out/"gallery-sheet.jpg")
    previews.mkdir(parents=True,exist_ok=True)
    for k in ("C1-day","C1-evening","C2-day","C3-gallery","C4-portal","C5-family","workshop-activity"):
        image=ImageOps.contain(frames[k],(1440,960))
        image.save(previews/(k+".jpg"),quality=89,optimize=True)
    for file in ("gallery-sheet.jpg","table-chair-comparison.jpg"):
        p=snapshot(out/file)
        p.thumbnail((1600,1550))
        p.save(previews/file,quality=87,optimize=True)


def archive(out):
    package=out/"hall-v08-brick-timber.zip"
    temporary=out/".hall-v08-brick-timber.tmp"
    with ZipFile(temporary,"w",compression=ZIP_DEFLATED,compresslevel=5) as z:
        for name in ("model.blend","parameters.json","cameras.json","render-settings.json"):
            z.write(out/name,name)
        for name in FRAMES:
            z.write(out/(name+".png"),"renders/"+name+".png")
        for name in ("comparison-v08-brick-timber.jpg","table-chair-comparison.jpg",
                     "gallery-sheet.jpg","material-and-entry-tests.jpg","details.jpg"):
            z.write(out/name,"renders/"+name)
        for name in TESTS:
            z.write(out/"preview"/(name+".png"),"renders/tests/"+name+".png")
        for rel in ("README_BRICK_TIMBER.md","RESUME.md",
                    "tools/render_brick_timber.py","tools/render_local.py","tools/render_hall_v07.py",
                    "tools/hall_v08_surfaces.py","tools/prepare_brick_timber_delivery.py",
                    "tools/prepare_v08_delivery.py","docs/Big_Love_Small_Heart_V0.8_Design_Correction.md"):
            z.write(PROJECT/rel,rel)
        for root in ("assets/brick-timber","assets/v08"):
            for p in (PROJECT/root).rglob("*"):
                if p.is_file():
                    z.write(p,p.relative_to(PROJECT).as_posix())
    with ZipFile(temporary) as z:
        invalid=z.testzip()
        if invalid:
            raise OSError(f"Invalid entry {invalid}")
    with temporary.open("rb") as f:
        digest=hashlib.file_digest(f,"sha256").hexdigest()
    temporary.replace(package)
    (out/"hall-v08-brick-timber.sha256").write_text(f"{digest}  {package.name}\n",encoding="ascii")
    print(f"{package.name} | {package.stat().st_size} bytes | SHA-256 {digest}")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path,default=PROJECT/"output"/"v08-brick-timber")
    parser.add_argument("--base",type=Path,default=PROJECT/"output"/"v08")
    parser.add_argument("--previews",type=Path,default=PROJECT/"previews"/"brick-timber")
    args=parser.parse_args()
    build_sheets(args.out,args.base,args.previews)
    archive(args.out)
