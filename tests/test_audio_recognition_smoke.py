"""Short synthetic-audio regression checks (run after AI dependencies install).

These catch obvious regressions in detection speed/stability, not a guarantee
of accuracy on real mixes. No recording is downloaded or bundled.
"""
import tempfile
import unittest
from pathlib import Path

import numpy as np
import soundfile as sf

from ai_worker import bass_notes, beats, chords


RATE = 11025


def tone(frequencies, length):
    t = np.arange(int(length * RATE), dtype=np.float32) / RATE
    y = sum(np.sin(2 * np.pi * frequency * t) for frequency in frequencies)
    y = y / max(float(np.max(np.abs(y))), 1.0)
    fade = min(200, len(y) // 10)
    if fade:
        y[:fade] *= np.linspace(0, 1, fade)
        y[-fade:] *= np.linspace(1, 0, fade)
    return y.astype(np.float32)


class AudioRecognitionSmokeTests(unittest.TestCase):
    def write_audio(self, signal):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        path = Path(tmp.name) / 'test-audio.wav'
        sf.write(path, signal, RATE, subtype='PCM_16')
        return path

    def test_constant_chord_does_not_flicker_dozen_times(self):
        sound = tone([130.8128, 164.8138, 195.9977], 2.4)
        events = chords(str(self.write_audio(sound)), 'fast')
        self.assertGreaterEqual(len(events), 1)
        self.assertLessEqual(len(events), 5, events)

    def test_silence_is_not_mislabeled_as_a_chord(self):
        events = chords(str(self.write_audio(np.zeros(RATE * 2, dtype=np.float32))), 'fast')
        self.assertEqual([name for _, name in events], ['—'])

    def test_bass_pitch_stays_stable_then_changes(self):
        sound = np.concatenate([tone([82.4069], 0.7), tone([110.0], 0.7),
                                tone([98.0], 0.7)])
        events = bass_notes(str(self.write_audio(sound)), 'fast')
        labels = [note for _, note in events]
        self.assertGreaterEqual(len(set(labels)), 2, events)
        self.assertLessEqual(len(events), 12, events)

    def test_live_tempo_change_tracks_local_beat_intervals(self):
        # Synthetic click recording: 48 beats at 110 BPM, then 48 at 135.
        # Both regions are long enough for local autocorrelation to settle.
        slow = 60.0 / 110
        fast = 60.0 / 135
        change = 1.0 + 48 * slow
        expected = np.concatenate([1.0 + np.arange(48) * slow,
                                   change + np.arange(48) * fast])
        sound = np.zeros(int((expected[-1] + 1.0) * RATE), dtype=np.float32)
        click = np.hanning(220) * np.sin(2 * np.pi * 1400 * np.arange(220) / RATE)
        for t in expected:
            start = round(t * RATE)
            sound[start:start + len(click)] += click.astype(np.float32)
        result = beats(str(self.write_audio(sound)))
        actual = np.asarray(result['beats'])
        early = actual[(actual > 6) & (actual < change - 6)]
        late = actual[(actual > change + 6) & (actual < expected[-1] - 4)]
        self.assertGreater(len(early), 10)
        self.assertGreater(len(late), 10)
        self.assertAlmostEqual(float(np.median(np.diff(early))), slow, delta=0.07)
        self.assertAlmostEqual(float(np.median(np.diff(late))), fast, delta=0.07)
        # Absolute phase should still align with the late clicks.
        distances = np.min(np.abs(late[:, None] - expected[None, :]), axis=1)
        self.assertLess(float(np.median(distances)), 0.12)

    def test_stretched_stems_position_and_loop_use_source_seconds(self):
        from realtime_audio import LiveStemPlayer
        # Simulate a 2s source rendered at 80%: the WAV is 2.5 seconds.
        path = self.write_audio(np.zeros(round(RATE * 2.5), dtype=np.float32))
        player = LiveStemPlayer({'bass': path}, time_scale=0.8)
        try:
            self.assertAlmostEqual(player.duration_ms, 2000, delta=1)
            player.seek(1200)
            self.assertAlmostEqual(player.position_ms, 1200, delta=1)
            player.set_loop(True, 800, 1600)
            self.assertAlmostEqual(player.loop_a * 1000 * .8 / RATE, 800, delta=1)
            self.assertAlmostEqual(player.loop_b * 1000 * .8 / RATE, 1600, delta=1)
            player._seek_frame(player.loop_a)
            self.assertAlmostEqual(player.position_ms, 800, delta=1)
        finally:
            player.close()

if __name__ == '__main__':
    unittest.main()
