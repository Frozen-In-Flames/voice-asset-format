class_name VoiceAsset
extends Resource

## A voice imported from a .voicepack package (Voice Asset Format,
## specification version 1.0.0). The resource carries the identity,
## credit, license, provenance, model status, and phoneme to viseme
## mapping of the package it was imported from. The model status is part
## of the resource and must be surfaced wherever the voice is presented:
## a status of "reference" means the package holds a reference
## implementation, not a trained model of the actor's voice.

@export var voice_id: String = ""
@export var voice_name: String = ""
@export var actor: String = ""
@export var license: String = ""
@export var format_version: String = ""

## Either "trained" or "reference" (specification section 7).
@export var model_status: String = "reference"
@export var model_runtime: String = ""
@export var sample_rate: int = 22050

@export var source_recordings: String = ""
## recorded, clone-generated, or none (specification section 4.1.1).
@export var corpus_source: String = ""
## Provenance metadata: the platform hosting the voice clone, when
## corpus_source is clone-generated.
@export var clone_platform: String = ""
@export var creation_tool: String = ""
@export var consent: String = ""

## Phoneme to viseme mapping from phonemes.json.
@export var viseme_by_phoneme: Dictionary = {}
## Word to phoneme sequence overrides from pronunciations.json.
## Values are space separated phoneme strings.
@export var pronunciation_by_word: Dictionary = {}
## Delivery preset names defined by delivery.json.
@export var emotion_names: Array[String] = []


## Returns the viseme for a phoneme, or "sil".
func viseme_for(phoneme: String) -> String:
	return str(viseme_by_phoneme.get(phoneme, "sil"))


## Returns the package supplied phoneme sequence for a word, or an empty
## array if the word has no override in pronunciations.json.
func pronunciation_for(word: String) -> Array:
	var key := word.to_lower()
	if pronunciation_by_word.has(key):
		return str(pronunciation_by_word[key]).split(" ", false)
	return []


## True if this voice is a trained model of the actor.
func is_trained_voice() -> bool:
	return model_status == "trained"
