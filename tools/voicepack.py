#!/usr/bin/env python3
"""Voice Asset Format command line tool.

Implements the package operations defined by the Voice Asset Format
Specification, version 1.0.0 (see SPEC.md in this repository):

  create    assemble a source directory into a .voicepack archive,
            computing the SHA-256 content hashes recorded in the manifest
  validate  verify a .voicepack archive against the specification
  inspect   print a human readable summary of a .voicepack archive

The tool uses only the Python standard library.
"""

import argparse
import hashlib
import json
import sys
import zipfile
from pathlib import Path

FORMAT_NAME = "voicepack"
SUPPORTED_MAJOR_VERSION = 1

REQUIRED_VISEMES = [
    "sil", "PP", "FF", "TH", "DD", "kk", "CH", "SS",
    "nn", "RR", "aa", "E", "ih", "oh", "ou",
]

MODEL_STATUSES = ("trained", "reference")

REQUIRED_MANIFEST_FIELDS = [
    "format", "format_version", "voice_id", "voice_name", "actor",
    "license", "created", "provenance", "model", "files",
]

REQUIRED_PROVENANCE_FIELDS = ["source_recordings", "corpus_source",
                              "creation_tool", "consent"]

CORPUS_SOURCES = ("recorded", "clone-generated", "none")

REQUIRED_MODEL_FIELDS = ["status", "file", "runtime", "sample_rate", "languages"]

REQUIRED_FILES = ["manifest.json", "phonemes.json", "delivery.json",
                  "pronunciations.json"]


def sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _major_version(version: str) -> int:
    try:
        return int(str(version).split(".")[0])
    except (ValueError, IndexError):
        return -1


# --------------------------------------------------------------------------
# create
# --------------------------------------------------------------------------

def cmd_create(args) -> int:
    source = Path(args.source)
    if not source.is_dir():
        print(f"error: source directory not found: {source}", file=sys.stderr)
        return 2

    manifest_path = source / "manifest.json"
    if not manifest_path.is_file():
        print("error: source directory must contain manifest.json",
              file=sys.stderr)
        return 2

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))

    entries = {}
    for path in sorted(source.rglob("*")):
        if path.is_file():
            arcname = path.relative_to(source).as_posix()
            if arcname == "manifest.json":
                continue
            entries[arcname] = path.read_bytes()

    manifest["files"] = {name: sha256_hex(data)
                         for name, data in sorted(entries.items())}
    manifest_bytes = json.dumps(manifest, indent=2,
                                sort_keys=True).encode("utf-8")

    output = Path(args.output)
    with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("manifest.json", manifest_bytes)
        for name, data in sorted(entries.items()):
            zf.writestr(name, data)

    print(f"created {output} ({len(entries) + 1} entries)")
    return 0


# --------------------------------------------------------------------------
# validate
# --------------------------------------------------------------------------

def _is_sha256_hex(value):
    return isinstance(value, str) and len(value) == 64 and \
        all(c in "0123456789abcdef" for c in value)


def validate_corpus_record(manifest, errors):
    """Check the provenance corpus record (SPEC section 4.1.2)."""
    provenance = manifest.get("provenance", {})
    if not isinstance(provenance, dict):
        return
    model = manifest.get("model", {})
    status = model.get("status") if isinstance(model, dict) else None
    corpus = provenance.get("corpus")
    if corpus is None:
        if status == "trained":
            errors.append(
                "a 'trained' package must carry a provenance.corpus "
                "record (SPEC section 4.1.2)")
        return
    if not isinstance(corpus, dict):
        errors.append("provenance.corpus must be an object")
        return
    if corpus.get("directory") != "corpus":
        errors.append(
            "provenance.corpus.directory must be 'corpus' "
            "(SPEC section 4.1.2)")
    files = corpus.get("files")
    if not isinstance(files, dict):
        errors.append("provenance.corpus.files must be an object")
        return
    for name, digest in files.items():
        if not _is_sha256_hex(digest):
            errors.append(
                f"provenance.corpus.files[{name!r}] is not a SHA-256 "
                "hex digest")
    if status == "trained" and not files:
        errors.append(
            "a 'trained' package must publish its corpus: "
            "provenance.corpus.files must not be empty "
            "(SPEC section 4.1.2)")


