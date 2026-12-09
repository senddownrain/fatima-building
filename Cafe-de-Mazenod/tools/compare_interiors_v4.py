"""Create phone-friendly contact sheets."""
from pathlib import Path
from PIL import Image, ImageOps, ImageDraw
import sys
ROOT=Path(sys.argv[1])
OUT=Path(sys.argv[2]);OUT.mkdir(parents=True,exist_ok=True)
titles=["01 Entry","02 Reverse","03 Portal","04 Opposite wall","05 Tall hall","06 Shop","07 Coffee","08 Evening","09 Plan"]
variants={"D":"French Portal","E":"Green Loft","F":"Maison de Mazenod"}
def sheet(items,path,cols,tile=(600,470)):
    w,h=tile; pad=16; top=32
    rows=(len(items)+cols-1)//cols
    canvas=Image.new("RGB",(cols*(w+pad)+pad,rows*(h+top+pad)+pad),"#e7ddc9")
    draw=ImageDraw.Draw(canvas)
    for i,(label,p) in enumerate(items):
        x=pad+(i%cols)*(w+pad);y=pad+(i//cols)*(h+top+pad)
        draw.text((x+4,y+6),label,fill="#353633")
        with Image.open(p) as im:
            im=ImageOps.contain(im.convert("RGB"),(w,h))
            canvas.paste(im,(x+(w-im.width)//2,y+top+(h-im.height)//2))
    canvas.save(path,quality=90,optimize=True)
for v,n in variants.items():
    folder=ROOT/("cafe-interior-v4-"+v)
    sheet([(v+" / "+t,folder/f"view-{i:02d}.png") for i,t in enumerate(titles,1)],OUT/f"{v}-contact.jpg",2)
for i,t in enumerate(titles,1):
    sheet([(v+" / "+n,ROOT/("cafe-interior-v4-"+v)/f"view-{i:02d}.png") for v,n in variants.items()],OUT/f"compare-{i:02d}.jpg",1,(850,620))
