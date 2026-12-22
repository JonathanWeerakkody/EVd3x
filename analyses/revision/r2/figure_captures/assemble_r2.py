"""Figures 2, 5 and 6 on the submitted canvas sizes and panel positions, from captures of the corrected site.

Captures (captures/) come from captures/capture_slots.mjs, which sizes the browser window for each slot.
Panels 2C, 2E and 6D are cropped from the submitted art.
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

Image.MAX_IMAGE_PIXELS = None
here = Path(__file__).resolve().parent
R1 = here.parents[2] / "revision_2026-11" / "source_data" / "recalculation"
root = here.parents[1]
cap = here / "captures"
r1cap = R1 / "captures"
FONT = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"


def original(n, box):
    im = Image.open(here.parents[2] / f"Figure {n}.png").convert("RGB")
    w, h = im.size
    return im.crop((int(box[0] * w), int(box[1] * h), int(box[2] * w), int(box[3] * h)))


def load(name, box=None):
    im = Image.open(name if str(name).startswith("/") else cap / name).convert("RGBA")
    flat = Image.new("RGB", im.size, "white")
    flat.paste(im, mask=im.getchannel("A"))
    return flat.crop(box) if box else flat


def trim(im, pad=12):
    """Remove surrounding near-white margin."""
    mask = im.convert("L").point(lambda v: 255 if v < 244 else 0)
    box = mask.getbbox()
    if not box:
        return im
    return im.crop((max(box[0] - pad, 0), max(box[1] - pad, 0), min(box[2] + pad, im.width), min(box[3] + pad, im.height)))


def to_aspect(im, aspect):
    """Cut rows from the bottom (lists and tables) so the panel has the slot's width/height ratio."""
    height = int(round(im.width / aspect))
    return im.crop((0, 0, im.width, min(height, im.height)))


def compose(number, size, panels, letters):
    W, H = size
    canvas = Image.new("RGB", size, "white")
    report = []
    for key, (art, box, mode) in panels.items():
        x0, y0, x1, y1 = (int(box[0] * W), int(box[1] * H), int(box[2] * W), int(box[3] * H))
        sw, sh = x1 - x0, y1 - y0
        if mode == "cut":
            art = to_aspect(art, sw / sh)
        scale = min(sw / art.width, sh / art.height)
        art = art.resize((int(art.width * scale), int(art.height * scale)), Image.LANCZOS)
        canvas.paste(art, (x0 + (sw - art.width) // 2, y0))
        report.append(f"{key}:{art.width / sw:.0%}x{art.height / sh:.0%}")
    draw = ImageDraw.Draw(canvas)
    font = ImageFont.truetype(FONT, int(W * 0.0215))
    for key, (x, y) in letters.items():
        draw.text((int(x * W), int(y * H)), key, font=font, fill="black")
    bottom = canvas.convert("L").point(lambda v: 255 if v < 244 else 0).getbbox()[3]
    canvas = canvas.crop((0, 0, W, min(H, bottom + int(W * .008))))
    out = root / "source_data" / "figures" / f"Figure_{number}_R2.png"
    canvas.save(out, dpi=(1000, 1000), optimize=True)
    canvas.save(out.with_suffix(".pdf"), resolution=1000)
    print(f"Figure {number}", " ".join(report))



# Figure 6 (R2): panels A, B and D recaptured with pickers, buttons and status text removed and larger labels;
# panel C is the R1 capture (already legible). Canvas and slots as submitted.
compose(6, (7534, 6239), {
    "A": (trim(load("r2_6A.png")), (.026, .002, .546, .330), "fit"),
    "B": (trim(load("r2_6B.png")), (.575, .004, .998, .330), "fit"),
    "C": (trim(load(r1cap / "s6C.png")), (.026, .356, .546, .998), "fit"),
    "D": (trim(load("r2_6D.png"), 2), (.575, .356, .998, .998), "fit"),
}, {"A": (.001, .001), "B": (.549, .001), "C": (.001, .352), "D": (.549, .352)})

# Figure 2 (R2): B and D recaptured with larger text (D drops the duplicate Source column; badges above give sources).
_b = load("r2_2B.png")
# description (clamped to six lines in the capture), identifiers and the collection bridge
_b2 = trim(_b.crop((0, 0, _b.width, 2600)))
compose(2, (7418, 8108), {
    "A": (trim(load(r1cap / "s2A.png")), (.026, .004, .486, .236), "fit"),
    "B": (_b2, (.522, .016, .996, .382), "fit"),
    "C": (trim(load("r2_2C.png"), 4), (.020, .240, .478, .600), "fit"),
    "D": (load("r2_2D.png"), (.524, .392, .996, .758), "cut"),
    "E": (original(2, (.024, .612, .497, .998)), (.026, .612, .497, .998), "fit"),
    "F": (trim(load(r1cap / "s2F.png")), (.524, .775, .996, .998), "fit"),
}, {"A": (.001, .003), "B": (.497, .012), "C": (.001, .247), "D": (.497, .390), "E": (.001, .610), "F": (.497, .772)})

# Figure 5 (R2): C recaptured with larger text (table and pair matrix); D without the filter controls.
_t = load("r2_5Ctable.png"); table, heat = trim(_t.crop((0, 0, _t.width, _t.height - 16))), trim(load("r2_5Cheat.png"))  # drop the partly scrolled seventh row
heat = heat.resize((table.width, int(heat.height * table.width / heat.width)), Image.LANCZOS)
both = Image.new("RGB", (table.width, table.height + heat.height + 60), "white")
both.paste(table, (0, 0)); both.paste(heat, (0, table.height + 60))
_a = load(r1cap / "s5A.png")
# R1 capture of the Oligodendrocytes -> Microglial Cells pairs (values as reported); filter controls removed
_s = load(r1cap / "s5D.png"); _d5 = Image.new("RGB", (_s.width, _s.height - 315), "white")
_d5.paste(_s.crop((0, 0, _s.width, 100)), (0, 0)); _d5.paste(_s.crop((0, 415, _s.width, _s.height)), (0, 100)); _d5 = trim(_d5)
compose(5, (7354, 9302), {
    "A": (trim(_a.crop((0, 112, _a.width, _a.height - 135))), (.028, .002, .486, .545), "fit"),
    "B": (trim(load(r1cap / "s5B.png")), (.518, .004, .997, .180), "fit"),
    "C": (both, (.518, .190, .997, .545), "fit"),
    "D": (_d5, (.028, .560, .997, .998), "fit"),
}, {"A": (.001, .001), "B": (.494, .001), "C": (.494, .186), "D": (.001, .557)})