def validate_corpus_directory(path, corpus_dir):
    """Verify a published corpus directory against the manifest record.

    Returns a list of error strings. This is the release verification of
    SPEC section 4.1.2: the directory verifies if and only if every
    declared file is present with a matching hash and no undeclared
    audio file is present.
    """
    errors = []
    try:
        with zipfile.ZipFile(path) as zf:
            manifest = json.loads(zf.read("manifest.json").decode("utf-8"))
    except (zipfile.BadZipFile, OSError, KeyError, ValueError) as exc:
        return [f"cannot read manifest for corpus verification: {exc}"]
    corpus = manifest.get("provenance", {}).get("corpus")
    if not isinstance(corpus, dict) or not isinstance(
            corpus.get("files"), dict):
        return ["manifest carries no provenance.corpus record to verify "
                "against"]
    declared = corpus["files"]
    corpus_dir = Path(corpus_dir)
    if not corpus_dir.is_dir():
        return [f"corpus directory not found: {corpus_dir}"]
    present = {p.name for p in corpus_dir.iterdir()
               if p.is_file() and p.suffix.lower() == ".wav"}
    for name, digest in declared.items():
        candidate = corpus_dir / name
        if not candidate.is_file():
            errors.append(f"corpus file missing: {name}")
        elif sha256_hex(candidate.read_bytes()) != digest:
            errors.append(f"corpus hash mismatch: {name}")
    for name in sorted(present - set(declared)):
        errors.append(f"undeclared corpus file present: {name}")
    return errors


