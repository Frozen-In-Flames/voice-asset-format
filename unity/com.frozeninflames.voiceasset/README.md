# Voice Asset Format for Unity

A Unity Package Manager (UPM) package that imports `.voicepack` packages
(Voice Asset Format, specification version 1.0.0; see `SPEC.md` in this
repository) and gives characters a voice at runtime.

## Status and honesty note

This package is a skeleton. It defines the asset type, the importer, and
the speech operation surface, with synthesis delegated to a labeled
reference provider. **It has not been compiled in Unity on the machine
where it was written, and it has not been tested in the Unity Editor.** The
code is written to be syntactically plausible, idiomatic Unity C# (a
`ScriptedImporter`, a `ScriptableObject`, and a `MonoBehaviour`), but it
must be compiled and tested in a real Unity project before any production
use. Treat compiler errors on first import as expected work, not as a
surprise.

The reference provider produces placeholder synthesis. It is not the
actor's voice. A package whose `model.status` is `reference` is announced
as such in the console whenever a character speaks with it, in accordance
with the honesty rule (specification section 7).

## Installation

Copy the `com.frozeninflames.voiceasset` directory into the `Packages`
directory of a Unity project, or reference this repository's `unity`
directory as a local package in the Package Manager. Unity version 2021.3
or later is targeted.

## Use

1. Copy a `.voicepack` file into the project's `Assets` directory. The
   importer creates a `VoiceAsset` from it.
2. Add the `VoiceActorSpeaker` component to a character (an `AudioSource`
   is required and added automatically).
3. Assign the `VoiceAsset` to the component's `Voice` field.
4. Call `Speak("line")`, or `Speak("line", "angry", overrides)` for a
   delivery preset and per line parameter overrides.
5. Subscribe to the `VisemeTimeline` event to drive a facial rig: each
   event carries a viseme identifier from the required viseme set, a start
   time, and a duration.

## Files

- `Runtime/VoiceAsset.cs`: the imported asset type.
- `Runtime/IVoiceSynthesisProvider.cs`: the synthesis provider interface,
  the viseme event type, and the synthesis result type.
- `Runtime/ReferenceSynthesisProvider.cs`: the reference provider,
  labeled as such.
- `Runtime/VoiceActorSpeaker.cs`: the character component and its
  `Speak` surface.
- `Editor/VoicepackImporter.cs`: the `.voicepack` importer.
