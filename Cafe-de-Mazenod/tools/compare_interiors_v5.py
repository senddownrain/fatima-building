"""Comparison sheets and a nominal plan/flow overlay for V5, not a safety drawing."""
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
for v,n in variants.items():
    folder=ROOT/("cafe-interior-v5-"+v)
    sheet([(v+" / "+t,folder/f"view-{i:02d}.png") for i,t in enumerate(titles,1)],OUT/f"{v}-contact.jpg",2)
for i,t in enumerate(titles,1):
    sheet([(v+" / "+n,ROOT/("cafe-interior-v5-"+v)/f"view-{i:02d}.png") for v,n in variants.items()],OUT/f"compare-{i:02d}.jpg",1,(880,650))
a=ROOT/"cafe-interior-v5-A"
local=sorted(a.glob("local-*.png"))
if local:sheet([(p.stem,p) for p in local],OUT/"local-comparison.jpg",2)
sheet([(v+" / "+n,ROOT/("cafe-interior-v5-"+v)/"detail-coffee.png") for v,n in variants.items()],OUT/"coffee-details.jpg",1)
# Independent simplified plan with nominal furniture and movement centerlines.
for v in variants:
    im=Image.new("RGB",(740,1320),"#f7f3e8");d=ImageDraw.Draw(im)
    k=57
    def xy(x,y):return (170+x*k,1020-y*k)
    def rect(x0,y0,x1,y1,color,outline="#444"):
        a=xy(x0,y1);b=xy(x1,y0);d.rectangle([a,b],fill=color,outline=outline,width=2)
    def line(pts,color,width=6):
        d.line([xy(x,y) for x,y in pts],fill=color,width=width,joint="curve")
    d.text((25,15),f"V5-{v}  /  NOMINAL PLAN AND FLOW (not measured egress)",fill="#222")
    rect(0,0,5.73,15,"#eee9df");rect(3.63,-3.6,5.73,0,"#eee9df")
    rect(0,8.75,1.35,15,"#b8b6b0");rect(1.35,13.68,2.85,15,"#b8b6b0")
    rect(-.24,1.52,.44,5.94,"#65764a")
    rect(1.45,9.23,2.11,10.41,"#a87950");rect(.03,8.79,.52,9.97,"#a87950")
    rect(.02,10.04,.47,11.65,"#a87950");rect(1.49,11.35,2.35,12.17,"#65764a")
    bx,by,bl,backx=(3.92,6.78,1.95,5.43) if v=="A" else (1.8,7.68,1.75,.29)
    rect(bx-.38,by-bl/2,bx+.38,by+bl/2,"#a87950")
    rect(backx-.295,by-bl/2,backx+.295,by+bl/2,"#a87950")
    for y in (2.31,3.73,5.15):rect(.72,y-.34,1.4,y+.34,"#c49d72")
    for y in ((1.48,3.18,4.88) if v=="A" else (1.48,3.18,4.88,6.58)):
        rect(4.44,y-.35,5.14,y+.35,"#c49d72")
    # Centerlines, not aisle boundary or approved routes.
    line([(5.73,13.4),(4.65,13.4),(3.0,12.8),(2.85,9.2),(2.85,6.1),(2.85,2.1),(3.85,.3),(4.7,-2.8)],"#37798c")
    line([(4.7,-2.8),(4.0,.2),(3.1,2.1),(3.1,5.6),(3.15,8.8),(3.3,10.4)],"#ae7240",4)
    d.text(xy(4.1,13.9),"CHURCH",fill="#244")
    d.text(xy(3.75,-3.2),"RETREAT HOUSE",fill="#744")
    d.text(xy(.2,14.3),"STAIR",fill="#222")
    d.text(xy(2.15,10.4),"SHOP",fill="#222")
    d.text(xy(.05,11.6),"LIBRARY",fill="#222")
    d.text(xy(bx-.28,by+.2),"BAR",fill="#222")
    d.text((25,1255),"Blue: church to retreat corridor / ochre: corridor to cafe & shop.",fill="#222")
    d.text((25,1275),"Nominal centerlines only; check queues, open doors, pulled chairs, headroom.",fill="#222")
    im.save(OUT/f"flow-{v}.jpg",quality=92)
