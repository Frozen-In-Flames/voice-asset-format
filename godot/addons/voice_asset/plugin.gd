@tool
extends EditorPlugin

## Voice Asset Format addon entry point. Registers the .voicepack
## importer with the editor. The runtime classes (VoiceAsset and
## VoiceActorSpeaker) are class_name scripts and need no registration.

const ImportPlugin := preload("voicepack_import_plugin.gd")

var _import_plugin: EditorImportPlugin


func _enter_tree() -> void:
	_import_plugin = ImportPlugin.new()
	add_import_plugin(_import_plugin)


func _exit_tree() -> void:
	remove_import_plugin(_import_plugin)
	_import_plugin = null
