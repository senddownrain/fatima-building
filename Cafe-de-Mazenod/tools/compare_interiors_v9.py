"""Assemble the paired V9 renders and the dimensioned bar study."""
import argparse
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps

VIEWS = {
    "01-church-entry": "Вход из костёла",
    "02-retreat-entry": "Вход из реколлекционного дома",
    "03-portal": "Портал и банкетка",
    "04-parish-history": "История прихода",
    "05-bar": "Кофейная станция",
    "06-shop-library": "Лавка и библиотека",
    "07-tall-hall": "Высокий холл",
    "08-high-seating": "Высокая посадка",
    "09-youth": "Молодёжная зона",
    "10-evening": "Вечерний свет",
    "11-plan": "План сверху",
    "12-bar-plan": "Рабочая поверхность",
}
SHEETS = {
    "01-interior": ("03-portal", "04-parish-history", "05-bar", "06-shop-library"),
    "02-approaches": ("01-church-entry", "02-retreat-entry", "07-tall-hall", "08-high-seating"),
    "03-modes": ("09-youth", "10-evening", "12-bar-plan", "11-plan"),
}
BG, INK, SOFT = "#F0EBDF", "#282D23", "#646756"


def font(size, serif=False):
    family = ("georgia.ttf", "DejaVuSerif.ttf") if serif else ("segoeui.ttf", "DejaVuSans.ttf")
    for candidate in family:
        try:
            return ImageFont.truetype(candidate, size)
        except OSError:
            continue
    return ImageFont.load_default(size)


def title(draw, name, subtitle):
    draw.text((43, 30), name, fill=INK, font=font(54, serif=True))
    draw.text((46, 103), subtitle, fill=SOFT, font=font(25))


