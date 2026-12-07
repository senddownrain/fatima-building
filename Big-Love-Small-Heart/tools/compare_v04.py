from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import sys
root,out=map(Path,sys.argv[1:]);out.mkdir(exist_ok=True,parents=True)
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',20)
small=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',15)
names=['C1-day','C1-evening','C2-day','C3-day','C4-evening','C5-day']
for name in names:
    imgs=[Image.open(root/('hall-v04-'+v)/(name+'.png')).convert('RGB') for v in ['A','B']]
    w=800; h=round(imgs[0].height*w/imgs[0].width)
    canvas=Image.new('RGB',(w,h*2+78),'#f4f1eb');d=ImageDraw.Draw(canvas)
    for i,im in enumerate(imgs):
        yy=i*(h+39);d.text((16,yy+7),['A — Limestone & Oak','B — Brick & Timber'][i]+' / '+name,font=font,fill='#252525');canvas.paste(im.resize((w,h)),(0,yy+39))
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
    rect(.21,5.30,.38,.80,'#8e7758')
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
plan('Everyday — 30 nominal chairs',g,ch+long,['Central static gap ~1.4 m; pulled-out chairs not verified.','High zone circulation constrained; 30 nominal, not approved.','Length 9.25 m; all offsets and heights provisional.'],'plan-everyday.png')
# illustrative joined module groups, fewer seats at connected edges
g2=[(1.05,2.25,.8,2.4),(4.25,2.25,.8,1.6),(2.65,7.93,2.5,.85)]
c2=[(x+dx,y) for x,ys in [(1.05,[1.45,2.25,3.05]),(4.25,[1.85,2.65])] for y in ys for dx in [-.68,.68]]+[(1.05,.78),(1.05,3.72),(4.25,1.18),(4.25,3.32)]
plan('Joined modules — 24 nominal places',g2,c2+long,['Joined edges cannot seat people. No 36–40 claim.','Five modules retained; 6 chairs removed from diagram.','Secondary aisle and door swing still need physical test.'],'plan-festive.png')
# stress: leave geometry unchanged; do not assert 55
plan('Stress scenario — 55 NOT demonstrated',g,ch+long,['Only 30 nominal positions shown; 25 additional places not located.','Additional furniture and storage unverified; do not block aisles.','No permitted capacity inferred from previous events.'],'plan-stress.png')
import math
c3=[(1.55+1.50*math.cos(math.radians(-70+140*i/11)),5.20+1.35*math.sin(math.radians(-70+140*i/11))) for i in range(12)]
plan('Children activity — 12 nominal chairs',[(2.65,7.93,2.5,.85)],c3+long,['Main modules and 8 chairs temporarily relocated; storage unknown.','Family board and cabinet on W1; verify door sector.','12 children seats plus unchanged family table; concept only.'],'plan-catechesis.png')

sw=Image.new('RGB',(960,520),'#f4f1eb');d=ImageDraw.Draw(sw)
d.text((24,18),'V0.4 — provisional material palette',font=font,fill='#232323')
for i,(label,col) in enumerate([('A / limestone','#DED3BE'),('B / dusty brick','#B58C77'),('Common / medium oak','#967451'),('Common / graphite paint','#303332')]):
    x=24+(i%2)*468;y=70+(i//2)*210
    d.rounded_rectangle((x,y,x+430,y+160),radius=8,fill=col)
    if i<2:
        for j in range(1,4):
            yy=y+j*40;d.line((x,yy,x+430,yy),fill='#B7AEA0',width=2)
            step=140 if i==0 else 76
            for xx in range(x+(step//2 if j%2 else step),x+430,step):
                d.line((xx,yy-40,xx,yy),fill='#B7AEA0',width=2)
    d.text((x,y+168),label,font=font,fill='#232323')
sw.save(out/'material-palette.png')
thumbw=480; thumbh=323
sheet=Image.new('RGB',(2*thumbw,6*(thumbh+32)),'#f4f1eb');d=ImageDraw.Draw(sheet)
for i,n in enumerate(names):
    for j,v in enumerate(['A','B']):
        im=Image.open(root/('hall-v04-'+v)/(n+'.png')).convert('RGB')
        x=j*thumbw;y=i*(thumbh+32)
        d.text((x+10,y+5),v+' / '+n,font=small,fill='#222222')
        sheet.paste(im.resize((thumbw,thumbh)),(x,y+32))
sheet.save(out/'contact-sheet-AB.jpg',quality=92)
