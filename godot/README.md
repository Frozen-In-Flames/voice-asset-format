# Voice Asset Format for Godot

A Godot addon that imports `.voicepack` packages (Voice Asset Format,
specification version 1.0.0; see `SPEC.md` in this repository) and gives
characters a voice at runtime. Its API surface mirrors the Unity and
Unreal packages in this repository, because the package, not the engine,
is the standard (specification section 2.1). Godot is a first class
target of the format, not an afterthought: the same `.voicepack` file
installs here unchanged.

## Status and honesty note

This addon defines the resource type, the editor import plugin, and
the speech operation surface, with synthesis delegated to a labeled
reference provider. **Verification (2026-11-21):** the importer was run
headless in Godot 4.3 (official Linux binary) against the example
package `examples/aries-hilton-reference.voicepack`. The import
produced a VoiceAsset resource whose identity, credit, license,
provenance, model status, phoneme to viseme mapping, pronunciations,
and delivery presets all match the package manifest; the full log is
in `godot/VERIFICATION.md`. One defect was found and fixed by that
run: the import plugin did not implement `_get_import_order`, which
Godot 4.3 requires. The runtime speech surface (VoiceActorSpeaker and
the reference provider) has not been exercised in an interactive
editor session; the verification covers the importer and the imported
resource.

The reference provider produces placeholder synthesis. It is not the
actor's voice. A package whose `model.status` is `reference` raises a
warning whenever a character speaks with it, in accordance with the
honesty rule (specification section 7).

## Installation

Copy the `addons/voice_asset` directory into the `addons` directory of a
Godot project and enable the "Voice Asset Format" plugin in Project
Settings. Godot version 4.x is targeted.

## Use

1. Copy a `.voicepack` file into the project. The import plugin creates a
   `VoiceAsset` resource from it.
2. Add the `VoiceActorSpeaker` node to a character.
3. Assign the `VoiceAsset` to the node's `voice` property.
4. Call `speak("line")`, or `speak("line", "angry", overrides)` for a
   delivery preset and per line parameter overrides.
5. Connect to the `viseme_event` signal to drive a facial rig: each event
   carries a viseme identifier from the required viseme set, a start
   time, and a duration. The `line_started` signal carries the full
   timeline at once, for rigs that prefer to schedule it themselves.

## Files

- `addons/voice_asset/plugin.cfg`: the addon descriptor.
- `addons/voice_asset/plugin.gd`: the editor plugin entry point.
- `addons/voice_asset/voicepack_import_plugin.gd`: the `.voicepack`
  importer.
- `addons/voice_asset/voice_asset.gd`: the imported resource type.
- `addons/voice_asset/voice_actor_speaker.gd`: the character node and
  its `speak` surface.
- `addons/voice_asset/reference_synthesis_provider.gd`: the reference
  provider, labeled as such.
