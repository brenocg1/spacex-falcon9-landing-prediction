"""Crop dashboard screenshots to the relevant chart regions for slide readability."""
from __future__ import annotations

from pathlib import Path

from PIL import Image

ASSETS = Path(__file__).resolve().parent / "presentation-assets"

# Source screenshots are 2400x1350 (browser at 1.25 device scale).
CROPS = {
    # title + dropdown + pie chart
    "shot_dash_all_sites": ("dash_view_all_sites.png", (0, 20, 2400, 720)),
    "shot_dash_best_site": ("dash_view_best_site.png", (0, 20, 2400, 720)),
    # payload slider + scatter chart
    "shot_dash_scatter": ("dash_view_scatter.png", (0, 640, 2400, 1290)),
}

for src, (dst, box) in CROPS.items():
    with Image.open(ASSETS / f"{src}.png") as im:
        cropped = im.crop(box)
        cropped.save(ASSETS / dst)
        print(dst, cropped.size, "ratio", round(cropped.size[0] / cropped.size[1], 2))
print("DONE")
