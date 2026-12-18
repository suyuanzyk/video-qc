"""Generate a per-segment QC report skeleton (Markdown)."""

SEGMENT_CHECKS = [
    "Character identity stable (shape / colors / accessories / species traits)",
    "Only the speaker's mouth moves; non-speakers closed-mouth or turned away",
    "Speaker attribution matches the dialogue line for this segment",
    "Audio-picture sync: mouth, gestures and sound effects land together",
    "No generated readable text / numbers / watermark in frame",
    "Plot beat for this segment is readable without the caption",
    "Subtitle timing matches actual speech start/end",
]

PUBLISH_CHECKS = [
    "Cover: key text in upper third, bottom 15% free of key content",
    "Cover survives thumbnail size (subject > half the height, readable)",
    "Title matches the first 2 seconds; hook lands in 0-3s",
    "AI-generated-content disclosure enabled where the platform requires it",
    "Tags selected one by one in-app; verified clickable on the public page",
    "Anti-duplicate check done before submitting (latest posts reviewed)",
    "Pinned comment is the intended one, posted in the intended order",
]

def make_report(title, segments):
    """segments: list of (name, start_s, end_s)."""
    lines = [f"# QC report: {title}", "",
             "Rule: a segment with any noted anomaly does not pass. "
             "Fix or regenerate the segment; do not ship around it.", ""]
    for name, s, e in segments:
        lines += [f"## {name} ({s:.1f}-{e:.1f}s)", ""]
        lines += [f"- [ ] {c}" for c in SEGMENT_CHECKS]
        lines += ["", "Notes:", ""]
    lines += ["## Publish gate", ""]
    lines += [f"- [ ] {c}" for c in PUBLISH_CHECKS]
    lines += ["", "Verdict: PASS / REGENERATE (list segments)", ""]
    return "\n".join(lines)
