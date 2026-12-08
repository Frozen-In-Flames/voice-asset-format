"""Consumer tests: load the example package and render it end to end.

Run from the repository root: python3 -m pytest consumer/ or
python3 -m unittest consumer.test_consumer
"""

import io
import json
import struct
import sys
import unittest
import wave
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from voicepack_consumer import Package, render, text_to_phonemes, write_wav  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
EXAMPLE = ROOT / "examples" / "aries-hilton-reference.voicepack"


class ConsumerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.package = Package(EXAMPLE)

    def test_text_to_phonemes_uses_package_pronunciations(self):
        ph = text_to_phonemes(self.package, "frozen flames")
        self.assertEqual(ph[:6], ["F", "R", "OW", "Z", "AH", "N"])
        self.assertEqual(ph[-5:], ["F", "L", "EY", "M", "Z"])

    def test_render_produces_non_silent_audio_at_manifest_rate(self):
        samples, _visemes, plan = render(self.package, "frozen flames")
        planned = plan[-1][2] + plan[-1][3]
        self.assertAlmostEqual(len(samples) / self.package.sample_rate,
                               planned, delta=0.05)
        rms = (sum(v * v for v in samples) / len(samples)) ** 0.5
        self.assertGreater(rms, 0.02)
        self.assertLessEqual(max(abs(v) for v in samples), 0.951)

    def test_render_is_deterministic(self):
        a, _, _ = render(self.package, "voicepack")
        b, _, _ = render(self.package, "voicepack")
        self.assertEqual(a, b)

    def test_viseme_track_matches_the_package_mapping(self):
        _samples, visemes, _plan = render(self.package, "frozen flames")
        mapping = self.package.phonemes["mapping"]
        self.assertEqual(len(visemes),
                         len(text_to_phonemes(self.package, "frozen flames")))
        for entry in visemes:
            if entry["phoneme"] == "sil":
                # Silence is not a pronunciation phoneme, so it is not
                # a mapping key; it maps to the sil viseme directly.
                self.assertEqual(entry["viseme"], "sil")
            else:
                self.assertEqual(entry["viseme"], mapping[entry["phoneme"]])
            self.assertGreater(entry["duration_s"], 0)

    def test_delivery_rate_changes_duration(self):
        neutral, _, _ = render(self.package, "frozen", "neutral")
        sad, _, _ = render(self.package, "frozen", "sad")
        self.assertGreater(len(sad), len(neutral))  # sad rate is 0.9

    def test_wav_round_trip(self):
        samples, _, _ = render(self.package, "hilton")
        buf = io.BytesIO()
        import tempfile, os
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tf:
            path = tf.name
        try:
            write_wav(Path(path), samples, self.package.sample_rate)
            with wave.open(path) as wf:
                self.assertEqual(wf.getframerate(), 22050)
                self.assertEqual(wf.getnframes(), len(samples))
                frames = wf.readframes(len(samples))
            got = struct.unpack(f"<{len(samples)}h", frames)
            self.assertEqual(got[100], int(max(-1.0, min(1.0, samples[100])) * 32767))
        finally:
            os.unlink(path)

    def test_tampered_package_is_rejected(self):
        import tempfile, os
        with zipfile.ZipFile(EXAMPLE) as zf:
            items = {n: zf.read(n) for n in zf.namelist()}
        items["samples/sample_01.wav"] = items["samples/sample_01.wav"] + b"x"
        with tempfile.NamedTemporaryFile(suffix=".voicepack", delete=False) as tf:
            path = tf.name
        try:
            with zipfile.ZipFile(path, "w") as zf:
                for name, data in items.items():
                    zf.writestr(name, data)
            with self.assertRaises(ValueError):
                Package(Path(path))
        finally:
            os.unlink(path)


if __name__ == "__main__":
    unittest.main()
