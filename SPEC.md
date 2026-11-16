# Voice Asset Format Specification

Version 1.0.0

## 1. Problem statement

Interactive software has possessed an interchange standard for geometry for
decades. A mesh authored once in the Wavefront OBJ format, or in the Autodesk
FBX format, can be imported into any major engine and instantiated as an
object in a scene. No equivalent standard exists for the human voice. A voice
actor's contribution to a production is delivered as a set of flat audio
recordings, one per line of dialogue. The recordings are performances, not
the voice itself. They cannot be re-performed with new lines, new emotional
delivery, or new languages without returning to the actor and the studio.

Trained voice models, which do capture a voice in reusable form, are
currently distributed only inside proprietary platforms, each with its own
container, runtime, and store. The model does not travel. The consequence is
an asymmetry: geometry is portable and voice is not, although both are
inputs of the same kind, namely recorded observations of a real subject,
reduced to a reusable mathematical representation.

This specification defines the missing container. A voice is authored once,
packaged once, and installed into any engine that provides an importer,
exactly as a mesh is. The specification is named the Voice Asset Format. A
package in this format carries the file extension `.voicepack`.

## 2. Founding design principles

### 2.1 Platform independence

The package is the standard. A file in this format is not limited to a
platform, and no engine owns the package. Engines are importers of the one
package, never owners of it. Unity, Unreal Engine, and Godot are supported
by reference importers in this repository, but the format is defined without
reference to any of them. Any engine, including engines that do not yet
exist, conforms to this specification by implementing an importer that reads
the package as defined here. An importer must not require the package to be
modified, re-exported, or re-licensed for its platform.

### 2.2 Ownership and provenance

A voice model is a derived work of a person's voice. The person who supplied
the voice is the owner of the model and the legal creator of it. Every
package therefore carries, as mandatory metadata, the identity of the voice,
the credited actor, the license under which the package is distributed, and
a provenance record describing the source material from which the model was
derived, the tool that created it, and the date of creation. A package
without a complete provenance record is not valid under this specification.

### 2.3 Published source

The source corpus is published with the model. A release of a package
includes the actor's corpus audio files beside the package, and the
package's manifest records a cryptographic hash of every corpus file.
Publication is not a courtesy; it is the mechanism by which three things
become provable rather than asserted. First, derivation: anyone can verify
that the created system derives from the named source and from nothing
else, by hashing the published corpus and comparing it with the manifest.
Second, protection of the actor: a model that does not derive from the
published corpus cannot be attributed to the actor, because the corpus is
the complete and public account of what the actor supplied. Third,
consent: a user can demonstrate that the voice was consented at the
source, because the published corpus, the consent statement, and the model
are bound together by hashes in a single signed-by-structure record. A
voice model distributed without its source asks to be trusted. This format
is designed so that it does not have to be. The directory convention is
defined in Section 4.1.2.

### 2.4 Honesty of representation

A package must declare whether its model slot holds a trained model of the
actor's voice or a reference implementation that approximates speech without
being the actor's voice. Runtimes must surface this declaration to the
developer and must not present reference output as the actor's voice. This
rule is normative and is stated in full in Section 7.

## 3. Container

A `.voicepack` file is a ZIP archive. Entry names use the forward slash as
the path separator and are encoded in UTF-8. The archive must contain the
following entries at the stated paths:

| Path | Required | Content |
| --- | --- | --- |
| `manifest.json` | yes | Package identity, license, provenance, model declaration, content hashes |
| `model/` | yes | The model slot: one model file, as declared in the manifest |
| `phonemes.json` | yes | Phoneme inventory and phoneme to viseme mapping |
| `delivery.json` | yes | Emotion and style control parameters with ranges |
| `pronunciations.json` | yes | Word to phoneme sequence overrides |
| `samples/` | yes | One or more reference audio lines in WAV format |

Additional entries are permitted. Consumers must ignore entries they do not
understand.

## 4. The manifest

`manifest.json` is a JSON object with the following fields. All fields are
required unless stated otherwise.

