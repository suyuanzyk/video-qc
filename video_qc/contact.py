"""Contact sheet: extract frames on a grid with timestamp labels.

Per-segment review is the core human gate for AI video: one sheet per
segment lets a reviewer check character identity, who is speaking, and
whether mouths move only for the speaker, at a glance.
"""
import os, subprocess, tempfile
from PIL import Image, ImageDraw

def contact_sheet(path, out, cols=4, rows=3, start=0.0, end=None, thumb_w=320):
    """Sample cols*rows frames evenly in [start, end] and tile them."""
    if end is None:
        from .probe import probe
        end = probe(path)["duration"]
    n = cols * rows
    times = [start + (end - start) * (i + 0.5) / n for i in range(n)]
    thumbs = []
    with tempfile.TemporaryDirectory() as td:
        for i, t in enumerate(times):
            fp = os.path.join(td, f"f{i}.jpg")
            subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", path,
                            "-frames:v", "1", "-vf", f"scale={thumb_w}:-2", fp],
                           check=True)
            im = Image.open(fp).convert("RGB")
            d = ImageDraw.Draw(im)
            label = f"{t:.1f}s"
            d.rectangle([0, 0, 8 + 7 * len(label), 18], fill=(0, 0, 0))
            d.text((4, 3), label, fill=(255, 255, 0))
            thumbs.append(im)
    w, h = thumbs[0].size
    sheet = Image.new("RGB", (cols * w, rows * h), (32, 32, 32))
    for i, im in enumerate(thumbs):
        sheet.paste(im, ((i % cols) * w, (i // cols) * h))
    sheet.save(out, quality=88)
    return {"out": out, "frames": n, "times": [round(t, 2) for t in times],
            "size": sheet.size}
