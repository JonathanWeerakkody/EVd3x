"""Figure 1 after the TarBase identifier correction: recomputed graph/expression values, the current
research-chat answer in panel G, and the corrected target-edge count in the panel A artwork."""
import json, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, str(Path(__file__).parent))
import plot_figures_1_3_5 as f

here = Path(__file__).resolve().parent
work = here.parent
new = json.loads((work.parent / "source_data" / "tarbase_fix" / "figure_values_casefix.json").read_text())
for key in ("network", "collective", "reverse"):
    f.values[key] = new[key]

# panel A artwork: "~2.6M" target edges is now 2,541,210 rows
art = Image.open(f.here / "original_art" / "Figure_1_label_fixed.png").convert("RGB")
box = (2838, 432, 2986, 486)
colour = min((art.getpixel((x, y)) for x in range(box[0], box[2]) for y in range(box[1], box[3])), key=sum)
d = ImageDraw.Draw(art); d.rectangle(box, fill="white")
font_path = "/System/Library/Fonts/Supplemental/Arial Narrow Bold.ttf"
size = next(s for s in range(80, 20, -1) if ImageFont.truetype(font_path, s).getbbox("~2.5M")[2] <= 136)
d.text(((box[0] + box[2]) / 2, 459), "~2.5M", font=ImageFont.truetype(font_path, size), fill=colour, anchor="mm")

chat = Image.open(here / "captures" / "r2_1G.png").convert("RGB")
chat = chat.crop((0, 0, chat.width, int(chat.height * 956 / 2573)))
original_crop = f.crop


def crop(fig, rect, name, pixels=None, *a, **k):
    if name == "Figure_1_label_fixed.png":
        ax = fig.add_axes(rect); ax.imshow(art.crop(pixels), aspect="auto", interpolation="lanczos"); ax.axis("off")
    elif name == "Figure_1.png" and pixels[0] == 2288:
        f.letter(fig, .600, .240, "G", "")
        ax = fig.add_axes(rect); ax.imshow(chat, interpolation="lanczos"); ax.set_anchor("N"); ax.axis("off")
    else:
        original_crop(fig, rect, name, pixels, *a, **k)


f.crop = crop
print(f.figure1())