| Field | Type | Definition |
| --- | --- | --- |
| `format` | string | The constant string `voicepack` |
| `format_version` | string | The specification version the package conforms to, for example `1.0.0` |
| `voice_id` | string | A stable, unique identifier for the voice, in reverse domain or UUID form |
| `voice_name` | string | The display name of the voice |
| `actor` | string | The credited name of the person who supplied the voice |
| `license` | string | An SPDX license identifier or a URI identifying the license |
| `created` | string | The date of package creation, in ISO 8601 format |
| `provenance` | object | The provenance record defined in Section 4.1 |
| `model` | object | The model declaration defined in Section 4.2 |
| `files` | object | A map from archive entry path to the SHA-256 hash of that entry's contents |

### 4.1 Provenance record

The `provenance` object has the following fields:

| Field | Type | Definition |
| --- | --- | --- |
| `source_recordings` | string | A description of the source material from which the voice model was derived: its nature, extent, and conditions of recording |
| `corpus_source` | string | The origin of the corpus from which the model was derived: `recorded`, `clone-generated`, or `none`, as defined in Section 4.1.1 |
| `clone_platform` | string | Required when `corpus_source` is `clone-generated`: the name of the platform that hosts the voice clone from which the corpus was generated. Provenance metadata only |
| `corpus` | object | The corpus record defined in Section 4.1.2: the location of the published corpus and the SHA-256 hash of every corpus file |
| `creation_tool` | string | The name and version of the tool that created the model and the package |
| `consent` | string | A statement that the actor consented to the creation and distribution of the model, and the scope of that consent |

#### 4.1.1 Corpus source

A voice model is derived from a corpus: a body of speech in the actor's
voice, conventionally the standard corpus defined in Section 6.5. The
corpus reaches the package author by one of two routes, and the route is a
material fact about the model's provenance:

- `recorded`: the actor recorded the corpus directly.
- `clone-generated`: the corpus was generated by an existing voice clone of
  the actor, speaking the corpus material. In this case `clone_platform`
  must name the platform that hosts the clone. The platform name is
  provenance metadata: it records where the intermediate artifact lives, in
  the same way that a recording's studio is recorded. It confers no
  endorsement and forms no part of the package's presentation.
- `none`: no corpus was used. This value is valid only in a package whose
  `model.status` is `reference`. A package claiming a `trained` model must
  declare a corpus source of `recorded` or `clone-generated`.

Where a model is distilled from a corpus, the distillation does not by
itself make the model `trained` within the meaning of Section 7. A
distilled model is `trained` only when it actually reproduces the actor's
voice. Until that standard is met and verified against the corpus, the
package must declare `model.status` as `reference`, however the model was
produced.

#### 4.1.2 The corpus record and the corpus directory convention

The corpus is not stored inside the `.voicepack` container. It is
published beside the package, so that it can be auditioned, archived, and
verified independently of any engine or runtime. The convention is as
follows:

- In a release, the corpus audio files, in WAV format, occupy a directory
  named `corpus` in the same directory as the `.voicepack` file.
- Corpus files are named after the items of the standard corpus
  (Section 6.5): one file per item, the file name being the item
  identifier with the `.wav` extension, for example `A1.wav` for the
  phonetic coverage paragraph and `D3-warm.wav` for line 3 of the delivery
  set in the warm delivery.
- The manifest's `provenance.corpus` object records the convention and the
  evidence: a `directory` field with the value `corpus`, a `naming` field
  describing the item naming in force, and a `files` field mapping each
  corpus file name to the SHA-256 hash of its contents, encoded as
  lowercase hexadecimal.

A package whose `model.status` is `trained` must carry a corpus record
with a non-empty `files` map: a trained model without a published,
hash-bound corpus cannot demonstrate its derivation, and is invalid under
this specification. A reference package may carry a corpus record with an
empty `files` map, declaring the naming in force so that the corpus, when
generated, is published into the release without restructuring.

Verification of a release consists of hashing every file in the `corpus`
directory and comparing the result with `provenance.corpus.files`. The
release verifies if and only if the two sets are identical: every declared
file present with a matching hash, and no undeclared audio file present.
The reference tooling performs this verification with
`voicepack.py validate --corpus <directory>`.