def place(canvas, path, position, size):
    with Image.open(path) as source:
        source.load()
        contained = ImageOps.contain(source.convert("RGB"), size, Image.Resampling.LANCZOS)
        x, y = position
        canvas.paste(contained, (x + (size[0]-contained.width)//2, y))


def compare(root, target, key, views):
    wide, short = 775, 435
    rows = [810 if view == "11-plan" else short for view in views]
    canvas = Image.new("RGB", (1664, 195 + sum(rows) + len(rows)*67), BG)
    draw = ImageDraw.Draw(canvas)
    title(draw, "Café de Mazenod — Interior V9", "Один план Variant A · одинаковые камеры внутри каждой пары")
    for variant, name, x in (("A1", "French Stone & Oak", 46), ("A2", "Maison de Mazenod", 843)):
        draw.text((x, 151), f"{variant}   {name}", fill=INK, font=font(32, serif=True))
    y = 206
    for view, height in zip(views, rows):
        draw.text((46, y), VIEWS[view], fill=SOFT, font=font(23))
        y += 33
        for variant, x in (("A1", 46), ("A2", 843)):
            place(canvas, root / variant / f"{view}.png", (x, y), (wide, height))
        y += height + 34
    canvas.save(target / f"{key}.png")


def concept_pair(root, target):
    paths = [root / "concepts" / filename for filename in
             ("A1-French-Stone-and-Oak.png", "A2-Maison-de-Mazenod.png")]
    if not all(path.exists() for path in paths):
        return
    canvas = Image.new("RGB", (1700, 813), BG)
    draw = ImageDraw.Draw(canvas)
    title(draw, "Café de Mazenod — художественные концепции",
          "Одинаковые исходные ракурсы V8 · портал, галерея, бар, лавка")
    for path, label, x in zip(paths, ("A1  French Stone & Oak", "A2  Maison de Mazenod"), (46, 861)):
        draw.text((x, 147), label, fill=INK, font=font(29, serif=True))
        place(canvas, path, (x, 188), (793, 602))
    canvas.save(target / "00-concepts.png")


def stair_reference(root, target):
    source = root.parent / "v8-reference"
    views = (source / "local-01-shop-open.png", source / "local-02-shop-full-height.png")
    if not all(path.exists() for path in views):
        return
    canvas = Image.new("RGB", (1700, 820), BG)
    draw = ImageDraw.Draw(canvas)
    title(draw, "Переход к лестнице и лавке", "Пара из V8 · одна камера и два способа зонирования")
    for path, label, x in zip(views, ("Открытый проход — выбран для V9", "Реечный экран до перекрытия"), (46, 861)):
        draw.text((x, 151), label, fill=INK, font=font(28, serif=True))
        place(canvas, path, (x, 195), (793, 596))
    canvas.save(target / "05-stair-reference-v8.png")


def bar_diagram(target):
    canvas = Image.new("RGB", (1680, 1210), BG)
    draw = ImageDraw.Draw(canvas)
    title(draw, "Кофейная станция", "Variant A · вид сверху · размеры модели в миллиметрах")
    scale = .465
    x0, y0 = 155, 268
    front, aisle, rear = 760, 835, 590
    xmin_rear = front + aisle

    def xy(x, y):
        return x0+x*scale, y0+y*scale

    def rect(x, y, w, h, fill, line=INK, width=2):
        draw.rectangle((*xy(x, y), *xy(x+w, y+h)), fill=fill, outline=line, width=width)

    def center(x, y, value, size=21, fill=INK):
        draw.multiline_text(xy(x, y), value, fill=fill, font=font(size), anchor="mm", align="center")

    rect(0, 0, front, 1950, "#C6A581")
    rect(0, 0, 260, 1950, "#9A7959")
    rect(front, 1270, 546, 670, "#C6A581")
    rect(xmin_rear, 0, rear, 1950, "#CCBCA5")
    rect(xmin_rear, 129, 10, 464, "#30342A")
    rect(xmin_rear+62, 186, 408, 300, "#9EA29A")
    rect(xmin_rear+112, 731, 284, 210, "#A09B88")
    rect(xmin_rear+94, 1030, 213, 224, "#A79C82")
    rect(xmin_rear+119, 1374, 320, 348, "#9EA29A")
    draw.line((*xy(xmin_rear-464, 129), *xy(xmin_rear, 129)), fill="#8A5438", width=5)
    for p in range(0, 464, 22):
        draw.line((*xy(xmin_rear-464+p, 254), *xy(xmin_rear-452+p, 254)), fill="#8A5438", width=2)
    center(440, 346, "Гостевая\nстойка", 26)
    center(1055, 616, "Рабочий проход", 23)
    center(1123, 812, "835 мм", 29)
    center(xmin_rear+266, 337, "Oscar II\n300 × 408", 18)
    center(xmin_rear+264, 838, "Кофемолка", 19)
    center(xmin_rear+212, 1143, "Темпер /\nнок-бокс", 17)
    center(xmin_rear+276, 1547, "Мойка", 20)
    center(1033, 1615, "Короткий\nвозврат V8", 21)
    for end, start, label in ((760, 0, "760"), (1595, 760, "835"), (2185, 1595, "590")):
        for x in (start, end):
            draw.line((*xy(x, -94), *xy(x, 0)), fill=SOFT, width=2)
        draw.line((*xy(start, -88), *xy(end, -88)), fill=SOFT, width=2)
        center((start + end)/2, -143, label, 26)
    draw.line((*xy(-110, 0), *xy(-110, 1950)), fill=SOFT, width=2)
    draw.line((*xy(-135, 0), *xy(-72, 0)), fill=SOFT, width=2)
    draw.line((*xy(-135, 1950), *xy(-72, 1950)), fill=SOFT, width=2)
    draw.text(xy(-304, 944), "1950", fill=SOFT, font=font(25))
    for offset, label, detail in (
        (0, "Холодильник под кофемашиной", "Открытая на 90° дверца оставляет\nпримерно 350–375 мм до стойки."),
        (205, "Компактная машина", "Глубина корпуса 408 мм. Нижняя\nполка поднята до 1590 мм."),
        (409, "Вода и обслуживание", "Фильтр и слив в тумбе мойки.\nПодключения и сервисные зазоры\nзависят от выбранной техники."),
        (618, "Сценарий работы", "Один бариста в проходе. Второй\nсотрудник может выдавать заказы\nс гостевой стороны."),
    ):
        draw.text((1220, 275+offset), label, fill=INK, font=font(26, serif=True))
        draw.multiline_text((1220, 322+offset), detail, fill=SOFT, font=font(23), spacing=8)
    canvas.save(target / "04-bar-layout.png")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("directory", type=Path)
    p.add_argument("--concepts-only", action="store_true")
    args = p.parse_args()
    root = args.directory
    target = root / "comparisons"
    target.mkdir(parents=True, exist_ok=True)
    bar_diagram(target)
    concept_pair(root, target)
    stair_reference(root, target)
    if not args.concepts_only:
        for key, views in SHEETS.items():
            compare(root, target, key, views)


if __name__ == "__main__":
    main()
