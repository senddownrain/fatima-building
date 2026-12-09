"""Comparison sheets and a nominal plan/flow overlay for V7, not a safety drawing."""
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
titles=["Church entrance","Retreat corridor","Portal and banquette","Parish story wall","Bar","Shop and library","Reading corner","High social counter","Youth screen","Evening","Plan"]
a=ROOT/"cafe-interior-v7-A"
def view(i):return a/f"view-{i:02d}.png"
sheet([(t,view(i)) for i,t in enumerate(titles,1)],OUT/"A-contact.jpg",2)
sheet([("No divider",a/"local-01-shop-open.png"),("Full-height shop divider",a/"local-02-shop-full-height.png")],OUT/"shop-divider.jpg",1,(880,650))
sheet([("Open reading corner",a/"local-03-reading-open.png"),("Reading privacy screen",a/"local-04-reading-privacy.png")],OUT/"reading-privacy.jpg",1,(880,650))
sheet([(titles[i-1],view(i)) for i in (3,4,5,8,10)],OUT/"A-atmosphere.jpg",1,(880,650))
