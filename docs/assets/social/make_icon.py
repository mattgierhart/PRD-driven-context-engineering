"""Generate the plugin directory icon (1024x1024 PNG): a page that holds a small knowledge graph.

Usage: python3 docs/assets/social/make_icon.py [out.png]
Requires Pillow. Colors match make_card.py. The directory takes a square PNG of 512 to 2048 px under 2 MB
and may read it only once, at the first save or submission, so settle the design before submitting.
"""
from pathlib import Path
import sys

from PIL import Image, ImageDraw

PAPER, INK, OCHRE = (0xF4, 0xEF, 0xE3), (0x14, 0x12, 0x0E), (0xC9, 0x9F, 0x3A)
SIZE, SCALE = 1024, 4  # drawn at 4x, then reduced for smooth edges
ROOT = Path(__file__).resolve().parents[3]
out = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "plugins/prd-ce/.claude-plugin/icon.png"


def s(*values: float) -> tuple[int, ...]:
    return tuple(int(v * SCALE) for v in values)


img = Image.new("RGB", s(SIZE, SIZE), INK)
draw = ImageDraw.Draw(img)

# Page with a folded corner.
left, top, right, bottom, fold = 232, 152, 792, 872, 150
draw.polygon(
    [s(left, top), s(right - fold, top), s(right, top + fold), s(right, bottom), s(left, bottom)],
    fill=PAPER,
)
draw.polygon([s(right - fold, top), s(right, top + fold), s(right - fold, top + fold)], fill=OCHRE)

# Graph: one source-of-truth node linked to four others.
hub = (512, 560)
nodes = [(362, 420), (662, 440), (372, 730), (656, 736)]
for node in nodes:
    draw.line([s(*hub), s(*node)], fill=INK, width=s(22)[0])
for x, y in nodes:
    draw.ellipse(s(x - 46, y - 46, x + 46, y + 46), fill=INK)
x, y = hub
draw.ellipse(s(x - 92, y - 92, x + 92, y + 92), fill=INK)
draw.ellipse(s(x - 66, y - 66, x + 66, y + 66), fill=OCHRE)

img = img.resize((SIZE, SIZE), Image.LANCZOS)
img.save(out, optimize=True)
print("wrote", out, img.size)
