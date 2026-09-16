"""Render the code-native SVG logo into PNG/ICO browser and home-screen icons.

Requires: pip install cairosvg Pillow
The SVG is the editable source; there are no external fonts or image assets.
"""
from io import BytesIO
from pathlib import Path

import cairosvg
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
IMAGES = ROOT / "images"
SOURCE = IMAGES / "favicon.svg"


def main():
    # Render once at high resolution, then downsample for clean 16px edges.
    raster = cairosvg.svg2png(url=str(SOURCE), output_width=1024, output_height=1024)
    master = Image.open(BytesIO(raster)).convert("RGBA")
    for size, name in [(16, "favicon-16x16.png"), (32, "favicon-32x32.png"),
                       (180, "apple-touch-icon.png"), (192, "icon-192.png"),
                       (512, "icon-512.png"), (144, "mstile-144x144.png"),
                       (150, "mstile-150x150.png")]:
        icon = master.resize((size, size), Image.Resampling.LANCZOS)
        if size >= 144:
            background = Image.new("RGBA", icon.size, "#f3f8f7")
            background.alpha_composite(icon)
            icon = background.convert("RGB")
        icon.save(IMAGES / name)
    # Root fallback covers browsers that request /favicon.ico automatically.
    master.save(ROOT / "favicon.ico", format="ICO", sizes=[(16, 16), (32, 32), (48, 48), (64, 64)])
    print("Generated SVG-derived favicon variants and root favicon.ico.")


if __name__ == "__main__":
    main()