def validate_package(path, corpus_dir=None):
    """Return a list of validation error strings. An empty list is valid.

    If corpus_dir is given, the published corpus in that directory is
    additionally verified against the manifest's corpus record.
    """
    errors = []

    try:
        zf = zipfile.ZipFile(path)
    except (zipfile.BadZipFile, OSError) as exc:
        return [f"not a readable ZIP archive: {exc}"]

    with zf:
        names = [n for n in zf.namelist() if not n.endswith("/")]
        name_set = set(names)

        for required in REQUIRED_FILES:
            if required not in name_set:
                errors.append(f"missing required file: {required}")
        if not any(n.startswith("model/") for n in names):
            errors.append("missing required directory content: model/")
        if not any(n.startswith("samples/") and n.endswith(".wav")
                   for n in names):
            errors.append("missing required sample: samples/*.wav")

        if "manifest.json" not in name_set:
            return errors + ["cannot continue without manifest.json"]

        try:
            manifest = json.loads(zf.read("manifest.json").decode("utf-8"))
        except (ValueError, UnicodeDecodeError) as exc:
            return errors + [f"manifest.json is not valid JSON: {exc}"]

        for field in REQUIRED_MANIFEST_FIELDS:
            if field not in manifest:
                errors.append(f"manifest missing required field: {field}")

        if manifest.get("format") != FORMAT_NAME:
            errors.append("manifest.format must be the string 'voicepack'")

        version = manifest.get("format_version", "")
        if _major_version(version) != SUPPORTED_MAJOR_VERSION:
            errors.append(
                f"unsupported format_version major version: {version!r}")

        provenance = manifest.get("provenance", {})
        if isinstance(provenance, dict):
            for field in REQUIRED_PROVENANCE_FIELDS:
                if not provenance.get(field):
                    errors.append(
                        f"provenance missing or empty field: {field}")
            corpus_source = provenance.get("corpus_source")
            if corpus_source is not None and \
                    corpus_source not in CORPUS_SOURCES:
                errors.append(
                    "provenance.corpus_source must be 'recorded', "
                    f"'clone-generated', or 'none'; found: {corpus_source!r}")
            if corpus_source == "clone-generated" and \
                    not provenance.get("clone_platform"):
                errors.append(
                    "provenance.clone_platform is required when "
                    "corpus_source is 'clone-generated'")
            model_field = manifest.get("model", {})
            declared_status = model_field.get("status") \
                if isinstance(model_field, dict) else None
            if corpus_source == "none" and declared_status == "trained":
                errors.append(
                    "a 'trained' model requires a corpus: "
                    "provenance.corpus_source must be 'recorded' or "
                    "'clone-generated' (SPEC section 4.1.1)")
        else:
            errors.append("manifest.provenance must be an object")

        model = manifest.get("model", {})
        if isinstance(model, dict):
            for field in REQUIRED_MODEL_FIELDS:
                if field not in model:
                    errors.append(f"model missing required field: {field}")
            status = model.get("status")
            if status not in MODEL_STATUSES:
                errors.append(
                    "model.status must be 'trained' or 'reference' "
                    f"(honesty rule, SPEC section 7); found: {status!r}")
            model_file = model.get("file")
            if model_file:
                if not model_file.startswith("model/"):
                    errors.append("model.file must be inside model/")
                elif model_file not in name_set:
                    errors.append(
                        f"model.file not present in archive: {model_file}")
        else:
            errors.append("manifest.model must be an object")

        # Hash integrity and completeness of the files map (SPEC 4.3).
        files_map = manifest.get("files", {})
        if isinstance(files_map, dict):
            for name in sorted(name_set):
                if name == "manifest.json":
                    continue
                if name not in files_map:
                    errors.append(f"file not recorded in manifest.files: "
                                  f"{name}")
                elif sha256_hex(zf.read(name)) != files_map[name]:
                    errors.append(f"hash mismatch: {name}")
            for name in files_map:
                if name not in name_set:
                    errors.append(
                        f"manifest.files lists absent file: {name}")
        else:
            errors.append("manifest.files must be an object")

        # Corpus record (SPEC 4.1.2).
        validate_corpus_record(manifest, errors)

        # Phoneme and viseme completeness (SPEC 6.1).
        mapping = None
        if "phonemes.json" in name_set:
            try:
                phonemes = json.loads(
                    zf.read("phonemes.json").decode("utf-8"))
                mapping = phonemes.get("mapping")
                if not isinstance(mapping, dict) or not mapping:
                    errors.append(
                        "phonemes.json must define a non-empty mapping")
                    mapping = None
            except (ValueError, UnicodeDecodeError) as exc:
                errors.append(f"phonemes.json is not valid JSON: {exc}")
        if mapping is not None:
            targets = set()
            for phoneme, viseme in mapping.items():
                if viseme not in REQUIRED_VISEMES:
                    errors.append(
                        f"phoneme {phoneme} maps to unknown viseme "
                        f"{viseme!r}")
                targets.add(viseme)
            for viseme in REQUIRED_VISEMES:
                if viseme not in targets:
                    errors.append(
                        f"required viseme not covered by mapping: {viseme}")

        # Delivery controls (SPEC 6.2).
        if "delivery.json" in name_set:
            try:
                delivery = json.loads(
                    zf.read("delivery.json").decode("utf-8"))
                parameters = delivery.get("parameters", {})
                for pname, spec in parameters.items():
                    if not all(k in spec for k in ("min", "max", "default")):
                        errors.append(
                            f"delivery parameter {pname} must define min, "
                            "max, and default")
                    elif not spec["min"] <= spec["default"] <= spec["max"]:
                        errors.append(
                            f"delivery parameter {pname} default is outside "
                            "its declared range")
                emotions = delivery.get("emotions", {})
                if "neutral" not in emotions:
                    errors.append(
                        "delivery.emotions must define at least 'neutral'")
                for ename, values in emotions.items():
                    for pname, value in values.items():
                        if pname in parameters:
                            spec = parameters[pname]
                            if not spec["min"] <= value <= spec["max"]:
                                errors.append(
                                    f"emotion {ename} sets {pname}={value} "
                                    "outside its declared range")
            except (ValueError, UnicodeDecodeError) as exc:
                errors.append(f"delivery.json is not valid JSON: {exc}")

        # Pronunciations must use declared phonemes (SPEC 6.3).
        if "pronunciations.json" in name_set and mapping is not None:
            try:
                pronunciations = json.loads(
                    zf.read("pronunciations.json").decode("utf-8"))
                for word, sequence in pronunciations.items():
                    if not isinstance(sequence, list):
                        errors.append(
                            f"pronunciation for {word!r} must be an array")
                        continue
                    for phoneme in sequence:
                        if phoneme not in mapping:
                            errors.append(
                                f"pronunciation for {word!r} uses undeclared "
                                f"phoneme {phoneme!r}")
            except (ValueError, UnicodeDecodeError) as exc:
                errors.append(
                    f"pronunciations.json is not valid JSON: {exc}")

    if corpus_dir is not None:
        errors.extend(validate_corpus_directory(path, corpus_dir))
    return errors


