"""Beat-aware accompaniment overview built from existing note estimates.

Raw pitch events remain untouched. The overview chooses the prevailing note
over musical windows rather than rendering every momentary pitch hypothesis.
Pure Python so it can be regression-tested without Qt, NumPy or audio models.
"""
from bisect import bisect_right
from collections import defaultdict
import math


def beat_boundaries(beat_times, duration, bpm):
    length = max(0.0, float(duration))
    if length == 0:
        return []
    try:
        observed = sorted({float(t) for t in (beat_times or [])
                           if math.isfinite(float(t)) and 0 <= float(t) < length})
    except (TypeError, ValueError):
        observed = []
    # A poor beat estimate must not make the accompaniment view unusable.
    if len(observed) > 2:
        intervals = [b-a for a, b in zip(observed, observed[1:]) if b-a > 0.08]
        if intervals:
            ordered = sorted(intervals)
            middle = ordered[len(ordered)//2]
            if 0.24 <= middle <= 1.50:
                edges = [0.0] if observed[0] > 0.0 else []
                edges.extend(observed)
                if edges[-1] < length:
                    edges.append(length)
                return edges
    period = 60.0 / max(40.0, min(250.0, float(bpm or 120.0)))
    count = int(math.ceil(length / period))
    return [min(length, i * period) for i in range(count + 1)]


def simplify_for_accompaniment(events, beat_times=None, bpm=120, duration=None,
                               complexity=35):
    """Choose prevailing pitch per musical window for a clear play-along basis.

    Complexity 0: four beats per block; 1..49: two beats; 50..84: one
    beat; >=85: original detailed events. No new pitch labels are invented.
    """
    events = sorted((max(0., float(t)), str(note)) for t, note in events)
    if not events:
        return []
    level = max(0, min(100, int(complexity)))
    if level >= 85:
        return events
    length = (float(duration)
              if duration is not None and float(duration) > 0
              else events[-1][0] + 2.0)
    boundaries = beat_boundaries(beat_times, length, bpm)
    if len(boundaries) < 2:
        return events
    block_beats = 4 if level <= 15 else 2 if level < 50 else 1
    times = [t for t, _ in events]
    blocks = []
    strengths = []
    for start_index in range(0, len(boundaries)-1, block_beats):
        left = boundaries[start_index]
        right = boundaries[min(len(boundaries)-1, start_index + block_beats)]
        if right - left < 0.05:
            continue
        candidate_index = bisect_right(times, left) - 1
        current = events[candidate_index][1] if candidate_index >= 0 else None
        cursor = left
        k = candidate_index + 1
        totals = defaultdict(float)
        while k < len(events) and events[k][0] < right:
            change_time, label = events[k]
            if current is not None and change_time > cursor:
                totals[current] += change_time - cursor
            current = label
            cursor = max(cursor, change_time)
            k += 1
        if current is not None:
            totals[current] += max(0., right - cursor)
        totals.pop('—', None)
        totals.pop('', None)
        if not totals:
            chosen = blocks[-1][1] if blocks else '—'
        else:
            # A transitory alternative must own enough of the musical window
            # to displace an established root.
            chosen, weight = max(totals.items(), key=lambda kv: kv[1])
            previous = blocks[-1][1] if blocks else None
            if previous in totals and totals[previous] >= weight * 0.78:
                chosen = previous
            elif weight < (right-left) * 0.35 and previous:
                chosen = previous
        blocks.append((left, chosen))
        strengths.append(totals.get(chosen, 0.0) / max(right - left, 1e-6))
    if not blocks:
        return events
    # Remove isolated one-window A-B-A excursions only in simplified modes.
    # This specifically collapses stray passing tones into a usable backing.
    if level < 50:
        names = [name for _, name in blocks]
        original = names[:]
        for i in range(1, len(names)-1):
            if (original[i-1] == original[i+1] != original[i]
                    and strengths[i] < 0.70):
                names[i] = original[i-1]
        blocks = [(t, name) for (t, _), name in zip(blocks, names)]
    # Select which pitches to show using beat windows, but keep the actual
    # onset of each retained pitch. Never move a change onto a beat.
    result = []
    for i, (left, name) in enumerate(blocks):
        if result and result[-1][1] == name:
            continue
        right = blocks[i + 1][0] if i + 1 < len(blocks) else length
        active = bisect_right(times, left) - 1
        candidate = None
        if active >= 0 and events[active][1] == name:
            candidate = times[active]
        else:
            for k in range(active + 1, len(events)):
                if times[k] >= right:
                    break
                if events[k][1] == name:
                    candidate = times[k]
                    break
        if candidate is None:
            # Empty intro/silence is the only synthetic label.
            if name != '—':
                continue
            candidate = left
        if result and candidate <= result[-1][0]:
            continue
        result.append((candidate, name))
    return result


def event_segments(events, edges, start_beat, beat_count, row_beats=16):
    """Split note events only at actual changes and visual row boundaries.

    Return (start_seconds, end_seconds, label, row, fractional_beat_width).
    Fractional widths align the note bars with the independent beat ruler;
    playback/seek timestamps remain exact audio seconds.
    """
    if beat_count <= 0:
        return []
    events = sorted((float(t), str(n)) for t, n in events)
    times = [t for t, _ in events]
    segments = []
    def beat_coordinate(t):
        k = max(0, min(len(edges) - 2, bisect_right(edges, t) - 1))
        return k + (t - edges[k]) / max(1e-9, edges[k + 1] - edges[k])
    for offset in range(0, beat_count, row_beats):
        left = edges[start_beat + offset]
        right = edges[start_beat + min(offset + row_beats, beat_count)]
        row = offset // row_beats
        idx = bisect_right(times, left) - 1
        label = events[idx][1] if idx >= 0 else '—'
        cursor = left
        k = idx + 1
        while k < len(events) and times[k] < right:
            change, next_label = events[k]
            if next_label != label:
                if change > cursor:
                    segments.append((cursor, change, label, row,
                                     beat_coordinate(change) - beat_coordinate(cursor)))
                cursor, label = change, next_label
            k += 1
        if right > cursor:
            segments.append((cursor, right, label, row,
                             beat_coordinate(right) - beat_coordinate(cursor)))
    return segments
