#!/usr/bin/env python3
"""Build the Aries Hilton reference example package.

Generates the two synthetic reference samples with a deterministic formant
synthesizer (Python standard library only), writes the sample transcripts,
and assembles examples/aries-hilton-reference.voicepack by invoking the
create operation of tools/voicepack.py.

The samples are synthetic reference samples. They are not recordings of the
actor and are labeled as such, in the sample transcript files and in the
package manifest, in accordance with the honesty rule (SPEC section 7).
"""

import json
import math
import random
import struct
import sys
import wave
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
SOURCE = HERE / "aries-hilton-reference"
sys.path.insert(0, str(REPO / "tools"))

import voicepack  # noqa: E402

SAMPLE_RATE = 22050
BASE_F0 = 110.0

REFERENCE = json.loads((SOURCE / "model" / "reference.json").read_text())
FORMANTS = REFERENCE["formants_hz"]
DIPHTHONGS = REFERENCE["diphthong_endpoints_hz"]
DUR = REFERENCE["segment_durations_ms"]

VOWELS = set(FORMANTS)
FRICATIVES = set(REFERENCE["consonant_classes"]["fricative_noise"])
NASALS = set(REFERENCE["consonant_classes"]["nasal_low_formant"])
STOPS = set(REFERENCE["consonant_classes"]["stop_closure_then_burst"])
AFFRICATES = set(REFERENCE["consonant_classes"]["affricate"])
APPROXIMANTS = set(REFERENCE["consonant_classes"]["approximant_glide"])


def resonator_coeffs(freq, bandwidth=90.0):
    """Two pole resonator coefficients for a formant (RBJ style bandpass
    expressed as a resonator recurrence)."""
    r = math.exp(-math.pi * bandwidth / SAMPLE_RATE)
    theta = 2.0 * math.pi * freq / SAMPLE_RATE
    return r, theta


class FormantSynth:
    def __init__(self):
        self.phase = 0.0
        self.states = [[0.0, 0.0] for _ in range(3)]
        self.rng = random.Random(20261116)

    def source(self, f0, kind):
        """Glottal style harmonic source, or noise for fricatives."""
        if kind == "noise":
            return self.rng.uniform(-1.0, 1.0)
        self.phase += 2.0 * math.pi * f0 / SAMPLE_RATE
        value = 0.0
        for harmonic in range(1, 24):
            value += math.sin(self.phase * harmonic) / harmonic
        return value * 0.6

    def render_segment(self, phoneme, f0):
        if phoneme == "SIL":
            ms = DUR["silence"]
            return [0.0] * int(SAMPLE_RATE * ms / 1000)
        if phoneme in FORMANTS:
            start = FORMANTS[phoneme]
            end = start
            ms = DUR["vowel"]
        elif phoneme in DIPHTHONGS:
            start, end = DIPHTHONGS[phoneme]
            ms = DUR["diphthong"]
        elif phoneme in FRICATIVES:
            return self._render_class(phoneme, f0, DUR["fricative"],
                                      [900.0, 3200.0, 5200.0], "noise")
        elif phoneme in NASALS:
            return self._render_class(phoneme, f0, DUR["nasal"],
                                      [250.0, 1000.0, 2400.0], "voiced")
        elif phoneme in STOPS:
            closure = [0.0] * int(SAMPLE_RATE * 0.04)
            burst = self._render_class(phoneme, f0, 30,
                                       [800.0, 1800.0, 3200.0], "noise")
            return closure + burst
        elif phoneme in AFFRICATES:
            return self._render_class(phoneme, f0, DUR["affricate"],
                                      [1200.0, 2800.0, 4200.0], "noise")
        elif phoneme in APPROXIMANTS:
            return self._render_class(phoneme, f0, DUR["approximant"],
                                      [350.0, 1200.0, 2600.0], "voiced")
        else:
            return [0.0] * int(SAMPLE_RATE * 0.05)

        count = int(SAMPLE_RATE * ms / 1000)
        out = []
        for i in range(count):
            t = i / max(count - 1, 1)
            formants = [start[k] + (end[k] - start[k]) * t for k in range(3)]
            out.append(self._formant_sample(self.source(f0, "voiced"),
                                            formants))
        return out

    def _render_class(self, phoneme, f0, ms, formants, kind):
        count = int(SAMPLE_RATE * ms / 1000)
        return [self._formant_sample(self.source(f0, kind), formants)
                for _ in range(count)]

    def _formant_sample(self, excitation, formants):
        total = 0.0
        for idx, freq in enumerate(formants):
            r, theta = resonator_coeffs(freq)
            state = self.states[idx]
            y = (excitation * (1.0 - r)
                 + 2.0 * r * math.cos(theta) * state[0]
                 - r * r * state[1])
            state[1] = state[0]
            state[0] = y
            total += y / (idx + 1)
        return total


