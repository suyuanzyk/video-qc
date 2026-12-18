"""Probe a video file: streams, duration mismatch, black frames, silence."""
import json, re, subprocess

def _run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)

def probe(path):
    r = _run(["ffprobe", "-v", "quiet", "-print_format", "json",
              "-show_format", "-show_streams", path])
    if r.returncode != 0:
        raise RuntimeError(f"ffprobe failed: {r.stderr.strip()[:300]}")
    data = json.loads(r.stdout)
    v = next((s for s in data["streams"] if s["codec_type"] == "video"), None)
    a = next((s for s in data["streams"] if s["codec_type"] == "audio"), None)
    out = {"file": path, "duration": float(data["format"].get("duration", 0))}
    if v:
        fps = v.get("avg_frame_rate", "0/1")
        num, den = (fps.split("/") + ["1"])[:2]
        out["video"] = {"codec": v["codec_name"], "width": v["width"],
                        "height": v["height"],
                        "fps": round(int(num) / max(int(den), 1), 2),
                        "duration": float(v.get("duration", 0))}
    if a:
        out["audio"] = {"codec": a["codec_name"],
                        "sample_rate": int(a.get("sample_rate", 0)),
                        "duration": float(a.get("duration", 0))}
    if v and a:
        out["av_duration_diff_s"] = round(
            abs(out["video"]["duration"] - out["audio"]["duration"]), 3)
    return out

def black_segments(path, min_dur=0.2, pix_th=0.10):
    """Return [(start, end), ...] of near-black segments via ffmpeg blackdetect."""
    r = _run(["ffmpeg", "-i", path, "-vf",
              f"blackdetect=d={min_dur}:pix_th={pix_th}", "-an", "-f", "null", "-"])
    return [(float(m.group(1)), float(m.group(2))) for m in
            re.finditer(r"black_start:([\d.]+) black_end:([\d.]+)", r.stderr)]

def silence_segments(path, noise_db=-40, min_dur=0.5):
    """Return [(start, end), ...] of silent segments via ffmpeg silencedetect."""
    r = _run(["ffmpeg", "-i", path, "-af",
              f"silencedetect=noise={noise_db}dB:d={min_dur}", "-vn", "-f", "null", "-"])
    starts = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", r.stderr)]
    ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", r.stderr)]
    return list(zip(starts, ends))

def check(path):
    """Run all mechanical gates; return dict with pass/fail per gate."""
    info = probe(path)
    blacks = black_segments(path)
    silences = silence_segments(path)
    silent_total = sum(e - s for s, e in silences)
    gates = {
        "has_video": "video" in info,
        "has_audio": "audio" in info,
        "av_duration_match": info.get("av_duration_diff_s", 99) <= 0.5,
        "no_black_segments": len(blacks) == 0,
        "silence_ratio_ok": (silent_total / info["duration"] <= 0.5
                             if info["duration"] else False),
    }
    return {"info": info, "black_segments": blacks,
            "silence_segments": silences, "gates": gates,
            "passed": all(gates.values())}
