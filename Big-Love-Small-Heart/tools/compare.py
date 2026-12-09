from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import sys
root,out=map(Path,sys.argv[1:]);out.mkdir(exist_ok=True,parents=True)
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',20)
small=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',15)
names=['C1-day','C1-evening','C2-day','C2-evening','C3-day','C4-evening','C5-day']
for name in names:
    imgs=[Image.open(root/('hall-v03-'+v)/(name+'.png')).convert('RGB') for v in ['A','B']]
    w=800; h=round(imgs[0].height*w/imgs[0].width)
    canvas=Image.new('RGB',(w,h*2+78),'#f4f1eb');d=ImageDraw.Draw(canvas)
    for i,im in enumerate(imgs):
        yy=i*(h+39);d.text((16,yy+7),['A — Timber portal','B — Limestone and timber'][i]+' / '+name,font=font,fill='#252525');canvas.paste(im.resize((w,h)),(0,yy+39))
    canvas.save(out/(name+'-AB.jpg'),quality=92)
def plan(title,groups,chairs,notes,filename):
    canvas=Image.new('RGB',(800,1160),'#faf7f1');d=ImageDraw.Draw(canvas)
    d.text((24,16),title,font=font,fill='#202020');d.text((24,46),'Concept only — not verified against photographs or safety codes',font=small,fill='#655447')
    scale=99; ox=135; oy=106
    def pt(x,y):return (ox+x*scale,oy+(9.25-y)*scale)
    def rect(x,y,w,h,fill,outline='#443e37'):
        x1,y1=pt(x-w/2,y+h/2);x2,y2=pt(x+w/2,y-h/2);d.rectangle((x1,y1,x2,y2),fill=fill,outline=outline,width=2)
    rect(2.65,4.625,5.3,9.25,'#ede7db')
    rect(2.65,6.41,5.3,.58,'#ddd1bd')
    for x,w in [(.125,.25),(5.165,.27)]:rect(x,6.41,w,.58,'#7c6e5d')
    rect(2.65,9.18,2.1,.10,'#9cc8d8');rect(2.65,9.08,1.65,.10,'#f8f8f8')
    rect(2.65,.03,1.5,.06,'#91b49b');rect(.03,4.42,.06,.90,'#91b49b');rect(5.22,2.70,.10,1.0,'#fafafa')
    # Inward door swing indication, provisional hinge
    x1,y1=pt(0,4.87);x2,y2=pt(.9,3.97);d.arc((x1-.9*scale,y1,x2,y2+.9*scale),0,90,fill='#6b8f70',width=2)
    for x,y,w,h in groups:rect(x,y,w,h,'#b68b62')
    for x,y in chairs:rect(x,y,.44,.43,'#9d754e')
    d.text((135,78),'WINDOW / HIGH ZONE',font=small,fill='#222222');d.text((135,1032),'ENTRANCE',font=small,fill='#222222')
    d.text((10,552),'KITCHEN',font=small,fill='#222222')
    d.text((675,530),'5.30 m',font=small,fill='#222222')
    for i,n in enumerate(notes):d.text((24,1061+i*23),n,font=small,fill='#433b32')
    canvas.save(out/filename)
base=[(1.05,1.04),(4.25,1.04),(1.05,3.04),(4.25,3.04),(4.25,5.04)]
g=[(x,y,.8,.8) for x,y in base]+[(2.65,7.93,2.5,.85)]
ch=[(x+dx,y+dy) for x,y in base for dx,dy in [(0,.68),(0,-.68),(.68,0),(-.68,0)]]
long=[(x,7.93+dy) for x in [1.73,2.34,2.96,3.57] for dy in [-.7,.7]]+[(1.12,7.93),(4.18,7.93)]
plan('Everyday — 30 nominal chairs',g,ch+long,['Primary central chair-envelope gap ~1.4 m; side gaps constrained.','High zone circulation constrained; 30 nominal, not approved.','Length 9.25 m; all offsets and heights provisional.'],'plan-everyday.png')
# illustrative joined module groups, fewer seats at connected edges
g2=[(1.05,2.25,.8,2.4),(4.25,2.25,.8,1.6),(2.65,7.93,2.5,.85)]
c2=[(x+dx,y) for x,ys in [(1.05,[1.45,2.25,3.05]),(4.25,[1.85,2.65])] for y in ys for dx in [-.68,.68]]+[(1.05,.78),(1.05,3.72),(4.25,1.18),(4.25,3.32)]
plan('Joined modules — 24 nominal places',g2,c2+long,['Joined edges cannot seat people. No 36–40 claim.','Five modules retained; 6 chairs removed from diagram.','Secondary aisle and door swing still need physical test.'],'plan-festive.png')
# stress: leave geometry unchanged; do not assert 55
plan('Stress scenario — 55 NOT demonstrated',g,ch+long,['Only 30 nominal positions shown; 25 additional places not located.','Additional furniture and storage unverified; do not block aisles.','No permitted capacity inferred from previous events.'],'plan-stress.png')
c3=[(x,y) for y in [1.00,1.75,2.50,3.25,4.00,4.75] for x in [.75,1.45,3.85,4.55]]+[(x,5.50) for x in [1.45,3.85]]
plan('Catechesis — conceptual 26 chairs',[(2.65,7.93,2.5,.85)],c3,['Main modules must be temporarily relocated; storage unknown.','Kitchen door sector and aisle need physical confirmation.','Illustrative only, not a confirmed event setup.'],'plan-catechesis.png')
