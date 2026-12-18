"""Estimate audio/video offset by correlating onset envelopes.

Audio envelope: per-frame RMS level (ffmpeg astats).
Video envelope: per-frame mean-luma change (ffmpeg signalstats YAVG diff),
which spikes on cuts and strong motion.
Both are binned to 10 Hz, normalized, and cross-correlated over
+/- max_lag seconds. Positive lag = audio events happen after the
matching video events (audio late). Heuristic: trust it as a flag for
human review, not as a frame-exact measurement.
"""
import math, re, subprocess

BIN = 0.1  # seconds per bin (10 Hz)

def _series(cmd, pattern):
    r = subprocess.run(cmd, capture_output=True, text=True)
    pts = []
    t = None
    for line in r.stderr.splitlines():
        m = re.search(r"pts_time:([\d.]+)", line)
        if m:
            t = float(m.group(1))
        m = re.search(pattern, line)
        if m and t is not None:
            try:
                pts.append((t, float(m.group(1))))
            except ValueError:
                pass
    return pts

def audio_envelope(path):
    pts = _series(["ffmpeg", "-i", path, "-af",
                   "asetnsamples=n=441,astats=metadata=1:reset=1,"
                   "ametadata=print:key=lavfi.astats.Overall.RMS_level",
                   "-vn", "-f", "null", "-"],
                  r"lavfi\.astats\.Overall\.RMS_level=(-?[\d.]+|-inf)")
    # dB -> linear-ish energy, floor at -60 dB
    return [(t, max(0.0, (v + 60.0) / 60.0)) for t, v in pts]

def video_envelope(path):
    pts = _series(["ffmpeg", "-i", path, "-vf",
                   "signalstats,metadata=print:key=lavfi.signalstats.YAVG",
                   "-an", "-f", "null", "-"],
                  r"lavfi\.signalstats\.YAVG=([\d.]+)")
    return [(pts[i][0], abs(pts[i][1] - pts[i - 1][1]))
            for i in range(1, len(pts))]

def _bin(pts, dur):
    n = max(1, int(dur / BIN) + 1)
    out = [0.0] * n
    for t, v in pts:
        i = int(t / BIN)
        if 0 <= i < n:
            out[i] = max(out[i], v)
    return out

def _onset(x):
    return [max(0.0, x[i] - x[i - 1]) for i in range(1, len(x))]

def correlate(a, v, max_lag_s=2.0):
    """Best lag (seconds, audio relative to video) and correlation."""
    def norm(x):
        m = sum(x) / len(x) if x else 0
        x = [i - m for i in x]
        s = math.sqrt(sum(i * i for i in x)) or 1.0
        return [i / s for i in x]
    a, v = norm(a), norm(v)
    max_lag = int(max_lag_s / BIN)
    best = (0, -2.0)
    for lag in range(-max_lag, max_lag + 1):
        s = 0.0
        for i in range(len(v)):
            j = i + lag
            if 0 <= j < len(a):
                s += v[i] * a[j]
        if s > best[1]:
            best = (lag, s)
    return round(best[0] * BIN, 2), round(best[1], 3)

def estimate_offset(path, max_lag_s=2.0):
    from .probe import probe
    dur = probe(path)["duration"]
    a = _onset(_bin(audio_envelope(path), dur))
    v = _onset(_bin(video_envelope(path), dur))
    lag, corr = correlate(a, v, max_lag_s)
    return {"lag_s": lag, "correlation": corr,
            "verdict": ("audio late" if lag > 0.15 else
                        "audio early" if lag < -0.15 else "in sync (heuristic)")}
