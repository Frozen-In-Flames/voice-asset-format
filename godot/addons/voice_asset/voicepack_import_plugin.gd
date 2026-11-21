@tool
extends EditorImportPlugin

## Imports .voicepack packages (Voice Asset Format, specification
## version 1.0.0) as VoiceAsset resources. The importer reads the
## archive, requires the honesty declaration (model.status) to be
## present and valid, and carries the identity, credit, license,
## provenance, status, and phoneme to viseme mapping of the package
## into the resource. It does not strip or alter the model status, per
## specification section 7.
##
## Hash verification of every entry (specification section 4.3) and of
## the published corpus (section 4.1.2) is performed by
## tools/voicepack.py in this repository; a production importer performs
## the same verification in the editor before accepting a package.

const VoiceAssetResource := preload("voice_asset.gd")


func _get_importer_name() -> String:
	return "voicepack.importer"


func _get_visible_name() -> String:
	return "Voice Asset (.voicepack)"


func _get_recognized_extensions() -> PackedStringArray:
	return PackedStringArray(["voicepack"])


func _get_save_extension() -> String:
	return "res"


func _get_resource_type() -> String:
	return "Resource"


func _get_preset_count() -> int:
	return 0


func _get_import_options(_path: String, _preset_index: int) -> Array:
	return []


func _get_priority() -> float:
	return 1.0


## Godot 4.3 requires import plugins to state their import order; the
## editor logs an error ("Unimplemented _get_import_order in add-on")
## when the method is absent. Verified headless against Godot 4.3 on
## 2026-11-21. Zero is the default order: this importer has no
## dependency on any other importer's output.
func _get_import_order() -> int:
	return 0


func _import(source_file: String, save_path: String,
		_options: Dictionary, _platform_variants: Array,
		_gen_files: Array) -> Error:
	var reader := ZIPReader.new()
	var open_error := reader.open(source_file)
	if open_error != OK:
		return open_error

	var entries := {}
	for file_name in reader.get_files():
		if file_name.ends_with(".json"):
			var text := reader.read_file(file_name).get_string_from_utf8()
			entries[file_name] = JSON.parse_string(text)
	reader.close()

	if not entries.has("manifest.json"):
		push_error("voicepack: manifest.json is missing")
		return ERR_INVALID_DATA
	var manifest: Dictionary = entries["manifest.json"]
	if str(manifest.get("format", "")) != "voicepack":
		push_error("voicepack: manifest.format must be 'voicepack'")
		return ERR_INVALID_DATA

	var model: Dictionary = manifest.get("model", {})
	var status := str(model.get("status", ""))
	if status != "trained" and status != "reference":
		push_error("voicepack: model.status must be 'trained' or " +
				"'reference' (honesty rule, specification section 7)")
		return ERR_INVALID_DATA

	var asset: Resource = VoiceAssetResource.new()
	asset.voice_id = str(manifest.get("voice_id", ""))
	asset.voice_name = str(manifest.get("voice_name", ""))
	asset.actor = str(manifest.get("actor", ""))
	asset.license = str(manifest.get("license", ""))
	asset.format_version = str(manifest.get("format_version", ""))
	asset.model_status = status
	asset.model_runtime = str(model.get("runtime", ""))
	asset.sample_rate = int(model.get("sample_rate", 22050))

	var provenance: Dictionary = manifest.get("provenance", {})
	asset.source_recordings = str(provenance.get("source_recordings", ""))
	asset.corpus_source = str(provenance.get("corpus_source", ""))
	asset.clone_platform = str(provenance.get("clone_platform", ""))
	asset.creation_tool = str(provenance.get("creation_tool", ""))
	asset.consent = str(provenance.get("consent", ""))

	if entries.has("phonemes.json"):
		var phonemes: Dictionary = entries["phonemes.json"]
		asset.viseme_by_phoneme = phonemes.get("mapping", {})

	if entries.has("pronunciations.json"):
		var pronunciations: Dictionary = entries["pronunciations.json"]
		var by_word := {}
		for word in pronunciations:
			var sequence: Array = pronunciations[word]
			by_word[word] = " ".join(PackedStringArray(sequence))
		asset.pronunciation_by_word = by_word

	if entries.has("delivery.json"):
		var delivery: Dictionary = entries["delivery.json"]
		var emotions: Dictionary = delivery.get("emotions", {})
		var names: Array[String] = []
		for emotion_name in emotions:
			names.append(str(emotion_name))
		asset.emotion_names = names

	return ResourceSaver.save(asset, save_path + "." + _get_save_extension())
