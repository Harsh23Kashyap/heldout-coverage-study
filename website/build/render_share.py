"""Draws public/share.jpg (1200 x 630): the coverage ruler of the first screen, from claims.json values only."""
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
claims = {c["id"]: c for c in json.loads((ROOT.parent / "claims.json").read_text())["claims"]}

SERIF = str(ROOT / "node_modules/@fontsource/instrument-serif/files/instrument-serif-latin-400-normal.woff")
SANS = str(ROOT / "node_modules/@fontsource-variable/instrument-sans/files/instrument-sans-latin-wght-normal.woff2")
PAPER, INK, MUTED, MOSS, OCHRE, SLATE, SURFACE = "#f7f6f2", "#26261f", "#5d5c52", "#4d6b2f", "#a3600a", "#2f6aa8", "#ecebe4"

rows = [
    ("Paper, Table 7: its test rows, 5 seeds", 96.2, 91.7, OCHRE),
    ("Rebuild: 111 untouched rows, Savage corruption", 94.76, 92.23, OCHRE),
    ("Rebuild: 111 untouched rows, random-column control", 94.76, 92.91, SLATE),
]
# each value must appear in the text of a claim, so the image shows nothing claims.json lacks
text = " ".join(c["text"] for c in claims.values())
for _, a, b, _ in rows:
    for v in (a, b):
        assert f"{v}" in text, v

img = Image.new("RGB", (1200, 630), PAPER)
d = ImageDraw.Draw(img)
title = ImageFont.truetype(SERIF, 64)
label = ImageFont.truetype(SANS, 22)
small = ImageFont.truetype(SANS, 20)
d.text((64, 56), "Savage's coverage drop, checked on held-out rows", font=title, fill=INK)
d.text((64, 140), "Split CP, alpha 0.05, Diabetes data. Coverage in percent.", font=label, fill=MUTED)

x0, x1, lo, hi = 64, 1136, 88.0, 98.0
X = lambda v: x0 + (v - lo) / (hi - lo) * (x1 - x0)
d.rounded_rectangle((40, 200, 1160, 590), radius=16, fill=SURFACE)
top, step = 250, 104
for v in range(88, 99, 2):
    d.text((X(v), 552), str(v), font=small, fill=MUTED, anchor="mm")
d.line((X(95), 224, X(95), 530), fill=MOSS, width=3)
d.text((X(95) + 10, 226), "95% target", font=small, fill=INK)
for k, (name, a, b, col) in enumerate(rows):
    y = top + k * step
    d.text((x0, y), name, font=label, fill=INK)
    yy = y + 48
    d.line((X(b), yy, X(a), yy), fill=col, width=4)
    for v, c in ((a, INK), (b, col)):
        d.ellipse((X(v) - 9, yy - 9, X(v) + 9, yy + 9), fill=c, outline=SURFACE, width=2)
    for v, anchor, dx in ((a, "lm", 16), (b, "rm", -16)):
        box = d.textbbox((X(v) + dx, yy), f"{v}", font=small, anchor=anchor)
        d.rectangle((box[0] - 4, box[1] - 2, box[2] + 4, box[3] + 2), fill=SURFACE)  # halo so the target line never crosses a value
        d.text((X(v) + dx, yy), f"{v}", font=small, fill=INK, anchor=anchor)
out = ROOT / "public" / "share.jpg"
img.save(out, "JPEG", quality=88, optimize=True)
print("wrote", out.relative_to(ROOT.parent), out.stat().st_size, "bytes")
