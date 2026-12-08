"""Pure viewport math for zooming and panning a waveform timeline.

All timestamps are absolute milliseconds, even while the screen is zoomed.
No audio playback position or loop marker is altered by viewport operations.
"""


def clamp_view_start(start_ms, duration_ms, zoom):
    duration = max(0.0, float(duration_ms))
    factor = max(1.0, min(32.0, float(zoom)))
    span = duration / factor
    return max(0.0, min(float(start_ms), max(0.0, duration - span)))


def time_at_pixel(x, width, duration_ms, zoom, start_ms):
    width = max(1, int(width) - 1)
    duration = max(0.0, float(duration_ms))
    factor = max(1.0, min(32.0, float(zoom)))
    start = clamp_view_start(start_ms, duration, factor)
    return max(0.0, min(duration, start + max(0.0, min(1.0, float(x)/width)) * duration/factor))


def pixel_at_time(time_ms, width, duration_ms, zoom, start_ms):
    width = max(1, int(width) - 1)
    duration = max(0.0, float(duration_ms))
    factor = max(1.0, min(32.0, float(zoom)))
    start = clamp_view_start(start_ms, duration, factor)
    span = duration/factor
    return (float(time_ms)-start)/max(span, 1.0)*width


def zoom_anchored(duration_ms, current_zoom, current_start, target_zoom, anchor_fraction):
    duration = max(0.0, float(duration_ms))
    old_zoom = max(1.0, min(32.0, float(current_zoom)))
    new_zoom = max(1.0, min(32.0, float(target_zoom)))
    anchor = max(0.0, min(1.0, float(anchor_fraction)))
    center_time = clamp_view_start(current_start, duration, old_zoom) + anchor*duration/old_zoom
    new_start = center_time - anchor*duration/new_zoom
    return new_zoom, clamp_view_start(new_start, duration, new_zoom)
