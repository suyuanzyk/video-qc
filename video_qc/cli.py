"""CLI: python -m video_qc.cli {probe,contact,offset,cover,report} ..."""
import argparse, json, sys
from . import probe as probe_mod, contact as contact_mod
from . import offset as offset_mod, cover as cover_mod, report as report_mod

def main(argv=None):
    p = argparse.ArgumentParser(prog="video-qc")
    sub = p.add_subparsers(dest="cmd", required=True)
    q = sub.add_parser("probe"); q.add_argument("video")
    q = sub.add_parser("contact"); q.add_argument("video"); q.add_argument("out")
    q.add_argument("--cols", type=int, default=4); q.add_argument("--rows", type=int, default=3)
    q.add_argument("--start", type=float, default=0.0); q.add_argument("--end", type=float)
    q = sub.add_parser("offset"); q.add_argument("video")
    q = sub.add_parser("cover"); q.add_argument("cover"); q.add_argument("out")
    q = sub.add_parser("report"); q.add_argument("title")
    q.add_argument("--segments", required=True,
                   help="comma list name:start-end, e.g. seg1:0-2.5,seg2:2.5-8")
    a = p.parse_args(argv)
    if a.cmd == "probe":
        print(json.dumps(probe_mod.check(a.video), indent=2, ensure_ascii=False))
    elif a.cmd == "contact":
        print(json.dumps(contact_mod.contact_sheet(
            a.video, a.out, a.cols, a.rows, a.start, a.end), indent=2))
    elif a.cmd == "offset":
        print(json.dumps(offset_mod.estimate_offset(a.video), indent=2))
    elif a.cmd == "cover":
        print(json.dumps(cover_mod.safe_zone_overlay(a.cover, a.out), indent=2))
    elif a.cmd == "report":
        segs = []
        for part in a.segments.split(","):
            name, rng = part.split(":")
            s, e = rng.split("-")
            segs.append((name, float(s), float(e)))
        print(report_mod.make_report(a.title, segs))
    return 0

if __name__ == "__main__":
    sys.exit(main())
