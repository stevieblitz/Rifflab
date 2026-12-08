"""Offline standard-tuning guitar chord voicings.

All patterns below are conventional chord-finger positions, low E to high E.
None is taken from Ultimate Guitar. Unsupported qualities return None rather
than showing a misleading major shape.
"""
import re

NOTES = ("C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B")
ALIASES = {"Db":"C#", "Eb":"D#", "Gb":"F#", "Ab":"G#", "Bb":"A#",
           "Cb":"B", "Fb":"E", "E#":"F", "B#":"C"}
OPEN = {
    ("C",""): (-1,3,2,0,1,0), ("D",""): (-1,-1,0,2,3,2),
    ("E",""): (0,2,2,1,0,0), ("F",""): (1,3,3,2,1,1),
    ("G",""): (3,2,0,0,0,3), ("A",""): (-1,0,2,2,2,0),
    ("B",""): (-1,2,4,4,4,2),
    ("C","m"): (-1,3,5,5,4,3), ("D","m"): (-1,-1,0,2,3,1),
    ("E","m"): (0,2,2,0,0,0), ("F","m"): (1,3,3,1,1,1),
    ("G","m"): (3,5,5,3,3,3), ("A","m"): (-1,0,2,2,1,0),
    ("B","m"): (-1,2,4,4,3,2),
    ("C","7"): (-1,3,2,3,1,0), ("D","7"): (-1,-1,0,2,1,2),
    ("E","7"): (0,2,0,1,0,0), ("G","7"): (3,2,0,0,0,1),
    ("A","7"): (-1,0,2,0,2,0), ("B","7"): (-1,2,1,2,0,2),
    ("C","maj7"): (-1,3,2,0,0,0), ("D","maj7"): (-1,-1,0,2,2,2),
    ("E","maj7"): (0,2,1,1,0,0), ("A","maj7"): (-1,0,2,1,2,0),
    ("C","m7"): (-1,3,5,3,4,3), ("D","m7"): (-1,-1,0,2,1,1),
    ("E","m7"): (0,2,0,0,0,0), ("A","m7"): (-1,0,2,0,1,0),
}
# Standard movable barre templates, referenced at E and A.
TEMPLATES = {
    "": ((4,(0,2,2,1,0,0)), (9,(-1,0,2,2,2,0))),
    "m": ((4,(0,2,2,0,0,0)), (9,(-1,0,2,2,1,0))),
    "7": ((4,(0,2,0,1,0,0)), (9,(-1,0,2,0,2,0))),
    "maj7": ((4,(0,2,1,1,0,0)), (9,(-1,0,2,1,2,0))),
    "m7": ((4,(0,2,0,0,0,0)), (9,(-1,0,2,0,1,0))),
}

def parse_chord(chord):
    match = re.match(r'^([A-G](?:#|b)?)(m7|maj7|m|7)?$', str(chord).strip())
    if not match:
        return None
    root = ALIASES.get(match.group(1), match.group(1))
    if root not in NOTES:
        return None
    return root, (match.group(2) or "")

def voicing(chord):
    parsed = parse_chord(chord)
    if not parsed:
        return None
    root, quality = parsed
    if (root, quality) in OPEN:
        return OPEN[(root, quality)]
    index = NOTES.index(root)
    candidates = []
    for open_root, pattern in TEMPLATES[quality]:
        fret = (index - open_root) % 12
        if fret == 0:
            fret = 12
        if fret > 9:
            continue
        shape = tuple(-1 if note < 0 else note + fret for note in pattern)
        candidates.append(shape)
    return min(candidates, key=lambda a: (max(a), min(x for x in a if x >= 0))) if candidates else None