def cmd_validate(args) -> int:
    errors = validate_package(args.package, corpus_dir=args.corpus)
    if errors:
        print(f"INVALID: {args.package}")
        for error in errors:
            print(f"  - {error}")
        return 1
    print(f"VALID: {args.package}")
    if args.corpus:
        print(f"corpus verified against: {args.corpus}")
    return 0


# --------------------------------------------------------------------------
# inspect
# --------------------------------------------------------------------------

def cmd_inspect(args) -> int:
    try:
        with zipfile.ZipFile(args.package) as zf:
            manifest = json.loads(zf.read("manifest.json").decode("utf-8"))
            infos = [i for i in zf.infolist() if not i.is_dir()]
    except (zipfile.BadZipFile, OSError, KeyError, ValueError) as exc:
        print(f"error: cannot inspect {args.package}: {exc}",
              file=sys.stderr)
        return 2

    model = manifest.get("model", {})
    print(f"Voice:        {manifest.get('voice_name')} "
          f"({manifest.get('voice_id')})")
    print(f"Actor:        {manifest.get('actor')}")
    print(f"License:      {manifest.get('license')}")
    print(f"Format:       {manifest.get('format')} "
          f"{manifest.get('format_version')}")
    print(f"Created:      {manifest.get('created')}")
    print(f"Model status: {model.get('status')} "
          f"({model.get('file')}, runtime {model.get('runtime')}, "
          f"{model.get('sample_rate')} Hz)")
    provenance = manifest.get("provenance", {})
    corpus = provenance.get("corpus") if isinstance(provenance, dict) \
        else None
    if isinstance(corpus, dict):
        print(f"Corpus:       source {provenance.get('corpus_source')}, "
              f"{len(corpus.get('files', {}))} published file(s) "
              f"declared in corpus record")
    else:
        print(f"Corpus:       source {provenance.get('corpus_source')}, "
              "no corpus record")
    if model.get("status") == "reference":
        print("              NOTE: reference implementation. Output is "
              "placeholder synthesis,")
        print("              not the actor's voice (SPEC section 7).")
    print(f"Entries:      {len(infos)}")
    for info in infos:
        print(f"  {info.filename} ({info.file_size} bytes)")
    errors = validate_package(args.package)
    print(f"Validation:   {'VALID' if not errors else 'INVALID'}")
    return 0 if not errors else 1


# --------------------------------------------------------------------------

def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        prog="voicepack",
        description="Voice Asset Format tool, specification version 1.0.0")
    sub = parser.add_subparsers(dest="command", required=True)

    p_create = sub.add_parser(
        "create", help="assemble a source directory into a .voicepack")
    p_create.add_argument("source", help="source directory")
    p_create.add_argument("output", help="output .voicepack path")
    p_create.set_defaults(func=cmd_create)

    p_validate = sub.add_parser("validate", help="validate a .voicepack")
    p_validate.add_argument("package")
    p_validate.add_argument(
        "--corpus", metavar="DIR", default=None,
        help="also verify the published corpus directory DIR against "
             "the manifest corpus record (SPEC section 4.1.2)")
    p_validate.set_defaults(func=cmd_validate)

    p_inspect = sub.add_parser("inspect", help="summarize a .voicepack")
    p_inspect.add_argument("package")
    p_inspect.set_defaults(func=cmd_inspect)

    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
