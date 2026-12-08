# Voice Asset Format

An interchange standard for the human voice in interactive software, and
the reference tooling and engine importers for it. Specification version
1.0.0. The full specification is `SPEC.md`.

## Problem statement

Interactive software has possessed an interchange standard for geometry
for decades. A mesh authored once in the OBJ or FBX format can be
imported into any major engine and instantiated as an object in a scene.
No equivalent standard exists for the human voice. A voice actor's
contribution is delivered as flat recordings, one per line: performances,
not the voice itself. Trained voice models, which do capture a voice in
reusable form, are distributed only inside proprietary platforms, each
with its own container, runtime, and store. The model does not travel.

The Voice Asset Format defines the missing container. A voice is built
once, packaged once in a file with the extension `.voicepack`, and
installed into Unity, Unreal Engine, or Godot exactly as a mesh is
installed, so that characters built with it speak with it across games
and across engines.

## Design

A `.voicepack` file is a ZIP archive containing:

- `manifest.json`: the identity of the voice, the credited actor, the
  license, a complete provenance record, the model declaration, and a
  SHA-256 hash of every file in the package.
- `model/`: the model slot. A trained model in ONNX format, or a
  reference parameter set, as declared in the manifest.
- `phonemes.json`: the phoneme inventory and the phoneme to viseme
  mapping used for lip synchronization, covering the fifteen viseme set
  defined by the specification.
- `delivery.json`: emotion and style control parameters, with ranges and
  named delivery presets.
- `pronunciations.json`: word to phoneme overrides, so that names and
  invented words are spoken as intended.
- `samples/`: reference audio lines, with transcripts.

Three principles govern the design, and they are normative in the
specification, not decorative:

1. **Platform independence.** The package is the standard. A file is not
   limited to a platform; engines are importers of the one package,
   never owners of it. Any engine, including future ones, needs only an
   importer.
2. **Ownership and provenance.** The person who supplied the voice owns
   the model derived from it. Every package carries the actor's credit,
   the license, and a provenance record: the source material, the corpus
   route by which it arrived (`recorded` or generated through the actor's
   existing voice clone, with the clone's platform named as provenance
   metadata), and the consent statement.
3. **Honesty of representation.** The manifest declares, in the field
   `model.status`, whether the model slot holds a `trained` model of the
   actor's voice or a `reference` implementation. Runtimes must surface
   the declaration. Reference output is placeholder synthesis and must
   never be presented as the actor's voice. A model distilled from a
   corpus is `trained` only when it actually reproduces the voice; until
   then it remains `reference`, however it was produced.

## The published source ethic

The source corpus is published with the model. This is a founding ethic
of the format, not a feature of it.

A release of a package includes the actor's corpus WAV files beside the
package, in a directory named `corpus`, named after the items of the
standard corpus. The package manifest records a SHA-256 hash of every
corpus file. Source and system are therefore published together, and
their relationship is not a claim but a computation anyone can repeat:

- **Derivation is provable.** Hash the published corpus and compare it
  with the manifest. The created system derives from the named source,
  and from nothing else, or the hashes do not match.
- **The actor is protected against misattribution.** The published
  corpus is the complete public account of what the actor supplied. A
  model that does not derive from it cannot be attributed to the actor.
- **Consent is demonstrable at the source.** The corpus, the consent
  statement, and the model are bound together by hashes in one record, so
  a user can show that the voice was consented where it originated, not
  merely where it was used.

A voice model distributed without its source asks to be trusted. This
format is designed so that it does not have to be.

## Building a voice package

A model is derived from the standard corpus defined in the specification:
a phonetic coverage paragraph, a phoneme coverage word list, connected
speech sentences, a delivery set of the same lines in six deliveries,
numbers and letters, and domain lines. The reference instance is
`examples/recording-script.md`, the corpus script for the example voice.
The actor records the script, or generates it through a voice clone of
the actor; the resulting files are published in the release's `corpus`
directory under the script's item names (`A1.wav`, `D3-warm.wav`, and so
on), and the package is assembled and verified with the tooling:

