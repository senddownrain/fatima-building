"""Prepare the local furniture comparison and dimensioned circulation plan."""
import argparse
from pathlib import Path

from PIL import Image, ImageDraw

from compare_interiors_v9 import BG, INK, SOFT, font, place, title
from v9_continuation_layout import (BAR_FRONT, DISPLAY, DISPLAY_TRAVEL, GUEST_ROUTE,
    MODES, MODULE, P1_BENCH, P1_CHAIRS, P1_PULLED, P1_TABLE, P2_PULLED, P2_STOOLS,
    P2_TABLE, P3_CHAIR, P3_SIDE, PORTAL_END, STOCK_TRAVEL, STORAGE)

WOOD, OLIVE, OAK, DARK = "#BA9B71", "#899074", "#D7C6A7", "#30372A"
BOUNDARY = "#8E6650"
LABELS = ("P1  Банкетка и квадратный стол", "P2  Встроенная высокая посадка",
          "P3  Кресло и приставной столик")


def montage(root):
    width, height = 650, 407
    canvas = Image.new("RGB",(2080,1164),BG)
    draw = ImageDraw.Draw(canvas)
    title(draw,"Maison de Mazenod — мебельный узел","Один двусторонний модуль · две одинаковые камеры для P1, P2 и P3")
    for i, (mode,label) in enumerate(zip(MODES,LABELS)):
        x=46+i*674
        draw.text((x,160),label,fill=INK,font=font(29,serif=True))
        for n, (view,label2) in enumerate((("cafe","Вид из кафе"),("shop","Вид со стороны лавки"))):
            y=205+n*466
            draw.text((x,y),label2,fill=SOFT,font=font(19))
            place(canvas,root/f"{mode}-{view}.png",(x,y+30),(width,height))
    canvas.save(root/"comparison-P1-P2-P3.png")


def details(root):
    canvas=Image.new("RGB",(1686,717),BG)
    draw=ImageDraw.Draw(canvas)
    title(draw,"P1 — переход от портала к лавке","Выбранный узел · общий кадр и открытый ящик для запаса")
    for x,view in ((45,"overview"),(850,"detail")):
        place(canvas,root/f"P1-{view}.png",(x,158),(790,518))
    canvas.save(root/"P1-selected.png")


class Plan:
    def __init__(self,draw,x,y,scale,top):
        self.draw,self.x,self.y,self.scale,self.top=draw,x,y,scale,top

    def point(self,x,y):
        return (self.x+x*self.scale,self.y+(self.top-y)*self.scale)

    def rectangle(self,box,fill,outline=SOFT,width=2):
        x0,y0,x1,y1=box
        self.draw.rectangle((*self.point(x0,y1),*self.point(x1,y0)),
                            fill=fill,outline=outline,width=width)

    def ellipse(self,x,y,width,depth,fill,outline=SOFT):
        self.draw.ellipse((*self.point(x-width/2,y+depth/2),*self.point(x+width/2,y-depth/2)),
                          fill=fill,outline=outline,width=2)

    def line(self,a,b,fill=SOFT,width=2):
        self.draw.line((*self.point(*a),*self.point(*b)),fill=fill,width=width)

    def label(self,x,y,text,size=18,fill=INK):
        self.draw.text(self.point(x,y),text,anchor="mm",fill=fill,font=font(size))

    def dim_x(self,x0,x1,y,label):
        self.line((x0,y),(x1,y))
        for x in (x0,x1):
            self.line((x,y-.085),(x,y+.085))
        self.label((x0+x1)/2,y+.136,label,18)


def local_frame(plan,mode):
    p=plan
    p.rectangle((.0,6.12,4.08,10.38),"#F6F1E7")
    p.rectangle((0,5.98,.365,PORTAL_END),"#D2CEC2")
    p.line((.0,PORTAL_END),(1.72,PORTAL_END),width=2)
    p.rectangle((BAR_FRONT[0],6.12,4.08,BAR_FRONT[3]),WOOD)
    p.rectangle((0,8.79,.55,9.97),OAK)
    p.rectangle(DISPLAY,WOOD)
    p.rectangle(MODULE,OLIVE,DARK,3)
    p.rectangle((STORAGE[0],STORAGE[3],STORAGE[2],STORAGE[3]+STOCK_TRAVEL),None,BOUNDARY,3)
    p.rectangle((DISPLAY[0]-DISPLAY_TRAVEL,DISPLAY[1],DISPLAY[0],DISPLAY[3]),None,BOUNDARY,3)
    p.label(2.42,9.82,"Витрина")
    p.label(3.82,7.36,"Бар")
    p.dim_x(MODULE[2],BAR_FRONT[0],8.17,f"{GUEST_ROUTE*1000:.0f} мм¹")
    p.line((.15,PORTAL_END),(.15,MODULE[1]),width=2)
    p.label(.22,7.57,"1700",15)
    if mode=="P1":
        p.rectangle(P1_BENCH,OLIVE)
        p.rectangle(P1_TABLE,OAK)
        for x,y in P1_CHAIRS:
            p.ellipse(x,y,.41,.42,"#C5AD85")
        for x,y in P1_PULLED:
            p.ellipse(x,y,.53,.49,None,BOUNDARY)
        for x in (.88,1.49):
            p.ellipse(x,8.025,.53,.32,None,DARK)
        p.label(1.18,7.43,"750 × 750",17)
    if mode=="P2":
        p.rectangle(P2_TABLE,OAK)
        for x,y in P2_STOOLS:
            p.ellipse(x,y,.41,.42,"#C5AD85")
        for x,y in P2_PULLED:
            p.ellipse(x,y,.53,.49,None,BOUNDARY)
        p.label(1.20,8.08,"1240 × 530",17)
    if mode=="P3":
        p.rectangle(P3_CHAIR,OLIVE)
        p.ellipse(1.05,7.82,.54,.48,None,DARK)
        p.rectangle(P3_SIDE,OAK)
        p.label(1.04,7.40,"Одно кресло",15)
    # One standing seller and an occupied route next to active furniture.
    p.ellipse(.90,9.40,.53,.47,None,BOUNDARY)
    for y in (7.14,8.78):
        p.ellipse(2.69,y,.56,.47,None,DARK)


