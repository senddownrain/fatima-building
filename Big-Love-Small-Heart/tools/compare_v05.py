"""V0.5 compact comparisons and everyday plan, derived from V0.4 output conventions."""
from PIL import Image, ImageDraw, ImageFont, ImageOps
from pathlib import Path
import math,sys,base64,io
root,out=map(Path,sys.argv[1:]);out.mkdir(exist_ok=True,parents=True)
font_path='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
font=ImageFont.truetype(font_path,24); small=ImageFont.truetype(font_path,16)
bg='#f4f1eb'; fg='#292724'
names=['C1-day','C1-evening','C2-day','C3-day','C4-evening','C5-day']
variants=['A','B']; labels=['A — Refined Limestone & Timber','B — French Brick Gallery']
def get(v,name):return Image.open(root/('hall-v05-'+v)/(name+'.png')).convert('RGB')
def fit(im,w,h):return ImageOps.contain(im,(w,h),Image.Resampling.LANCZOS)
def put(c,im,x,y,w,h):
    im=fit(im,w,h);c.paste(im,(x+(w-im.width)//2,y+(h-im.height)//2))
for n in names:
    c=Image.new('RGB',(1400,515),bg);d=ImageDraw.Draw(c)
    for j,v in enumerate(variants):
        x=j*700;d.text((x+15,10),labels[j]+' / '+n,font=small,fill=fg);put(c,get(v,n),x+6,35,688,470)
    c.save(out/(n+'-AB.jpg'),quality=92)
c=Image.new('RGB',(1200,6*432),bg);d=ImageDraw.Draw(c)
for i,n in enumerate(names):
    for j,v in enumerate(variants):
        x=j*600;y=i*432;d.text((x+12,y+7),labels[j]+' / '+n,font=small,fill=fg);put(c,get(v,n),x+5,y+30,590,395)
c.save(out/'contact-sheet-AB.jpg',quality=90)
source=Path(__file__).resolve().parents[1]/'references/v05/c1-source-contact.jpg.b64'
refs=Image.open(io.BytesIO(base64.b64decode(source.read_text()))).convert('RGB')
refs.save(out/'source-contact-thumbnail.jpg',quality=95)
c=Image.new('RGB',(1200,780),bg);d=ImageDraw.Draw(c)
d.text((20,12),'V0.5 C1 — comparison to archive reference thumbnails',font=font,fill=fg)
for j,v in enumerate(variants):
    x=j*600;d.text((x+15,48),labels[j],font=small,fill=fg);put(c,get(v,'C1-day'),x+5,73,590,395)
d.text((20,490),'Archive: warm family loft / stone gallery loft / V0.4 C1 day A-B',font=small,fill=fg)
put(c,refs,20,520,340,245)
d.text((390,540),'Archive thumbnails only; originals were reviewed locally.',font=small,fill=fg)
d.text((390,570),'Evaluate timber tone, portal depth, directional lighting,',font=small,fill=fg)
d.text((390,595),'gallery rhythm and chair shape rather than exact styling.',font=small,fill=fg)
c.save(out/'C1-reference-comparison.jpg',quality=94)
# Everyday plan with updated radiator and cabinet, rotated chair footprints and assumed door swing.
c=Image.new('RGB',(840,1180),'#faf7f1');d=ImageDraw.Draw(c)
d.text((24,16),'Everyday plan — 30 nominal chairs',font=font,fill=fg)
d.text((24,52),'Concept geometry; not a measured or approved occupancy plan',font=small,fill='#655447')
scale=98;ox=150;oy=110
def pt(x,y):return (ox+x*scale,oy+(9.25-y)*scale)
def rect(x,y,w,h,fill,outline='#443e37'):
    d.rectangle((*pt(x-w/2,y+h/2),*pt(x+w/2,y-h/2)),fill=fill,outline=outline,width=2)
def chair(x,y,angle):
    corners=[]
    for dx,dy in [(-.22,-.215),(.22,-.215),(.22,.255),(-.22,.255)]:
        corners.append(pt(x+dx*math.cos(angle)-dy*math.sin(angle),y+dx*math.sin(angle)+dy*math.cos(angle)))
    d.polygon(corners,fill='#866347',outline='#493929')
rect(2.65,4.625,5.3,9.25,'#ede7db')
rect(2.65,6.41,5.3,.58,'#ddd1bd')
for x,w in [(.125,.25),(5.165,.27)]:rect(x,6.41,w,.58,'#7c6e5d')
rect(2.65,9.18,2.1,.10,'#9cc8d8');rect(2.65,9.08,1.65,.10,'#f8f8f8')
rect(2.65,.03,1.5,.06,'#91b49b');rect(.03,4.42,.06,.90,'#91b49b')
rect(5.22,2.70,.10,1.0,'#fafafa');rect(.10,5.16,.10,.52,'#fafafa')
rect(.21,5.76,.38,.60,'#8e7758')
swing=[pt(.9*math.sin(t*math.pi/180),4.87-.9*math.cos(t*math.pi/180)) for t in range(91)]
d.line(swing,fill='#6b8f70',width=3);d.line([pt(0,4.87),pt(.9,4.87)],fill='#6b8f70',width=2)
centers=[(1.12,1.10),(4.15,1.10),(1.12,3.10),(4.15,3.10),(4.15,5.04)]
for x,y in centers:
    rect(x,y,.8,.8,'#b68b62')
    for dx,dy,angle in [(0,.68,0),(0,-.68,math.pi),(.68,0,-math.pi/2),(-.68,0,math.pi/2)]:chair(x+dx,y+dy,angle)
rect(2.65,7.93,2.5,.85,'#b68b62')
for x in [1.73,2.34,2.96,3.57]:
    chair(x,8.63,0);chair(x,7.23,math.pi)
chair(1.12,7.93,math.pi/2);chair(4.18,7.93,-math.pi/2)
# Static gap, measured between nominal chair back envelopes.
x1,x2=1.12+.68+.255,4.15-.68-.255
y=2.28;d.line([pt(x1,y),pt(x2,y)],fill='#385e54',width=3)
for xx in [x1,x2]:d.line([pt(xx,y-.06),pt(xx,y+.06)],fill='#385e54',width=3)
d.text((pt(x1,y)[0]+3,pt(x1,y)[1]-23),'~1.16 m static',font=small,fill='#385e54')
d.text((150,82),'WINDOW / HIGH ZONE',font=small,fill=fg)
d.text((150,1032),'ENTRANCE',font=small,fill=fg);d.text((22,540),'KITCHEN',font=small,fill=fg)
d.text((686,560),'5.30 m',font=small,fill=fg)
for i,t in enumerate(['20 modular + 10 family table chairs; not approved capacity.','Door hinge/swing and pulled-out seats need on-site verification.','Two side radiators + window radiator; all locations provisional.','9.25 m total length; dimensions and storage require confirmation.']):
    d.text((24,1062+i*25),t,font=small,fill='#433b32')
c.save(out/'plan-everyday.png')
# Small material board, nominal color swatches, not actual product samples.
c=Image.new('RGB',(1000,620),bg);d=ImageDraw.Draw(c)
d.text((24,18),'V0.5 — French loft material direction',font=font,fill=fg)
swatches=[('A / warm limestone','#C9B89D'),('B / dusty brick','#98705C'),('Shared / sealed medium oak','#806044'),('Shared / matte graphite','#303332'),('Shared / warm mineral plaster','#D1C6B4'),('Existing / diagonal grey beige tile','#A29C90')]
for i,(label,color) in enumerate(swatches):
    x=24+(i%3)*325;y=65+(i//3)*260
    d.rounded_rectangle((x,y,x+305,y+195),radius=6,fill=color)
    if i<2:
        for j in range(1,5):
            yy=y+j*39;d.line((x,yy,x+305,yy),fill='#A3998A',width=2)
            step=100 if i==0 else 68
            for xx in range(x+(step//2 if j%2 else step),x+305,step):d.line((xx,yy-39,xx,yy),fill='#A3998A',width=2)
    d.text((x,y+204),label,font=small,fill=fg)
d.text((24,590),'Indicative colors only; thin cladding, durability and fire performance TBD.',font=small,fill=fg)
c.save(out/'material-palette.png')
