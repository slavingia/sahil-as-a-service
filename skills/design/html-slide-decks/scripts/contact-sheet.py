"""Tile screenshots into one labelled contact sheet so one vision call checks many.
usage: W=380 COLS=5 python3 contact-sheet.py out.png a.png b.png ...
Write out.png under $HOME (vision tool can't read /tmp on macOS)."""
import os, sys
from PIL import Image, ImageDraw, ImageFont

out, files = sys.argv[1], sys.argv[2:]
W, cols = int(os.environ.get("W", "380")), int(os.environ.get("COLS", "5"))
ims = []
for f in files:
    im = Image.open(f).convert("RGB")
    ims.append((os.path.basename(f), im.resize((W, int(im.height * W / im.width)))))
H = max(i.height for _, i in ims) + 34
sheet = Image.new("RGB", (cols * (W + 16), -(-len(ims) // cols) * H), "#888")
d = ImageDraw.Draw(sheet)
try:
    font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 22)
except Exception:
    font = None
for k, (name, im) in enumerate(ims):
    x, y = (k % cols) * (W + 16), (k // cols) * H
    d.text((x + 4, y + 4), f"{k+1}. {name}", fill="black", font=font)
    sheet.paste(im, (x, y + 32))
sheet.save(out)
print(out, sheet.size)
