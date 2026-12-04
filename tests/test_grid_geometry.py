import unittest

from grid_geometry import grid_content_height, note_font_px


class GridGeometryTests(unittest.TestCase):
    def test_font_fits_all_vertical_zoom_sizes(self):
        for height in range(24, 97):
            for horizontal_zoom in (65, 100, 200):
                size = note_font_px(height, horizontal_zoom)
                self.assertGreaterEqual(size, 11)
                self.assertLessEqual(size + 12, height)
                self.assertLessEqual(size, 26)

    def test_row_heights_never_overlap(self):
        for height in (24, 28, 38, 52, 72, 96):
            for count in (1, 3, 10, 50):
                total = grid_content_height(count, height)
                expected = count * (height + 28) + (2*count-1)*3 + 8
                self.assertEqual(total, expected)
                self.assertGreaterEqual(total, count*(height+28))

    def test_empty_track_clears_height(self):
        self.assertEqual(grid_content_height(0, 52), 0)

    def test_small_row_maintains_legible_text(self):
        self.assertEqual(note_font_px(24), 11)
        self.assertLess(note_font_px(24), note_font_px(96))


if __name__ == '__main__':
    unittest.main()