```
python3 tools/voicepack.py create <source-dir> <output.voicepack>
python3 tools/voicepack.py validate <package.voicepack> --corpus <corpus-dir>
python3 tools/voicepack.py inspect <package.voicepack>
```

## Installing a voice

The same `.voicepack` file installs into each engine unchanged.

- **Unity:** copy `unity/com.frozeninflames.voiceasset` into a project's
  `Packages` directory, copy the `.voicepack` into `Assets`, assign the
  imported `VoiceAsset` to a `VoiceActorSpeaker` component, and call
  `Speak`. See `unity/com.frozeninflames.voiceasset/README.md`.
- **Unreal Engine:** copy `unreal/VoiceAsset` into a project's `Plugins`
  directory, import the `.voicepack` to a `UVoiceAssetData`, assign it to
  a `UVoiceActorSpeakerComponent`, and call `Speak` from C++ or
  Blueprint. See `unreal/README.md`.
- **Godot:** copy `godot/addons/voice_asset` into a project's `addons`
  directory and enable the plugin; the `.voicepack` imports to a
  `VoiceAsset` resource, assignable to a `VoiceActorSpeaker` node, whose
  `speak` method emits viseme signals for lip synchronization. See
  `godot/README.md`.

## Example

`examples/aries-hilton-reference.voicepack` is a complete, valid package
for the voice of Aries Hilton, built by `examples/build_example.py`. Its
model status is `reference`: no trained model exists yet, so its model
slot holds a documented formant synthesis parameter set, and its samples
are generated by that procedure and labeled as synthetic. Its manifest
already declares the corpus naming of `examples/recording-script.md`, so
the corpus, when generated, is published into `examples/corpus` and bound
into the manifest without restructuring.

## Repository layout

- `SPEC.md`: the format specification.
- `tools/voicepack.py`: the reference command line tool (create,
  validate, inspect), Python standard library only.
- `tools/test_voicepack.py`: the test suite, including negative controls.
- `consumer/voicepack_consumer.py`: the reference consumer. It loads a
  package, validates it, and renders it end to end: text to phonemes
  from the package's pronunciations, timed segments from the model
  parameters, formant-synthesis audio at the manifest sample rate,
  and the viseme track an engine consumes for lip sync. A recorded
  run is in `demo/`; tests are in `consumer/test_consumer.py`.
- `examples/`: the example package, its source, its build script, the
  standard corpus script, and the published corpus directory.
- `unity/`, `unreal/`, `godot/`: the engine importer and runtime
  skeletons.

## Status and limitations

Version 1.0.0 of the specification, the tooling, and the example package
are complete and tested: the test suite passes, including negative
controls for corrupted hashes, missing viseme coverage, missing or false
model status declarations, and corrupted or undeclared corpus files.

The engine packages define the asset types, importer behavior, and
speech operation surfaces, with synthesis delegated to a labeled
reference provider. **None of them has been compiled or run in its
engine on the machine where it was written.** The Unity C#, Unreal
C++, and GDScript are written to be syntactically plausible and
idiomatic, and each engine directory states this in its own README. The
Unreal importer factory is implemented in full: it performs the ZIP,
JSON, and hash stages of the import procedure and validates a package
check for check against the reference tool before creating its asset,
and the byte level code it shares with no engine dependency has been
compiled outside the engine and verified against the reference tool's
packages. Its Unreal API surface awaits a compile in a real Unreal
project, as `unreal/README.md` states. The default text analysis in
each speaker component is minimal: package pronunciations plus a neutral
vowel fallback, pending a full grapheme to phoneme stage. No trained
voice model exists yet; producing one from the standard corpus is the
next step, and the example package will be rebuilt with `model.status`
set to `trained` only when the resulting model actually reproduces the
actor's voice.

## Licensing

The format specification, the example package, and the format assets in
this repository are licensed under the Creative Commons Attribution 4.0
International License (CC BY 4.0); see `LICENSE`. The tooling and engine
code are licensed under the Apache License, version 2.0; see
`LICENSE-CODE`. The example voice package is the voice of Aries Hilton,
distributed under CC BY 4.0 at his direction: credit travels with the
voice, as the format intends.
