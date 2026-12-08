"""Non-destructive, conservative Library duplicate-view detection.

Only hide records that definitely point to the exact same source audio.
A matching artist/title alone is never sufficient: covers, remasters, live
recordings, edits and alternate takes must remain individually visible.
"""
import json
from pathlib import Path


def group_by_source(rows):
    """Return (visible_rows, duplicate_count) without deleting any data.

    Rows must provide 'project_path', 'artist', 'title', 'favorite',
    'last_played'. Missing or unreadable manifests remain visible.
    """
    visible = []
    grouped = {}
    duplicate_count = 0
    for row in rows:
        try:
            path = Path(str(row['project_path']))
            manifest = json.loads(path.read_text(encoding='utf-8'))
            source = manifest.get('source_audio')
            if not isinstance(source, str) or not source.strip():
                visible.append(row)
                continue
            identity = str(Path(source).resolve()).casefold()
            key = (identity, str(row['artist'] or '').strip().casefold(),
                   str(row['title'] or '').strip().casefold())
        except (OSError, ValueError, TypeError, KeyError):
            visible.append(row)
            continue
        if key not in grouped:
            grouped[key] = len(visible)
            visible.append(row)
            continue
        previous = visible[grouped[key]]
        prior_preference = (int(previous['favorite'] or 0), bool(previous['last_played']))
        new_preference = (int(row['favorite'] or 0), bool(row['last_played']))
        if new_preference > prior_preference:
            visible[grouped[key]] = row
        duplicate_count += 1
    return visible, duplicate_count