### 4.2 Model declaration

The `model` object has the following fields:

| Field | Type | Definition |
| --- | --- | --- |
| `status` | string | Either `trained` or `reference`, as defined in Section 7 |
| `file` | string | The archive path of the model file inside `model/` |
| `runtime` | string | The runtime family the model targets, for example `onnx` for a trained model, or `formant-reference` for a reference parameter set |
| `sample_rate` | integer | The output sample rate of the model, in hertz |
| `languages` | array of string | The languages the model can speak, as ISO 639-1 codes |

### 4.3 Content hashes

The `files` map must contain one entry for every file in the archive except
`manifest.json` itself. The value is the SHA-256 hash of the file's
uncompressed contents, encoded as lowercase hexadecimal. A consumer that
verifies a package must reject it if any listed file is absent, if any file
present is not listed, or if any hash does not match the file's contents.

## 5. The model slot

The model slot is the directory `model/`, containing exactly one model file
as declared in `manifest.model.file`.

For a trained model, the preferred format is ONNX, with the file extension
`.onnx`. ONNX is specified because it is an open interchange format for
machine learning models with runtimes available for all target platforms,
including mobile and console targets. The engine-side runtime loads the
model and performs inference; this specification defines the packaging and
metadata, not the model architecture.

For a reference implementation, the model file is a JSON parameter set with
the file extension `.json`, describing a deterministic synthesis procedure,
such as a formant synthesizer, that a runtime can execute to produce
clearly synthetic placeholder speech. A reference parameter set must
declare its procedure in a top level `procedure` field.

## 6. Phonemes, visemes, delivery, pronunciations

### 6.1 Phonemes and visemes

`phonemes.json` is a JSON object with two fields:

- `phoneme_set`: a string naming the phoneme inventory used, for example
  `arpabet`.
- `mapping`: an object whose keys are phonemes of the named inventory and
  whose values are viseme identifiers from the required viseme set defined
  below.

A viseme is the visual counterpart of a phoneme: the mouth shape a character
must show while the phoneme is spoken. Lip synchronization is performed by
converting a phoneme sequence, produced by the runtime's text analysis or
by `pronunciations.json`, into the corresponding viseme sequence with
timing, and presenting that sequence to the character's facial rig.

The required viseme set for version 1.0.0 of this specification is the
following set of fifteen identifiers:

`sil`, `PP`, `FF`, `TH`, `DD`, `kk`, `CH`, `SS`, `nn`, `RR`, `aa`, `E`,
`ih`, `oh`, `ou`

The identifier `sil` denotes silence. The remaining identifiers denote the
mouth shapes conventionally used by the fifteen viseme scheme in wide use
for real time lip synchronization. A valid package must map every phoneme
of its declared inventory to a viseme, and every viseme of the required set
must be the target of at least one phoneme, so that a character rig built
to the required set is fully exercised by any conforming voice.

### 6.2 Delivery controls

`delivery.json` is a JSON object with two fields:

- `parameters`: an object whose keys are control names and whose values are
  objects with `min`, `max`, and `default` numeric fields. The following
  parameter names are defined by this specification: `rate` (speaking rate
  multiplier), `pitch_shift` (in semitones), and `intensity` (emotional
  intensity, from 0 to 1). Packages may define additional parameters.
- `emotions`: an object whose keys are emotion names, such as `neutral`,
  `happy`, `angry`, `sad`, and whose values are objects mapping parameter
  names to values within their declared ranges. An `emotions` object must
  define at least the `neutral` emotion.

A runtime applies the selected emotion's parameter values, modified by any
per line overrides supplied through the engine API, when synthesizing a
line.

### 6.3 Pronunciations

`pronunciations.json` is a JSON object whose keys are words, in lowercase,
and whose values are arrays of phonemes from the declared inventory. A
runtime must consult this table before applying its default text analysis,
so that names and invented words, which automatic analysis handles poorly,
are spoken and lip synchronized as the package author intended.

### 6.4 Samples

