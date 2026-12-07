#!/usr/bin/env python3
"""Self-check for a recorded Voice Asset Format standard corpus.

Checks a folder of recorded clips against the corpus rules of the Voice
Asset Format Specification, version 1.0.0 (SPEC.md), and the reference
instance of the standard corpus (examples/recording-script.md):

  - Every item of the standard corpus is present, one WAV file per item,
    named after the item identifier (SPEC section 4.1.2, section 6.5).
  - Delivery set files are named D<line>-<delivery>.wav, lines D1 to D6,
    deliveries neutral, warm, firm, angry, whisper, excited
    (SPEC sections 4.1.2 and 6.5).
  - Every clip is a readable WAV file containing some audio.

The check reports every gap plainly: missing items, wrongly named files,
wrong formats, unreadable or empty clips, and audio files that are not
part of the standard corpus (a release fails verification if an
undeclared audio file is present, SPEC section 4.1.2). It fixes nothing,
renames nothing, and drops nothing.

SPEC 1.0.0 sets no minimum or maximum length for a corpus clip, so this
check prints each clip's duration as information only and never fails a
clip for its length. A clip with zero audio frames is reported as empty,
because it cannot contain the item it is named for.

Usage:
    python3 voice-corpus-self-check.py <folder-of-clips>

Exit status is 0 when the set is complete and conforming, 1 when any
problem is found, 2 for usage errors. Python standard library only.
"""

import sys
import wave
from pathlib import Path

DELIVERIES = ["neutral", "warm", "firm", "angry", "whisper", "excited"]

# The standard corpus items, in recording order, as (file name, what the
# item is) pairs. Derived from SPEC section 6.5 and its reference
# instance, examples/recording-script.md.
ITEMS = [
    ("A1.wav", "phonetic coverage paragraph (the Rainbow Passage)"),
    ("B1.wav", "phoneme coverage word list"),
]
ITEMS += [
    (f"C{i}.wav", f"connected speech sentence {i}") for i in range(1, 11)
]
ITEMS += [
    (f"D{line}-{delivery}.wav",
     f"delivery set line {line}, {delivery} delivery")
    for line in range(1, 7)
    for delivery in DELIVERIES
]
ITEMS.append(("E1.wav", "numbers and letters"))
ITEMS += [
    (f"F{i}.wav", f"game line {i}") for i in range(1, 13)
]

AUDIO_SUFFIXES = {".wav", ".m4a", ".mp3", ".aac", ".aif", ".aiff",
                  ".caf", ".flac", ".ogg"}


def check_wav(path):
    """Return (info, problem): info describes a readable WAV, problem
    describes why the file is not one."""
    try:
        with wave.open(str(path), "rb") as wf:
            frames = wf.getnframes()
            rate = wf.getframerate()
            channels = wf.getnchannels()
    except (wave.Error, EOFError, OSError) as exc:
        return None, f"not a readable WAV file ({exc})"
    if frames == 0:
        return None, "WAV file contains no audio (0 frames)"
    duration = frames / float(rate)
    return f"{duration:.2f}s, {rate} Hz, {channels} channel(s)", None


def main(argv):
    if len(argv) != 2:
        print(__doc__)
        return 2
    folder = Path(argv[1])
    if not folder.is_dir():
        print(f"error: not a folder: {folder}")
        return 2

    expected = dict(ITEMS)
    expected_stems = {Path(name).stem.lower(): name for name in expected}

    present = {}       # exact expected name -> path
    misnamed = []      # (found name, expected name, reason)
    unexpected = []    # audio files matching no expected item
    ignored = 0        # non-audio files, not part of the corpus check

    for entry in sorted(folder.iterdir()):
        if not entry.is_file():
            continue
        suffix = entry.suffix.lower()
        if suffix not in AUDIO_SUFFIXES:
            ignored += 1
            continue
        if entry.name in expected:
            present[entry.name] = entry
            continue
        stem_match = expected_stems.get(entry.stem.lower())
        if stem_match is not None and stem_match not in present:
            if suffix != ".wav":
                reason = (f"wrong format: {suffix} file, the corpus "
                          f"requires WAV (SPEC section 4.1.2)")
            else:
                reason = "file name does not match the required name exactly"
            misnamed.append((entry.name, stem_match, reason))
        else:
            unexpected.append(entry.name)

    misnamed_targets = {target for _, target, _ in misnamed}
    missing = [(name, what) for name, what in ITEMS
               if name not in present and name not in misnamed_targets]

    problems = 0
    print(f"Voice Asset Format corpus self-check (SPEC 1.0.0)")
    print(f"Folder: {folder}")
    print(f"Expected: {len(ITEMS)} clips, one WAV per standard corpus item")
    print()

    if missing:
        problems += len(missing)
        print(f"MISSING ({len(missing)}): no file found for these items")
        for name, what in missing:
            print(f"  - {name}: {what}")
        print()

    if misnamed:
        problems += len(misnamed)
        print(f"WRONGLY NAMED OR WRONG FORMAT ({len(misnamed)}):")
        for found, target, reason in misnamed:
            print(f"  - {found}: should be {target} ({reason})")
        print()

    bad_wavs = []
    ok = []
    for name, path in sorted(present.items()):
        info, problem = check_wav(path)
        if problem:
            bad_wavs.append((name, problem))
        else:
            ok.append((name, info))
    if bad_wavs:
        problems += len(bad_wavs)
        print(f"UNREADABLE OR EMPTY ({len(bad_wavs)}):")
        for name, problem in bad_wavs:
            print(f"  - {name}: {problem}")
        print()

    if unexpected:
        problems += len(unexpected)
        print(f"UNEXPECTED AUDIO FILES ({len(unexpected)}): not part of "
              f"the standard corpus")
        for name in unexpected:
            print(f"  - {name}")
        print()

    print(f"CLIPS PRESENT AND READABLE ({len(ok)} of {len(ITEMS)}):")
    for name, info in ok:
        print(f"  - {name}: {info}")
    if ignored:
        print(f"({ignored} non-audio file(s) in the folder were ignored; "
              f"the corpus check covers audio files only.)")
    print()

    if problems:
        print(f"RESULT: INCOMPLETE. {problems} problem(s) listed above. "
              f"Re-record or rename only what is listed; nothing was "
              f"changed by this check.")
        return 1
    print(f"RESULT: COMPLETE. All {len(ITEMS)} standard corpus clips are "
          f"present, correctly named, and readable WAV files.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
