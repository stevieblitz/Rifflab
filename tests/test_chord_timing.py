import unittest
from chord_timing import sample_time, sample_chords_at_beats


class ChordTimingTests(unittest.TestCase):
    def test_beat_onset_model_delay_is_captured(self):
        # C enters just after the downbeat, as is common in inference.
        labels = sample_chords_at_beats([0, .5, 1., 1.5], [0, .55, 1.06], ["F", "C", "G"], 120)
        self.assertEqual(labels, ["F", "C", "G", "G"])

    def test_no_audio_or_chords(self):
        self.assertEqual(sample_chords_at_beats([], [], [], 120), [])
        self.assertEqual(sample_chords_at_beats([0, .5], [], [], 120), ["—","—"])

    def test_sample_offset_cannot_get_excessively_early(self):
        self.assertAlmostEqual(sample_time(2., 2.5, 120), 2.11)
        self.assertLessEqual(sample_time(10., 11., 60)-10, .16)

    def test_does_not_change_raw_detected_event_timing(self):
        detected_times = [0., .54, 1.04]
        sample_chords_at_beats([0, .5, 1.], detected_times, ["A","B","C"])
        self.assertEqual(detected_times, [0., .54, 1.04])


if __name__ == "__main__":
    unittest.main()
