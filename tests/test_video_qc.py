import os, subprocess, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from video_qc import offset, report

def test_correlate_finds_lag():
    v = [0.0] * 100; v[10] = 1.0; v[50] = 1.0
    a = [0.0] * 100; a[14] = 1.0; a[54] = 1.0  # audio 4 bins = 0.4s late
    lag, corr = offset.correlate(a, v)
    assert lag == 0.4 and corr > 0.9

def test_correlate_in_sync():
    x = [0.0] * 100; x[20] = 1.0; x[60] = 1.0
    lag, _ = offset.correlate(x, x)
    assert lag == 0.0

def test_report_has_gates():
    md = report.make_report("demo", [("seg1", 0, 2.5), ("seg2", 2.5, 8)])
    assert "seg1 (0.0-2.5s)" in md and "Publish gate" in md
    assert md.count("- [ ]") == 2 * len(report.SEGMENT_CHECKS) + len(report.PUBLISH_CHECKS)

def test_synthetic_clip(tmp_path=None):
    import tempfile
    td = tempfile.mkdtemp()
    clip = os.path.join(td, "t.mp4")
    subprocess.run(["ffmpeg", "-y", "-v", "error",
                    "-f", "lavfi", "-i", "testsrc2=size=320x180:rate=30:duration=4",
                    "-f", "lavfi", "-i", "sine=frequency=660:duration=4",
                    "-shortest", "-c:v", "libx264", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", clip], check=True)
    from video_qc import probe, contact
    res = probe.check(clip)
    assert res["gates"]["has_video"] and res["gates"]["has_audio"]
    sheet = contact.contact_sheet(clip, os.path.join(td, "c.jpg"))
    assert sheet["frames"] == 12 and os.path.getsize(sheet["out"]) > 0

if __name__ == "__main__":
    test_correlate_finds_lag(); test_correlate_in_sync()
    test_report_has_gates(); test_synthetic_clip()
    print("all tests passed")
