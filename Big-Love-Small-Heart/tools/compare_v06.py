from pathlib import Path
from PIL import Image,ImageOps,ImageDraw,ImageFont
import sys
root,out,prior=map(Path,sys.argv[1:]);out.mkdir(parents=True,exist_ok=True)
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',20)
small=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',16)
labels=['A — Pierre & Olive','B — Pierre & Bois','C — Maison de famille']
bg='#f4f1eb'; fg='#242621'
def render(v,n):return root/('hall-v06-'+v)/(n+'.png')
def paste(c,path,x,y,w,h):
    try:
        with Image.open(path) as src:
            im=ImageOps.contain(src.convert('RGB'),(w,h),Image.Resampling.LANCZOS)
        c.paste(im,(x+(w-im.width)//2,y+(h-im.height)//2))
    except (OSError,ValueError) as e:
        ImageDraw.Draw(c).text((x+10,y+20),'Image unavailable',font=small,fill=fg)
        print(f'Optional image not available: {path}: {e}')
def grid(rows,filename,w=550,h=370):
    c=Image.new('RGB',(3*w,len(rows)*(h+44)),bg);d=ImageDraw.Draw(c)
    for i,row in enumerate(rows):
        for j,(label,path) in enumerate(row):
            x=j*w;y=i*(h+44)
            d.text((x+10,y+10),label,font=small,fill=fg)
            paste(c,path,x+4,y+37,w-8,h)
    c.save(out/filename,quality=93)
grid([[(labels[j]+' / '+n,render(v,n)) for j,v in enumerate('ABC')] for n in ['C1-day','C2-day','C3-day']],'ABC-comparison.jpg')
grid([[(labels[j]+' / protection',render(v,'C7-day')) for j,v in enumerate('ABC')]],'ABC-material-details.jpg')
grid([[('A / portal',render('A','C4-day')),('A / family zone',render('A','C5-day')),('A / evening',render('A','C1-evening'))],[('A / workshop',render('A','C6-day')),('A / activity',render('A','child-activity')),('A / everyday',render('A','C2-day'))]],'A-architecture-and-workshop.jpg')
grid([[('V0.5 A / C1',prior/'C1-day.png'),('V0.6 A / C1',render('A','C1-day')),('V0.6 A / evening',render('A','C1-evening'))],[('V0.5 A / child activity',prior/'child-activity.png'),('V0.6 A / creative wall',render('A','C6-day')),('V0.6 A / workshop activity',render('A','child-activity'))]],'V05-V06-A.jpg')
# No dependency on malformed V0.5 base64 image. Optional prior images cannot invalidate new renders.
