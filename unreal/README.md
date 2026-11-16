# Voice Asset Format for Unreal Engine

An Unreal Engine plugin that imports `.voicepack` packages (Voice Asset
Format, specification version 1.0.0; see `SPEC.md` in this repository) and
gives characters a voice at runtime. Its API surface mirrors the Unity
package in this repository, because the package, not the engine, is the
standard (specification section 2.1).

## Status and honesty note

This plugin is a skeleton. It defines the asset type, the component, the
provider interface, and the importer factory contract. **It has not been
compiled with Unreal Engine on the machine where it was written, and it
has not been tested in the Unreal Editor.** The code is written to be
syntactically plausible, idiomatic Unreal C++, but it must be compiled and
tested in a real Unreal project before any production use. In particular,
the importer factory is a documented stub that declines every import: ZIP
reading, JSON parsing, and hash verification are specified in its class
comment and are implemented today by the reference validator,
`tools/voicepack.py` in this repository.

The reference provider produces placeholder synthesis. It is not the
actor's voice. A package whose `model.status` is `reference` is announced
as such in the log whenever a character speaks with it, in accordance with
the honesty rule (specification section 7).

## Installation

Copy the `VoiceAsset` directory into the `Plugins` directory of an Unreal
project and enable the plugin. Unreal Engine 5.x is targeted.

## Use

1. Import a `.voicepack` file. The importer creates a `UVoiceAssetData`.
2. Add the `UVoiceActorSpeakerComponent` to a character.
3. Assign the `UVoiceAssetData` to the component's `Voice` property.
4. Call `Speak` or `SpeakWithEmotion` from C++ or Blueprint.
5. Bind to `OnVisemeTimeline` to drive a facial rig: each event carries a
   viseme identifier from the required viseme set, a start time, and a
   duration.

## Files

- `VoiceAsset/VoiceAsset.uplugin`: the plugin descriptor.
- `Source/VoiceAsset/Public/VoiceAssetTypes.h`: the model status enum,
  the viseme event struct, and the synthesis result struct.
- `Source/VoiceAsset/Public/VoiceAssetData.h`: the imported asset type.
- `Source/VoiceAsset/Public/VoiceSynthesisProvider.h`: the synthesis
  provider interface and the labeled reference provider.
- `Source/VoiceAsset/Public/VoiceActorSpeakerComponent.h`: the character
  component and its Blueprint callable `Speak` surface.
- `Source/VoiceAssetEditor/Public/VoicepackFactory.h`: the importer
  factory stub, with the import procedure specified in its class comment.
