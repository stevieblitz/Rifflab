"""Single source of truth for note-grid vertical geometry.

Native Qt button font metrics and the scroll-area content height must fit
the same physical rows, including the header and inter-row spacing.
"""


def note_font_px(row_height, horizontal_zoom=100):
    height = max(24, int(row_height))
    zoom = max(65, min(200, int(horizontal_zoom)))
    # Reserve space for vertical padding, accent border and font ascent /
    # descent on Windows at high-DPI scaling.
    candidate = round(height * .34 * (0.94 + .06 * zoom / 100.0))
    return max(11, min(26, height - 12, candidate))


def grid_content_height(visual_rows, note_height, header_height=28,
                        spacing=3, top_margin=3, bottom_margin=5):
    rows = max(0, int(visual_rows))
    if not rows:
        return 0
    return (rows * (int(note_height) + int(header_height))
            + max(0, rows * 2 - 1) * int(spacing)
            + int(top_margin) + int(bottom_margin))
