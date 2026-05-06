"""
Preview what an image will look like on the e-ink display after processing
and quantization to the 7-color ACeP palette.

Usage:
    python preview.py <image> [image2 ...]
    python preview.py photo.jpg --save        # also saves preview_<filename>.jpg
"""

import sys
import os
from PIL import Image, ImageEnhance, ImageOps

TARGET_WIDTH = 800
TARGET_HEIGHT = 480

# Exact palette from epd7in3f.getbuffer()
_PALETTE_COLORS = (
    0,   0,   0,    # black
    255, 255, 255,  # white
    0,   255, 0,    # green
    0,   0,   255,  # blue
    255, 0,   0,    # red
    255, 255, 0,    # yellow
    255, 128, 0,    # orange
)

def _palette_image():
    pal = Image.new("P", (1, 1))
    pal.putpalette(_PALETTE_COLORS + (0, 0, 0) * 249)
    return pal


def process(img_path):
    with Image.open(img_path) as img:
        img = ImageOps.exif_transpose(img)

        orig_w, orig_h = img.size
        orig_aspect = orig_w / orig_h
        target_aspect = TARGET_WIDTH / TARGET_HEIGHT

        if orig_aspect > target_aspect:
            new_h = TARGET_HEIGHT
            new_w = int(new_h * orig_aspect)
        else:
            new_w = TARGET_WIDTH
            new_h = int(new_w / orig_aspect)

        resized = img.resize((new_w, new_h), Image.Resampling.LANCZOS)

        left = (new_w - TARGET_WIDTH) // 2
        top = (new_h - TARGET_HEIGHT) // 2
        cropped = resized.crop((left, top, left + TARGET_WIDTH, top + TARGET_HEIGHT))

        cropped = ImageEnhance.Color(cropped).enhance(1.5)
        cropped = ImageEnhance.Contrast(cropped).enhance(1.5)

        quantized = cropped.convert("RGB").quantize(palette=_palette_image())
        return quantized.convert("RGB")


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    save = "--save" in sys.argv

    if not args:
        print("Usage: python preview.py <image> [image2 ...] [--save]")
        sys.exit(1)

    for path in args:
        if not os.path.isfile(path):
            print(f"File not found: {path}")
            continue

        print(f"Processing: {path}")
        result = process(path)

        if save:
            name, ext = os.path.splitext(os.path.basename(path))
            out_path = os.path.join(os.path.dirname(path) or ".", f"preview_{name}.jpg")
            result.save(out_path)
            print(f"Saved: {out_path}")

        result.show()
