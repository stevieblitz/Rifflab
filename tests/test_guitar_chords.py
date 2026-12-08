import unittest
from guitar_chords import parse_chord, voicing, NOTES


class GuitarVoicingTests(unittest.TestCase):
    def test_known_open_chords(self):
        self.assertEqual(voicing("C"), (-1,3,2,0,1,0))
        self.assertEqual(voicing("D"), (-1,-1,0,2,3,2))
        self.assertEqual(voicing("Am"), (-1,0,2,2,1,0))
        self.assertEqual(voicing("E7"), (0,2,0,1,0,0))

    def test_barre_chords_are_playable(self):
        self.assertEqual(voicing("F#"), (2,4,4,3,2,2))
        self.assertEqual(voicing("C#"), (-1,4,6,6,6,4))
        self.assertEqual(voicing("G#m"), (4,6,6,4,4,4))

    def test_flat_aliases(self):
        self.assertEqual(voicing("Bb"), voicing("A#"))
        self.assertEqual(voicing("Eb7"), voicing("D#7"))

    def test_no_incorrect_guessing_for_unimplemented_qualities(self):
        for label in ("Ddim7", "Cadd9", "N", "—", "C/G", ""):
            self.assertIsNone(voicing(label))

    def test_all_major_minor_seventh_triad_modes(self):
        for root in NOTES:
            for quality in ("", "m", "7", "maj7", "m7"):
                pattern = voicing(root+quality)
                self.assertIsNotNone(pattern, root+quality)
                self.assertEqual(len(pattern), 6)
                self.assertGreaterEqual(sum(fret >= 0 for fret in pattern), 4)


if __name__ == "__main__":
    unittest.main()
