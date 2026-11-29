"""LV-Chordia neural chord core for RiffLab.

This is intentionally independent of the old chroma-template detector.
It runs in the dedicated AI worker and returns RiffLab's timestamp/label
pairs. No silent fallback to the legacy chord recognizer.
"""
import re

_ROOT = re.compile(r"^([A-G](?:#|b)?):([^/]+)")


def format_chord_label(label):
    """Translate JAMS/LV-Chordia labels into concise RiffLab notation."""
    label = str(label).strip()
    if label in ("N", "X", "", "no_chord", "—"):
        return "—"
    match = _ROOT.match(label)
    if not match:
        # Unknown model labels must never be guessed as another chord.
        return "—"
    root, quality = match.groups()
    quality = quality.lower()
    suffix = {
        "maj": "", "min": "m", "maj7": "maj7", "min7": "m7",
        "7": "7", "dim": "dim", "aug": "aug", "sus4": "sus4",
        "sus2": "sus2", "minmaj7": "mMaj7", "hdim7": "m7b5",
        "dim7": "dim7", "min6": "m6", "maj6": "6",
    }.get(quality)
    if suffix is None:
        # Preserve quality rather than mislabel exotic chords as major.
        suffix = quality
    return root + suffix


def normalize_segments(segments):
    """Convert time-aligned neural segments to sorted, deduplicated changes."""
    output = []
    for item in sorted(segments, key=lambda x: float(x["start_time"])):
        start = max(0.0, float(item["start_time"]))
        note = format_chord_label(item.get("chord", "N"))
        if output and note == output[-1][1]:
            continue
        output.append((round(start, 3), note))
    return output


def recognize_chords(path):
    """Perform real neural ensemble inference, offline, on local audio."""
    import contextlib
    import sys
    # The library can emit progress messages; keep stdout reserved for
    # machine-readable JSON returned to the RiffLab desktop process.
    with contextlib.redirect_stdout(sys.stderr):
        from lv_chordia import LVChordiaSession
        with LVChordiaSession(chord_dict_name="submission", device="cpu") as model:
            result = model.infer(str(path))
    return normalize_segments(result)
