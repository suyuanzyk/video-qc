"""Cover safe-zone overlay: platform badges/captions eat the edges.

Draws the danger zones on a copy of the cover so a human can verify:
key text sits in the upper area, nothing important in the bottom 15%
(where platform UI overlays), and the subject survives a thumbnail.
"""
from PIL import Image, ImageDraw

def safe_zone_overlay(cover, out, bottom_ratio=0.15, side_ratio=0.06):
    im = Image.open(cover).convert("RGB")
    w, h = im.size
    d = ImageDraw.Draw(im, "RGBA")
    d.rectangle([0, h * (1 - bottom_ratio), w, h], fill=(255, 0, 0, 90))
    d.rectangle([0, 0, w * side_ratio, h], fill=(255, 165, 0, 70))
    d.rectangle([w * (1 - side_ratio), 0, w, h], fill=(255, 165, 0, 70))
    d.line([0, h / 3, w, h / 3], fill=(0, 255, 0), width=3)
    d.text((10, h * (1 - bottom_ratio) + 6), "bottom UI zone: no key text",
           fill=(255, 255, 255))
    d.text((10, h / 3 - 20), "key text above this line", fill=(0, 255, 0))
    im.save(out, quality=90)
    return {"out": out, "size": im.size,
            "aspect": round(w / h, 3),
            "is_3_4": abs(w / h - 0.75) < 0.02}
