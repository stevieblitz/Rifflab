import unittest
from waveform_view import clamp_view_start, time_at_pixel, pixel_at_time, zoom_anchored


class WaveformViewTests(unittest.TestCase):
    def test_unzoomed_click_maps_to_absolute_time(self):
        self.assertAlmostEqual(time_at_pixel(500, 1001, 120000, 1, 0), 60000)
        self.assertAlmostEqual(pixel_at_time(60000, 1001, 120000, 1, 0), 500)

    def test_zoom_preserves_timestamp_under_cursor(self):
        start = 28000
        before = time_at_pixel(600, 1001, 120000, 2, start)
        zoom, position = zoom_anchored(120000, 2, start, 4, .6)
        after = time_at_pixel(600, 1001, 120000, zoom, position)
        self.assertAlmostEqual(before, after)

    def test_panning_clamps_near_end(self):
        self.assertEqual(clamp_view_start(-500, 180000, 3), 0)
        self.assertEqual(clamp_view_start(999999, 180000, 3), 120000)

    def test_large_concert_timestamps_keep_precision(self):
        duration = 90 * 60 * 1000
        self.assertAlmostEqual(time_at_pixel(500,1001,duration,10,3000000),
                               3270000)
        self.assertAlmostEqual(pixel_at_time(3270000,1001,duration,10,3000000),500)

    def test_maximum_zoom_and_zero_duration(self):
        zoom, start = zoom_anchored(0, 1, 0, 100, .5)
        self.assertEqual((zoom, start), (32., 0.))
        self.assertEqual(time_at_pixel(600, 1000, 0, zoom, start), 0.)


if __name__ == '__main__':
    unittest.main()
