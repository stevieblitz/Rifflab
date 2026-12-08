import json
import tempfile
import unittest
from pathlib import Path
from library_dedup import group_by_source


class LibraryDuplicateTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.folder = Path(self.temp.name)

    def song(self, ident, source, title="The Dream", favorite=0):
        manifest = self.folder / (ident + ".riff")
        manifest.write_text(json.dumps({"source_audio": source}))
        return {"project_path": str(manifest), "artist": "Osees",
                "title": title, "favorite": favorite, "last_played": None}

    def test_exact_same_source_shows_one_without_modifying_files(self):
        audio = str(self.folder / "one.wav")
        first = self.song("a", audio)
        second = self.song("b", audio, favorite=1)
        result, hidden = group_by_source([first, second])
        self.assertEqual(len(result), 1)
        self.assertEqual(hidden, 1)
        self.assertEqual(result[0]["project_path"], second["project_path"])
        self.assertTrue(Path(first["project_path"]).exists())

    def test_different_recordings_with_same_name_remain_visible(self):
        rows = [self.song("live", "/music/live.wav"),
                self.song("studio", "/music/studio.wav")]
        result, hidden = group_by_source(rows)
        self.assertEqual((len(result), hidden), (2, 0))

    def test_broken_metadata_is_never_hidden(self):
        rows = [self.song("one", None), self.song("two", None)]
        result, hidden = group_by_source(rows)
        self.assertEqual((len(result), hidden), (2, 0))


if __name__ == "__main__":
    unittest.main()
