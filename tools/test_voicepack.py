#!/usr/bin/env python3
"""Test suite for tools/voicepack.py.

Run with:  python3 -m unittest test_voicepack -v
(from the tools directory, or add tools to PYTHONPATH)

The suite builds a minimal valid package in a temporary directory, asserts
that it validates, and then applies a series of mutations, each of which
must make validation fail. These mutations are the negative controls of the
suite: a validator that accepts them is not validating.
"""

import json
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import voicepack  # noqa: E402


def minimal_source(root: Path):
    """Write a minimal but complete package source directory."""
    (root / "model").mkdir(parents=True)
    (root / "samples").mkdir(parents=True)
    (root / "model" / "reference.json").write_text(json.dumps({
        "procedure": "formant-synthesis",
        "description": "test reference",
    }))
    (root / "samples" / "line_01.wav").write_bytes(b"RIFF\x24\x00\x00\x00WAVE")
    (root / "samples" / "line_01.txt").write_text("test line\n")
    (root / "phonemes.json").write_text(json.dumps({
        "phoneme_set": "arpabet",
        "mapping": {
            "AA": "aa", "AE": "E", "AH": "aa", "AO": "oh", "AW": "ou",
            "AY": "aa", "B": "PP", "CH": "CH", "D": "DD", "DH": "TH",
            "EH": "E", "ER": "RR", "EY": "E", "F": "FF", "G": "kk",
            "HH": "kk", "IH": "ih", "IY": "ih", "JH": "CH", "K": "kk",
            "L": "nn", "M": "PP", "N": "nn", "NG": "nn", "OW": "oh",
            "OY": "oh", "P": "PP", "R": "RR", "S": "SS", "SH": "CH",
            "SIL": "sil", "T": "DD", "TH": "TH", "UH": "ou", "UW": "ou",
            "V": "FF", "W": "ou", "Y": "ih", "Z": "SS", "ZH": "CH",
        },
    }))
    (root / "delivery.json").write_text(json.dumps({
        "parameters": {
            "rate": {"min": 0.5, "max": 2.0, "default": 1.0},
            "pitch_shift": {"min": -12.0, "max": 12.0, "default": 0.0},
            "intensity": {"min": 0.0, "max": 1.0, "default": 0.5},
        },
        "emotions": {"neutral": {"rate": 1.0}},
    }))
    (root / "pronunciations.json").write_text(json.dumps({
        "test": ["T", "EH", "S", "T"],
    }))
    (root / "manifest.json").write_text(json.dumps({
        "format": "voicepack",
        "format_version": "1.0.0",
        "voice_id": "test.voice",
        "voice_name": "Test Voice",
        "actor": "Test Actor",
        "license": "CC-BY-4.0",
        "created": "2026-11-16",
        "provenance": {
            "source_recordings": "none, reference test package",
            "corpus_source": "none",
            "creation_tool": "test suite",
            "consent": "test actor consented",
        },
        "model": {
            "status": "reference",
            "file": "model/reference.json",
            "runtime": "formant-reference",
            "sample_rate": 22050,
            "languages": ["en"],
        },
    }))


def build_package(tmp: Path) -> Path:
    source = tmp / "src"
    source.mkdir()
    minimal_source(source)
    package = tmp / "test.voicepack"
    code = voicepack.main(["create", str(source), str(package)])
    assert code == 0
    return package


def rewrite_package(package: Path, mutate):
    """Read all entries, apply mutate(entries dict), write a new zip."""
    with zipfile.ZipFile(package) as zf:
        entries = {name: zf.read(name) for name in zf.namelist()}
    mutate(entries)
    with zipfile.ZipFile(package, "w", zipfile.ZIP_DEFLATED) as zf:
        for name, data in entries.items():
            zf.writestr(name, data)


def edit_manifest(entries, edit):
    manifest = json.loads(entries["manifest.json"].decode("utf-8"))
    edit(manifest)
    entries["manifest.json"] = json.dumps(manifest).encode("utf-8")


class VoicepackTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmp.name)
        self.package = build_package(self.tmp)

    def tearDown(self):
        self._tmp.cleanup()

    def test_valid_package_passes(self):
        self.assertEqual(voicepack.validate_package(self.package), [])

    def test_corrupted_hash_fails(self):
        def mutate(entries):
            entries["phonemes.json"] = entries["phonemes.json"] + b" "
        rewrite_package(self.package, mutate)
        errors = voicepack.validate_package(self.package)
        self.assertTrue(any("hash mismatch" in e for e in errors),
                        f"expected a hash mismatch error, got: {errors}")

    def test_missing_viseme_coverage_fails(self):
        def mutate(entries):
            phonemes = json.loads(entries["phonemes.json"].decode("utf-8"))
            for phoneme, viseme in list(phonemes["mapping"].items()):
                if viseme == "ou":
                    phonemes["mapping"][phoneme] = "oh"
            entries["phonemes.json"] = json.dumps(phonemes).encode("utf-8")
            # Recompute the hash so only the viseme rule can fail.
            def fix(manifest):
                import hashlib
                manifest["files"]["phonemes.json"] = hashlib.sha256(
                    entries["phonemes.json"]).hexdigest()
            edit_manifest(entries, fix)
        rewrite_package(self.package, mutate)
        errors = voicepack.validate_package(self.package)
        self.assertTrue(
            any("required viseme not covered" in e for e in errors),
            f"expected a viseme coverage error, got: {errors}")

    def test_missing_model_status_fails(self):
        def mutate(entries):
            def drop(manifest):
                del manifest["model"]["status"]
            edit_manifest(entries, drop)
        rewrite_package(self.package, mutate)
        errors = voicepack.validate_package(self.package)
        self.assertTrue(any("model" in e for e in errors),
                        f"expected a model error, got: {errors}")

    def test_invalid_model_status_fails(self):
        def mutate(entries):
            def set_status(manifest):
                manifest["model"]["status"] = "cloned"
            edit_manifest(entries, set_status)
        rewrite_package(self.package, mutate)
        errors = voicepack.validate_package(self.package)
        self.assertTrue(any("model.status" in e for e in errors),
                        f"expected a model.status error, got: {errors}")

    def test_missing_required_file_fails(self):
        def mutate(entries):
            del entries["pronunciations.json"]
            def fix(manifest):
                del manifest["files"]["pronunciations.json"]
            edit_manifest(entries, fix)
        rewrite_package(self.package, mutate)
        errors = voicepack.validate_package(self.package)
        self.assertTrue(
            any("missing required file" in e for e in errors),
            f"expected a missing file error, got: {errors}")

    def test_unlisted_file_fails(self):
        def mutate(entries):
            entries["extra.txt"] = b"unlisted"
        rewrite_package(self.package, mutate)
        errors = voicepack.validate_package(self.package)
        self.assertTrue(
            any("not recorded in manifest.files" in e for e in errors),
            f"expected an unlisted file error, got: {errors}")

    def test_missing_provenance_fails(self):
        def mutate(entries):
            def drop(manifest):
                manifest["provenance"]["consent"] = ""
            edit_manifest(entries, drop)
        rewrite_package(self.package, mutate)
        errors = voicepack.validate_package(self.package)
        self.assertTrue(any("provenance" in e for e in errors),
                        f"expected a provenance error, got: {errors}")

    def test_clone_generated_without_platform_fails(self):
        def mutate(entries):
            def edit(manifest):
                manifest["provenance"]["corpus_source"] = "clone-generated"
            edit_manifest(entries, edit)
        rewrite_package(self.package, mutate)
        errors = voicepack.validate_package(self.package)
        self.assertTrue(any("clone_platform" in e for e in errors),
                        f"expected a clone_platform error, got: {errors}")

    def test_clone_generated_with_platform_passes(self):
        def mutate(entries):
            def edit(manifest):
                manifest["provenance"]["corpus_source"] = "clone-generated"
                manifest["provenance"]["clone_platform"] = "Example Clone Host"
            edit_manifest(entries, edit)
        rewrite_package(self.package, mutate)
        self.assertEqual(voicepack.validate_package(self.package), [])

    def test_trained_model_without_corpus_fails(self):
        def mutate(entries):
            def edit(manifest):
                manifest["model"]["status"] = "trained"
            edit_manifest(entries, edit)
        rewrite_package(self.package, mutate)
        errors = voicepack.validate_package(self.package)
        self.assertTrue(any("corpus" in e for e in errors),
                        f"expected a corpus error, got: {errors}")

    def test_trained_package_without_corpus_record_fails(self):
        def mutate(entries):
            def edit(manifest):
                manifest["model"]["status"] = "trained"
                manifest["provenance"]["corpus_source"] = "recorded"
            edit_manifest(entries, edit)
        rewrite_package(self.package, mutate)
        errors = voicepack.validate_package(self.package)
        self.assertTrue(any("corpus" in e for e in errors),
                        f"expected a corpus error, got: {errors}")

    def test_trained_package_with_published_corpus_passes(self):
        import hashlib
        wav_bytes = b"RIFF\x24\x00\x00\x00WAVEfmt "
        digest = hashlib.sha256(wav_bytes).hexdigest()

        def mutate(entries):
            def edit(manifest):
                manifest["model"]["status"] = "trained"
                manifest["provenance"]["corpus_source"] = "recorded"
                manifest["provenance"]["corpus"] = {
                    "directory": "corpus",
                    "naming": "standard corpus items",
                    "files": {"A1.wav": digest},
                }
            edit_manifest(entries, edit)
        rewrite_package(self.package, mutate)
        corpus_dir = self.tmp / "corpus"
        corpus_dir.mkdir()
        (corpus_dir / "A1.wav").write_bytes(wav_bytes)
        self.assertEqual(
            voicepack.validate_package(self.package,
                                       corpus_dir=corpus_dir), [])

    def test_corrupted_corpus_file_fails(self):
        import hashlib
        wav_bytes = b"RIFF\x24\x00\x00\x00WAVEfmt "
        digest = hashlib.sha256(wav_bytes).hexdigest()

        def mutate(entries):
            def edit(manifest):
                manifest["provenance"]["corpus"] = {
                    "directory": "corpus",
                    "naming": "standard corpus items",
                    "files": {"A1.wav": digest},
                }
            edit_manifest(entries, edit)
        rewrite_package(self.package, mutate)
        corpus_dir = self.tmp / "corpus"
        corpus_dir.mkdir()
        (corpus_dir / "A1.wav").write_bytes(wav_bytes + b"corruption")
        errors = voicepack.validate_package(self.package,
                                            corpus_dir=corpus_dir)
        self.assertTrue(any("corpus hash mismatch" in e for e in errors),
                        f"expected a corpus hash error, got: {errors}")

    def test_undeclared_corpus_file_fails(self):
        def mutate(entries):
            def edit(manifest):
                manifest["provenance"]["corpus"] = {
                    "directory": "corpus",
                    "naming": "standard corpus items",
                    "files": {},
                }
            edit_manifest(entries, edit)
        rewrite_package(self.package, mutate)
        corpus_dir = self.tmp / "corpus"
        corpus_dir.mkdir()
        (corpus_dir / "X9.wav").write_bytes(b"RIFF")
        errors = voicepack.validate_package(self.package,
                                            corpus_dir=corpus_dir)
        self.assertTrue(any("undeclared corpus file" in e for e in errors),
                        f"expected an undeclared file error, got: {errors}")

    def test_example_package_is_valid(self):
        example = (Path(__file__).resolve().parent.parent / "examples"
                   / "aries-hilton-reference.voicepack")
        self.assertTrue(example.is_file(),
                        "example package missing; run examples/"
                        "build_example.py")
        self.assertEqual(voicepack.validate_package(example), [])


if __name__ == "__main__":
    unittest.main()