def synthesize(phonemes, f0_contour=None):
    synth = FormantSynth()
    samples = []
    for i, phoneme in enumerate(phonemes):
        f0 = BASE_F0
        if f0_contour:
            f0 = f0_contour(i, len(phonemes))
        samples.extend(synth.render_segment(phoneme, f0))
    # Gentle fade at both ends and normalization to a safe peak.
    fade = int(SAMPLE_RATE * 0.02)
    for i in range(min(fade, len(samples))):
        gain = i / fade
        samples[i] *= gain
        samples[-1 - i] *= gain
    peak = max(abs(s) for s in samples) or 1.0
    scale = 0.7 / peak
    return [max(-1.0, min(1.0, s * scale)) for s in samples]


def write_wav(path, samples):
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SAMPLE_RATE)
        frames = b"".join(struct.pack("<h", int(s * 32767)) for s in samples)
        wf.writeframes(frames)


LINES = [
    (
        "sample_01",
        "This is a synthetic reference sample. It is not a recording of "
        "the actor.",
        ["DH", "IH", "S", "SIL", "IH", "Z", "SIL", "AH", "SIL",
         "S", "IH", "N", "TH", "EH", "T", "IH", "K", "SIL",
         "R", "EH", "F", "R", "AH", "N", "S", "SIL",
         "S", "AE", "M", "P", "AH", "L"],
    ),
    (
        "sample_02",
        "A voice built once can speak in any engine that imports it.",
        ["AH", "SIL", "V", "OY", "S", "SIL", "B", "IH", "L", "T", "SIL",
         "W", "AH", "N", "S", "SIL", "K", "AE", "N", "SIL",
         "S", "P", "IY", "K", "SIL", "IH", "N", "SIL",
         "EH", "N", "IY", "SIL", "EH", "N", "JH", "AH", "N"],
    ),
]


def main():
    samples_dir = SOURCE / "samples"
    samples_dir.mkdir(parents=True, exist_ok=True)
    for name, line, phonemes in LINES:
        def contour(i, total):
            return BASE_F0 * (1.0 - 0.15 * (i / max(total - 1, 1)))
        audio = synthesize(phonemes, contour)
        write_wav(samples_dir / f"{name}.wav", audio)
        (samples_dir / f"{name}.txt").write_text(
            line + "\n\nSynthetic reference sample, generated by the "
            "deterministic formant synthesizer in examples/build_example.py "
            "from the reference parameter set in model/reference.json. "
            "This is not a recording of the actor and not the actor's "
            "voice (SPEC section 7).\n",
            encoding="utf-8")
        print(f"wrote samples/{name}.wav ({len(audio)} samples)")

    output = HERE / "aries-hilton-reference.voicepack"
    argv = ["create", str(SOURCE), str(output)]
    code = voicepack.main(argv)
    if code != 0:
        return code
    return voicepack.main(["validate", str(output)])


if __name__ == "__main__":
    sys.exit(main())
