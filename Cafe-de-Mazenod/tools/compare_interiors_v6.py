"""Comparison sheets and a nominal plan/flow overlay for V6, not a safety drawing."""
from pathlib import Path
from PIL import Image, ImageOps, ImageDraw
import sys
ROOT=Path(sys.argv[1]);OUT=Path(sys.argv[2]);OUT.mkdir(parents=True,exist_ok=True)
titles=["01 Church entrance","02 Retreat house entrance","03 Portal","04 Acoustic wall","05 Tall hall","06 Stair","07 Shop and library","08 Coffee","09 Evening","10 Plan"]
variants={"A":"Original Coffee Bar","B":"Opposite Coffee Bar"}
def sheet(items,path,cols,tile=(700,520)):
    w,h=tile; pad=16; top=32; rows=(len(items)+cols-1)//cols
    canvas=Image.new("RGB",(cols*(w+pad)+pad,rows*(h+top+pad)+pad),"#e7ddc9")
    draw=ImageDraw.Draw(canvas)
    for i,(label,p) in enumerate(items):
        x=pad+(i%cols)*(w+pad);y=pad+(i//cols)*(h+top+pad)
        draw.text((x+4,y+6),label,fill="#353633")
        with Image.open(p) as im:
            im=ImageOps.contain(im.convert("RGB"),(w,h))
            canvas.paste(im,(x+(w-im.width)//2,y+top+(h-im.height)//2))
    canvas.save(path,quality=92,optimize=True)
titles=["Church entrance","Retreat corridor","Portal","History gallery","Bar detail","Shop and library","Tall hall","Youth screen","Group meeting","Evening","Plan"]
a=ROOT/"cafe-interior-v6-A";b=ROOT/"cafe-interior-v6-B"
def view(folder,i):return folder/f"view-{i:02d}.png"
sheet([(t,view(a,i)) for i,t in enumerate(titles,1)],OUT/"A-contact.jpg",2)
for i in (1,5,11):
    sheet([("A / "+titles[i-1],view(a,i)),("B / "+titles[i-1],view(b,i))],OUT/f"compare-{i:02d}.jpg",1,(880,650))
local=sorted(a.glob("local-*.png"))
sheet([(p.stem,p) for p in local],OUT/"local-comparison.jpg",2)
sheet([("Classic",view(a,4)),("Modern",a/"local-05-history-modern.png")],OUT/"history-comparison.jpg",1)
