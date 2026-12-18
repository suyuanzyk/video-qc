# video-qc

**Segment-by-segment QC gates for AI-generated short videos.**

AI video failures are rarely whole-film collapses. They hide in one
segment: a character quietly changes shape, the line belongs to A but
B's mouth moves, audio lags the lips, fake generated text appears.
video-qc turns hard-won per-segment review practice into small tools
plus a checklist:

- **Contact sheets**: timestamped frame grids per generated segment
- **Mechanical gates**: streams, A/V duration mismatch, black segments,
  silence ratio
- **Offset estimation**: cross-correlation of audio and picture-change
  envelopes (heuristic flag, not frame-exact measurement)
- **Cover safe zones**: overlay of platform-UI danger areas
- **QC report skeleton**: per-segment checks + publish gates;
  a segment with any noted anomaly does not pass

## Quick start

```bash
pip install Pillow   # ffmpeg must be on PATH
python examples/make_demo.py demo-out
python -m video_qc.cli probe final.mp4
python -m video_qc.cli contact final.mp4 sheet.jpg --start 2.5 --end 8.0
python -m video_qc.cli offset final.mp4
python -m video_qc.cli cover cover.jpg cover-zones.jpg
```

Local only: no network, no uploads. Mechanical gates catch obvious
errors; final judgment stays human. MIT licensed.
