"""Accompaniment display: prioritize main notes over passing tones."""
import unittest
from accompaniment import beat_boundaries, event_segments, simplify_for_accompaniment


class AccompanimentTests(unittest.TestCase):
    def test_static_god_style_passing_tones_suppressed(self):
        events = [(0, 'F'), (.13, 'A'), (.31, 'F'), (.43, 'G'),
                  (.64, 'F'), (1.0, 'F'), (1.2, 'D#'), (1.34, 'F'),
                  (1.66, 'F'), (1.75, 'G'), (1.92, 'F'),
                  (2.06, 'F'), (2.17, 'D#'), (2.28, 'F')]
        result = simplify_for_accompaniment(events, bpm=120, duration=3.0, complexity=35)
        self.assertEqual([label for _, label in result], ['F'])

    def test_real_sustained_changes_survive(self):
        events = [(0, 'F'), (2, 'A'), (4, 'C'), (6, 'F')]
        result = simplify_for_accompaniment(events, bpm=120, duration=8, complexity=35)
        self.assertEqual([label for _, label in result], ['F', 'A', 'C', 'F'])

    def test_short_but_strong_full_window_change_kept(self):
        events = [(0, 'F'), (2, 'A'), (3, 'F')]
        result = simplify_for_accompaniment(events, bpm=120, duration=5, complexity=35)
        self.assertEqual([label for _, label in result], ['F', 'A', 'F'])

    def test_max_detail_retains_raw_notes(self):
        events = [(0, 'F'), (.13, 'A'), (.31, 'F')]
        self.assertEqual(simplify_for_accompaniment(
            events, bpm=120, duration=2, complexity=100),
            [(0, 'F'), (.13, 'A'), (.31, 'F')])

    def test_returns_only_observed_pitch_classes(self):
        events = [(0, 'F'), (.2, 'F#'), (.3, 'F'),
                  (2, 'A'), (4, 'B')]
        result = simplify_for_accompaniment(events, bpm=120, duration=6)
        self.assertTrue(set(label for _, label in result) <= {'F','F#','A','B','—'})

    def test_concert_long_without_exploding_grid(self):
        events = [(0, 'F'), (900, 'A'), (4000, 'D')]
        result = simplify_for_accompaniment(
            events, bpm=120, duration=5400, complexity=35)
        self.assertEqual([label for _, label in result], ['F', 'A', 'D'])

    def test_accelerating_live_grid_preserves_absolute_timestamps(self):
        # 12 minutes, gradually accelerating from 105 to 140 BPM.
        beats = [0.0]
        for i in range(1500):
            beats.append(beats[-1] + 60 / (105 + 35 * i / 1499))
        duration = beats[-1] + 0.3
        edges = beat_boundaries(beats, duration, 120)
        self.assertEqual(edges[:-1], beats)
        self.assertEqual(edges[-1], duration)
        events = [(beats[i], label) for i, label in
                  [(0, 'F'), (500, 'A'), (1000, 'D'), (1490, 'G')]]
        self.assertEqual(simplify_for_accompaniment(
            events, beat_times=beats, bpm=120, duration=duration,
            complexity=65), events)

    def test_fallback_grid_and_notes_share_exact_float_timestamps(self):
        edges = beat_boundaries([], 20.0, 131.7)
        events = [(0.0, 'F'), (edges[16], 'A')]
        self.assertEqual(simplify_for_accompaniment(
            events, bpm=131.7, duration=20.0, complexity=65), events)

    def test_simplified_offbeat_changes_keep_source_onsets(self):
        events = [(0.13, 'F'), (2.19, 'A'), (4.38, 'D')]
        self.assertEqual(simplify_for_accompaniment(
            events, bpm=120, duration=6.0, complexity=35), events)

    def test_multiple_changes_in_beat_and_row_split(self):
        edges = [i * 0.5 for i in range(34)]
        events = [(0.11, 'F'), (0.25, 'A'), (0.37, 'D'), (8.14, 'G')]
        segments = event_segments(events, edges, 0, 33)
        self.assertEqual([(t, end, label, row) for t, end, label, row, _ in segments],
                         [(0.0, .11, '—', 0), (.11, .25, 'F', 0),
                          (.25, .37, 'A', 0), (.37, 8.0, 'D', 0),
                          (8.0, 8.14, 'D', 1), (8.14, 16.0, 'G', 1),
                          (16.0, 16.5, 'G', 2)])
        self.assertAlmostEqual(sum(s[4] for s in segments), 33.0)

    def test_long_recording_page_uses_absolute_source_times(self):
        edges = [i * 0.5 for i in range(1601)]
        segments = event_segments([(0, 'F'), (400.17, 'A'), (400.39, 'D')],
                                  edges, 800, 16)
        self.assertEqual([s[:3] for s in segments],
                         [(400.0, 400.17, 'F'), (400.17, 400.39, 'A'),
                          (400.39, 408.0, 'D')])

if __name__ == '__main__':
    unittest.main()
