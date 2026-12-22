"""Update the counts drawn inside Supplementary Figures S1 and S5 after the TarBase identifier correction.
Only the affected numbers are redrawn on the submitted images; the layout is unchanged.
Usage: python patch_si_counts.py SUPPLEMENT.docx OUT_DIR   (SUPPLEMENT is the R1 clean Supplementary Information)"""
import io
import os
import sys
import zipfile
from pathlib import Path

import matplotlib
from PIL import Image, ImageDraw, ImageFont

docx, out = sys.argv[1], Path(sys.argv[2])
BOLD = os.path.join(matplotlib.get_data_path(), "fonts/ttf/DejaVuSans-Bold.ttf")


def load(name):
    with zipfile.ZipFile(docx) as z:
        raw = Image.open(io.BytesIO(z.read(f"word/media/{name}")))
        return raw.convert("RGB"), raw.info.get("dpi", (600, 600))


def font_for(text, height):
    for size in range(100, 10, -1):
        f = ImageFont.truetype(BOLD, size)
        b = f.getbbox(text)
        if b[3] - b[1] <= height:
            return f


# Figure S1B: miRNA_targets_scored 2.6M -> 2.5M
im, dpi = load("image18.png")
px, d = im.load(), ImageDraw.Draw(im)
dark = [(x, y) for x in range(1150, 1270) for y in range(1770, 1830) if max(px[x, y]) < 60]
x0, x1 = min(p[0] for p in dark), max(p[0] for p in dark)
y0, y1 = min(p[1] for p in dark), max(p[1] for p in dark)
d.rectangle((x0 - 2, y0 - 3, x1 + 3, y1 + 3), fill="white")
f = font_for("2.5M", y1 - y0 + 1)
b = f.getbbox("2.5M")
d.text((x0 - b[0], y0 - b[1]), "2.5M", font=f, fill="black")
im.save(out / "Figure_S1_R2.png", dpi=dpi)

# Figure S5D: relationships 161 -> 154, EV-supported nodes 81 -> 80
im, dpi = load("image13.png")
px, d = im.load(), ImageDraw.Draw(im)
for cx, cy, new in [(1655, 336, "154"), (411, 880, "80")]:
    cx, cy = cx + im.width // 2, cy + im.height // 2
    fill = px[cx, cy - 55]
    white = [(x, y) for x in range(cx - 70, cx + 71) for y in range(cy - 35, cy + 36) if min(px[x, y]) > 235]
    x0, x1 = min(p[0] for p in white), max(p[0] for p in white)
    y0, y1 = min(p[1] for p in white), max(p[1] for p in white)
    d.rectangle((x0 - 5, y0 - 5, x1 + 5, y1 + 5), fill=fill)
    d.text((cx, cy), new, font=font_for(new, y1 - y0 + 1), fill="white", anchor="mm")
im.save(out / "Figure_S5_R2.png", dpi=dpi)
