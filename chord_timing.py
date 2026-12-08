"""Stable beat-cell sampling for chord display.

Audio playback is never shifted. We sample a short distance into each beat
instead of the exact onset where chord inference commonly lags slightly.
"""
import math

def sample_time(beat_start, next_start=None, bpm=120, fraction=.22):
    start = max(0., float(beat_start))
    duration = 60. / max(30., min(300., float(bpm or 120)))
    if next_start is not None and float(next_start) > start:
        duration = min(duration * 1.5, float(next_start)-start)
    return start + min(.16, max(0., duration)*fraction)

def sample_chords_at_beats(beat_starts, chord_times, chord_labels, bpm=120):
    from bisect import bisect_right
    starts = list(beat_starts)
    return [
        (chord_labels[index] if index >= 0 else "—")
        for i, t in enumerate(starts)
        for index in [bisect_right(
            chord_times,
            sample_time(t, starts[i+1] if i+1 < len(starts) else None, bpm))-1]
    ]
