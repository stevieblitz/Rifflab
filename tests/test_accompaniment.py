"""Accompaniment display: prioritize main notes over passing tones."""
import unittest
from accompaniment import beat_boundaries, simplify_for_accompaniment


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


if __name__ == '__main__':
    unittest.main()
