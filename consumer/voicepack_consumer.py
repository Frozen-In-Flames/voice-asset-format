#!/usr/bin/env python3
"""Voice Asset Format consumer: load a .voicepack and render speech.

This is the runtime half the specification describes (SPEC.md
sections 5 to 7): it validates a package with the reference
validator, reads the model slot, and executes the model. For a
trained (ONNX) model the consumer reports that an ONNX runtime is
required; for a reference parameter set (procedure
"formant-synthesis") it executes the declared procedure directly:

  text -> phonemes (the package's pronunciations.json, with a
  documented letter fallback for unknown words) -> timed segments
  (the parameter set's segment durations, scaled by the delivery
  rate) -> audio (parallel formant resonators driven by a periodic
  source at the package's base F0, shifted by the delivery
  emotion's pitch_shift; noise source for fricatives; closure and
  burst for stops) -> WAV at the manifest sample rate.

It also emits the viseme track (phonemes mapped through the
package's phonemes.json with segment timings), which is the
lip-sync output an engine consumes alongside the audio.

Reference-model output is placeholder synthesis. It is not the
actor's voice (SPEC section 7), and the consumer says so in its
output. Standard library only.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import math
import random
import struct
import sys
import wave
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOOL_PATH = HERE.parent / "tools" / "voicepack.py"


def _load_validator():
    spec = importlib.util.spec_from_file_location("voicepack_tool", TOOL_PATH)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class Package:
    def __init__(self, path: Path):
        validator = _load_validator()
        errors = validator.validate_package(str(path))
        if errors:
            raise ValueError("invalid voicepack: " + "; ".join(errors))
        with zipfile.ZipFile(path) as zf:
            self.manifest = json.loads(zf.read("manifest.json"))
            self.phonemes = json.loads(zf.read("phonemes.json"))
            self.delivery = json.loads(zf.read("delivery.json"))
            self.pronunciations = json.loads(zf.read("pronunciations.json"))
            model_file = self.manifest["model"]["file"]
            self.model = json.loads(zf.read(model_file))

    @property
    def sample_rate(self) -> int:
        return int(self.manifest["model"]["sample_rate"])


# Letter fallback for words missing from pronunciations.json: a
# small, documented grapheme table. It exists so the consumer never
# fails on ordinary text; pronunciations from the package always
# win when present.
LETTER_PHONEMES = {
    "a": ["AE"], "b": ["B"], "c": ["K"], "d": ["D"], "e": ["EH"],
    "f": ["F"], "g": ["G"], "h": ["HH"], "i": ["IH"], "j": ["JH"],
    "k": ["K"], "l": ["L"], "m": ["M"], "n": ["N"], "o": ["OW"],
    "p": ["P"], "q": ["K", "W"], "r": ["R"], "s": ["S"], "t": ["T"],
    "u": ["AH"], "v": ["V"], "w": ["W"], "x": ["K", "S"], "y": ["IY"],
    "z": ["Z"],
}


def text_to_phonemes(package: Package, text: str) -> list[str]:
    out: list[str] = []
    for word in text.lower().split():
        word = "".join(ch for ch in word if ch.isalpha())
        if not word:
            continue
        if word in package.pronunciations:
            out.extend(package.pronunciations[word])
        else:
            for ch in word:
                out.extend(LETTER_PHONEMES.get(ch, []))
        out.append("sil")
    if out and out[-1] == "sil":
        out.pop()
    return out


def segment_class(model: dict, phoneme: str) -> str:
    if phoneme == "sil":
        return "silence"
    if phoneme in model.get("diphthong_endpoints_hz", {}):
        return "diphthong"
    if phoneme in model.get("formants_hz", {}):
        return "vowel"
    for cls, members in model.get("consonant_classes", {}).items():
        if phoneme in members:
            return {
                "fricative_noise": "fricative",
                "stop_closure_then_burst": "stop",
                "nasal_low_formant": "nasal",
                "affricate": "affricate",
                "approximant_glide": "approximant",
            }[cls]
    return "approximant"


def plan_segments(package: Package, phonemes: list[str], rate: float):
    """Return [(phoneme, class, start_s, duration_s)] per the model."""
    model = package.model
    durations = model["segment_durations_ms"]
    plan = []
    t = 0.0
    for ph in phonemes:
        cls = segment_class(model, ph)
        dur = durations[cls] / 1000.0 / rate
        plan.append((ph, cls, t, dur))
        t += dur
    return plan


class Resonator:
    """Two-pole resonator (formant filter) with bandwidth 100 Hz."""

    def __init__(self, freq: float, sample_rate: int, bw: float = 100.0):
        r = math.exp(-math.pi * bw / sample_rate)
        theta = 2 * math.pi * freq / sample_rate
        self.b0 = 1 - r
        self.a1 = 2 * r * math.cos(theta)
        self.a2 = -r * r
        self.y1 = 0.0
        self.y2 = 0.0

    def step(self, x: float) -> float:
        y = self.b0 * x + self.a1 * self.y1 + self.a2 * self.y2
        self.y2 = self.y1
        self.y1 = y
        return y


def render(package: Package, text: str, emotion: str = "neutral"):
    """Render text to (samples, viseme_track, plan). Deterministic."""
    model = package.model
    if model.get("procedure") != "formant-synthesis":
        raise ValueError(
            "this consumer executes reference parameter sets with "
            "procedure 'formant-synthesis'; the package declares "
            f"{model.get('procedure')!r}")
    sr = package.sample_rate
    emotions = package.delivery.get("emotions", {})
    preset = emotions.get(emotion, emotions.get("neutral", {}))
    rate = float(preset.get("rate", 1.0))
    f0 = float(model["base_f0_hz"]) * (2 ** (float(preset.get("pitch_shift", 0.0)) / 12))

    phonemes = text_to_phonemes(package, text)
    plan = plan_segments(package, phonemes, rate)
    total = plan[-1][2] + plan[-1][3] if plan else 0.0
    n_total = int(total * sr)
    out = [0.0] * n_total
    rng = random.Random(42)

    formants = model["formants_hz"]
    diphthongs = model.get("diphthong_endpoints_hz", {})

    for ph, cls, start, dur in plan:
        n0 = int(start * sr)
        n = int(dur * sr)
        if cls in ("vowel", "diphthong", "nasal", "approximant"):
            if cls == "diphthong":
                f_start, f_end = diphthongs[ph]
            elif cls == "nasal":
                f_start = f_end = [300.0, 1000.0, 2400.0]
            elif ph in formants:
                f_start = f_end = formants[ph]
            else:
                f_start = f_end = [500.0, 1200.0, 2400.0]
            resonators = [Resonator(f_start[i], sr) for i in range(3)]
            phase = 0.0
            for i in range(n):
                frac = i / max(n - 1, 1)
                env = math.sin(math.pi * frac) ** 0.5
                phase += f0 / sr
                impulse = 1.0 if phase >= 1.0 else 0.0
                if phase >= 1.0:
                    phase -= 1.0
                y = 0.0
                for j, res in enumerate(resonators):
                    freq = f_start[j] + (f_end[j] - f_start[j]) * frac
                    res2 = Resonator(freq, sr)
                    res2.y1, res2.y2 = res.y1, res.y2
                    y += res2.step(impulse) * (1.0 if j == 0 else 0.6 if j == 1 else 0.3)
                    res.y1, res.y2 = res2.y1, res2.y2
                amp = 0.5 if cls != "nasal" else 0.35
                if n0 + i < n_total:
                    out[n0 + i] += amp * env * y
        elif cls in ("fricative", "affricate"):
            for i in range(n):
                frac = i / max(n - 1, 1)
                env = math.sin(math.pi * frac) ** 0.5
                if n0 + i < n_total:
                    out[n0 + i] += 0.25 * env * (rng.random() * 2 - 1)
            if cls == "affricate":
                pass
        elif cls == "stop":
            burst_at = int(n * 0.7)
            for i in range(burst_at, n):
                if n0 + i < n_total:
                    out[n0 + i] += 0.3 * (rng.random() * 2 - 1)
        # silence: nothing to add

    peak = max((abs(v) for v in out), default=0.0)
    if peak > 0.95:
        out = [v * 0.95 / peak for v in out]

    mapping = package.phonemes["mapping"]
    visemes = [
        {"phoneme": ph, "viseme": mapping.get(ph, "sil"),
         "start_s": round(start, 4), "duration_s": round(dur, 4)}
        for ph, _cls, start, dur in plan
    ]
    return out, visemes, plan


def write_wav(path: Path, samples: list[float], sample_rate: int):
    frames = b"".join(
        struct.pack("<h", int(max(-1.0, min(1.0, v)) * 32767)) for v in samples)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(frames)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        prog="voicepack-consumer",
        description="Load a .voicepack and render its reference model.")
    parser.add_argument("package")
    parser.add_argument("--text", required=True)
    parser.add_argument("--emotion", default="neutral")
    parser.add_argument("--out", required=True, help="output WAV path")
    parser.add_argument("--visemes", help="optional viseme track JSON path")
    args = parser.parse_args(argv)

    package = Package(Path(args.package))
    samples, visemes, plan = render(package, args.text, args.emotion)
    write_wav(Path(args.out), samples, package.sample_rate)
    if args.visemes:
        Path(args.visemes).write_text(json.dumps(
            {"voice_id": package.manifest["voice_id"],
             "model_status": package.manifest["model"]["status"],
             "note": "Reference-model placeholder synthesis. "
                     "Not the actor's voice (SPEC section 7).",
             "visemes": visemes}, indent=1), encoding="utf-8")
    print(f"voice: {package.manifest['voice_name']} "
          f"({package.manifest['model']['status']} model)")
    print(f"segments: {len(plan)}; duration: "
          f"{len(samples) / package.sample_rate:.2f} s at "
          f"{package.sample_rate} Hz")
    print("note: reference-model placeholder synthesis; "
          "not the actor's voice (SPEC section 7).")
    print(f"wrote {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
