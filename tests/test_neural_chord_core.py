import unittest

from neural_chord_core import format_chord_label, normalize_segments


class NeuralChordCoreTests(unittest.TestCase):
    def test_major_minor_seventh_and_silence(self):
        self.assertEqual(format_chord_label("C:maj"), "C")
        self.assertEqual(format_chord_label("Bb:min"), "Bbm")
        self.assertEqual(format_chord_label("F#:min7"), "F#m7")
        self.assertEqual(format_chord_label("G:7"), "G7")
        self.assertEqual(format_chord_label("N"), "—")

    def test_unknown_chord_is_not_guessed_as_major(self):
        self.assertEqual(format_chord_label("broken-label"), "—")
        self.assertEqual(format_chord_label("A:superchord"), "Asuperchord")

    def test_sorted_and_consecutive_duplicates_collapsed(self):
        result = normalize_segments([
            {"start_time": 2.0, "end_time": 3, "chord": "A:min"},
            {"start_time": 0, "end_time": 1, "chord": "C:maj"},
            {"start_time": 1.0, "end_time": 2, "chord": "C:maj"},
            {"start_time": 3.0, "end_time": 4, "chord": "N"},
        ])
        self.assertEqual(result, [(0.0, "C"), (2.0, "Am"), (3.0, "—")])


if __name__ == "__main__":
    unittest.main()
