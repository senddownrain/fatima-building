from pathlib import Path
from PIL import Image, ImageOps, ImageDraw, ImageFont
import sys
root,out,prior=map(Path,sys.argv[1:]);out.mkdir(parents=True,exist_ok=True)
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',20)
bg='#f4f1eb'; fg='#242621'
def sheet(rows,name):
    w,h=720,480
    cols=max(len(r) for r in rows)
    c=Image.new('RGB',(cols*w,len(rows)*(h+44)),bg);d=ImageDraw.Draw(c)
    for i,row in enumerate(rows):
        for j,(label,path) in enumerate(row):
            x=j*w;y=i*(h+44);d.text((x+10,y+9),label,font=font,fill=fg)
            try:
                with Image.open(path) as src:
                    im=ImageOps.contain(src.convert('RGB'),(w-12,h),Image.Resampling.LANCZOS)
                c.paste(im,(x+(w-im.width)//2,y+38+(h-im.height)//2))
            except (OSError,ValueError) as e:
                d.text((x+14,y+60),'Source image unavailable',font=font,fill=fg)
                print('Unavailable:',path,e)
    c.save(out/name,quality=94)
sheet([[('Day / Active',root/'C1-day.png'),('Evening / Family',root/'C1-evening.png')]],'day-evening.jpg')
sheet([[('V0.6 A / C1 actual artifact',prior/'C1-day.png'),('V0.7 / C1',root/'C1-day.png')],[('V0.6 A / portal',prior/'C4-day.png'),('V0.7 / portal, evening',root/'C4-portal.png')],[('V0.6 A / workshop',prior/'C6-day.png'),('V0.7 / workshop',root/'workshop-detail.png')]],'V06A-V07-materials-and-workshop.jpg')
sheet([[('Gallery',root/'C3-gallery.png'),('Family zone',root/'C5-family.png')],[('Workshop activity',root/'workshop-activity.png'),('Reverse view',root/'C2-day.png')]],'V07-details.jpg')