def overall_draw(plan):
    p=plan
    p.rectangle((0.,0.,5.73,15.),"#F6F1E7",DARK)
    p.rectangle((3.63,-5.,5.73,0.),"#F6F1E7",DARK)
    p.rectangle((-.38,1.40,0.,6.65),OAK)
    p.rectangle((0,8.75,1.35,15.),WOOD)
    p.rectangle((1.35,13.68,2.85,15.),WOOD)
    p.rectangle((-.15,1.55,.42,5.91),OLIVE)
    p.rectangle((3.54,5.77,4.3,7.79),WOOD)
    p.rectangle((5.135,5.78,5.725,7.78),WOOD)
    p.rectangle((5.165,.62,5.695,2.34),OAK)
    p.rectangle(P1_BENCH,OLIVE)
    p.rectangle(P1_TABLE,OAK)
    p.rectangle(MODULE,OLIVE,DARK,3)
    p.rectangle(DISPLAY,WOOD)
    for x,y in ((1.06,2.31),(1.06,3.73),(1.06,5.15),(4.79,3.18),(4.79,4.88)):
        p.rectangle((x-.375,y-.375,x+.375,y+.375),OAK)
    for start,end in (((4.65,-4.4),(3.55,2.1)),((3.55,2.1),(2.65,7.2)),
                      ((2.65,7.2),(3.43,11.06)),((3.43,11.06),(5.73,13.4))):
        p.line(start,end,fill="#A38B52",width=3)
    p.label(4.68,-2.5,"Коридор",13)
    p.label(3.73,13.76,"Вход из костёла",13)
    p.label(2.84,10.20,"Лавка",14)
    p.label(2.65,4.40,"Кафе",15)
    p.dim_x(0,5.73,15.38,"5730 мм")


def drawings(root):
    canvas=Image.new("RGB",(1992,1080),BG)
    draw=ImageDraw.Draw(canvas)
    title(draw,"План и рабочие габариты","Координаты из модели A2 · три сценария в одной и той же зоне")
    draw.text((48,163),"Variant A · P1",font=font(28,serif=True),fill=INK)
    overall_draw(Plan(draw,74,222,38,15.8))
    for i, (mode,label) in enumerate(zip(MODES,LABELS)):
        x=350+i*540
        draw.text((x,164),label,font=font(26,serif=True),fill=INK)
        local_frame(Plan(draw,x,218,122,10.52),mode)
        footer={
            "P1":"Два места на банкетке и два стула.\nПри выдвижении стулья заходят за линию\nторца портала по Y, в стороне от выступа.",
            "P2":"Два высоких стула со спинкой.\nПрежняя высокая посадка скрыта в P2.",
            "P3":"Одно кресло из соседней зоны чтения.\nПроход остаётся открытым, группа компактна.",
        }
        draw.multiline_text((x,768),footer[mode],font=font(21),fill=SOFT,spacing=7)
    draw.line((349,904,1942,904),fill=SOFT,width=2)
    draw.text((350,927),"¹ 1700 мм — консервативный зазор по X между краями модуля и стойки. Коричневым показаны выдвижение ящиков и рабочие места.",font=font(20),fill=INK)
    draw.text((350,969),"Круги и овалы показывают расчётные габариты сидящих и движущихся людей. Для приёмки нужны натурные размеры и пробная посадка.",font=font(20),fill=SOFT)
    canvas.save(root/"plan-dimensions.png")


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory",type=Path)
    parser.add_argument("--plan-only",action="store_true")
    args=parser.parse_args()
    root=args.directory
    drawings(root)
    if not args.plan_only:
        montage(root)
        details(root)


if __name__=="__main__":
    main()