The `samples/` directory contains reference audio lines in WAV format,
together with, for each sample, a plain text file of the same base name
containing the line that the sample speaks. Samples serve two purposes:
they let a developer hear the voice before installing it, and they provide
ground truth against which a runtime's output can be compared. Where the
package's model status is `reference`, the samples are synthetic reference
samples produced by the reference procedure, and the accompanying text
files must state this.

### 6.5 The standard corpus

A package's model is derived from a corpus of speech in the actor's voice.
To make corpora comparable across voices and packages, this specification
defines a standard corpus: the set of material an actor records, or
generates through a voice clone of the actor, as the source for a package.
The standard corpus comprises:

- a phonetic coverage paragraph that exercises the full phoneme inventory
  in connected prose;
- a phoneme coverage word list, with each phoneme in initial, medial, and
  final position;
- connected speech sentences covering coarticulation across word
  boundaries;
- a delivery set: the same lines performed in multiple deliveries,
  conventionally neutral, warm, firm, angry, whisper, and excited, so that
  the delivery controls of Section 6.2 are grounded in observed variation
  rather than extrapolation;
- numbers and letters, spoken in full; and
- domain lines representative of the package's intended use, for games
  conventionally short command and reaction lines.

The reference instance of the standard corpus for the example voice in this
repository is `examples/recording-script.md`. A package whose provenance
declares a corpus source of `recorded` or `clone-generated` should derive
its model from the standard corpus, and its `source_recordings` field
should state the extent to which the standard corpus was covered.

## 7. The honesty rule (normative)

The field `manifest.model.status` takes exactly two values:

- `trained`: the model slot holds a model trained on the credited actor's
  voice. Output produced by a runtime from this model may be presented as
  the actor's voice, subject to the package license.
- `reference`: the model slot holds a reference implementation. Its output
  is placeholder synthesis. It is not the actor's voice, and it must not be
  presented, labeled, or marketed as the actor's voice.

A package in which `model.status` is absent or holds any other value is
invalid. A conforming runtime must expose the status in its user interface
wherever the voice is presented for selection, and must carry the status
into any asset it derives from the package. A conforming importer for any
engine must not strip or alter the status. The purpose of this rule is that
the substitution of a placeholder for a person must never be silent: the
format treats a voice as the property and the identity of a person, and a
reference implementation is a stand-in for a model, never for the person.

## 8. Engine integration contract

An importer for an engine performs the following operations:

1. Recognize the `.voicepack` extension and read the archive.
2. Validate the package, at minimum by the rules of Sections 4.3, 6.1,
   and 7. An importer must refuse an invalid package.
3. Create a native asset representing the voice, carrying at minimum the
   voice name, the actor credit, the license, the model status, and the
   phoneme to viseme mapping.
4. Expose a speech operation with the following surface, expressed here in
   neutral form: `Speak(line, emotion, overrides)`. The operation resolves
   the line's pronunciation using `pronunciations.json` and the runtime's
   default analysis, synthesizes audio by delegating to a synthesis
   provider, and emits viseme events with timing for lip synchronization.
5. Delegate synthesis to a provider interface, so that the provider that
   executes a trained ONNX model and the provider that executes a
   reference parameter set are interchangeable behind one interface, and
   so that the reference provider is labeled as such wherever it is
   selected.

The reference importers for Unity, Unreal Engine, and Godot in this
repository implement this contract. They are skeletons: they define the
asset types, the importer behavior, and the speech operation surface, with
synthesis delegated to a reference provider. They are starting points for
production implementations, not production runtimes.

## 9. Versioning

This specification uses semantic versioning. A package declares the version
it conforms to in `manifest.format_version`. Consumers must accept packages
whose major version they implement and whose minor and patch versions are
not greater than the highest they implement, and must reject packages with
a greater major version.

## 10. References

- Wavefront OBJ file format, a geometry interchange format in continuous
  use since the 1980s.
- ONNX, the Open Neural Network Exchange format, https://onnx.ai
- The fifteen viseme scheme for real time lip synchronization, as
  implemented by the Oculus LipSync specification and compatible systems.
- ARPAbet, the phoneme inventory developed by the Advanced Research
  Projects Agency for speech research.
