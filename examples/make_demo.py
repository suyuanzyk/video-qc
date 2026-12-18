"""Generate a synthetic clip and run the mechanical gates on it.

Usage: python examples/make_demo.py [outdir]
No real footage: white flashes at 1/3/5s, beeps 0.4s after each flash,
so the offset estimator should report roughly +0.4s (audio late).
"""
import os, subprocess, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from video_qc import probe, contact, offset

def main(outdir="demo-out"):
    os.makedirs(outdir, exist_ok=True)
    clip = os.path.join(outdir, "demo.mp4")
    subprocess.run([
        "ffmpeg", "-y", "-v", "error",
        "-f", "lavfi", "-i",
        "color=0x404040:size=640x360:rate=30:duration=6.5,"
        "drawbox=x=0:y=0:w=iw:h=ih:color=white:t=fill:"
        "enable='between(t,1,1.2)+between(t,3,3.2)+between(t,5,5.2)'",
        "-f", "lavfi", "-i",
        "aevalsrc='0.03*sin(2*PI*220*t)+0.8*sin(2*PI*880*t)*"
        "(between(t,1.4,1.6)+between(t,3.4,3.6)+between(t,5.4,5.6))'"
        ":s=44100:d=6.5",
        "-shortest", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac",
        clip], check=True)
    print("probe:", probe.check(clip)["gates"])
    print("contact:", contact.contact_sheet(
        clip, os.path.join(outdir, "contact.jpg")))
    print("offset (expect ~+0.4s audio late):", offset.estimate_offset(clip))

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "demo-out")
