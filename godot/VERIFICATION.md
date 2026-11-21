# Godot importer verification

Date: 2026-11-21. Engine: Godot 4.3 stable, official Linux x86_64
binary (Godot_v4.3-stable_linux.x86_64), run headless in a test
project with the addon copied to `addons/voice_asset` and enabled.

Commands:

```
godot --headless --import --path <test project>
godot --headless --path <test project> -s check.gd
```

The import produced `.godot/imported/aries-hilton-reference.voicepack-*.res`.
The check script loaded the imported resource and printed:

```
voice_id=com.frozeninflames.voices.aries-hilton
voice_name=Aries Hilton (Reference)
actor=Aries Hilton
license=CC-BY-4.0
format_version=1.0.0
model_status=reference
model_runtime=formant-reference
sample_rate=22050
consent=The actor, Aries Hilton, directed the creation of this package and its distribution under the stated license. The package contains no recording and no trained model of his voice.
viseme_AA=aa
pronunciation_frozen=["F", "R", "OW", "Z", "AH", "N"]
emotion_names=["angry", "happy", "neutral", "sad"]
is_trained_voice=false
```

Every value matches the example package's manifest.json, phonemes.json,
pronunciations.json, and delivery.json. The honesty declaration is
carried through unchanged: model_status is "reference" and
is_trained_voice() returns false.

Defect found and fixed by this run: the first import logged
"ERROR: Unimplemented _get_import_order in add-on". The import plugin
now implements `_get_import_order` returning 0; the repeat import is
clean.

Unity and Unreal importers: not run. No Unity, Unreal Editor, .NET,
or Mono binaries exist in the verification environment (checked with
`which unity unityhub UnrealEditor dotnet mono csc`, all absent), so
those two importers remain source level skeletons, as their READMEs
state. The Godot run is the one compiled and executed importer the
audit's step 5 requires.
