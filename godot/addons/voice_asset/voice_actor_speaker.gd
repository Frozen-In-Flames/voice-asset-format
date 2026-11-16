class_name VoiceActorSpeaker
extends Node

## A character's voice. Add this node to a character, assign a
## VoiceAsset, and call speak(). Pronunciations are resolved from the
## package first, synthesis is delegated to the configured provider, and
## viseme events are emitted as signals for the character's facial rig
## to consume.
##
## The API surface mirrors the Unity and Unreal components in this
## repository, because the package, not the engine, is the standard
## (specification section 2.1).
##
## The default text analysis in this skeleton is deliberately minimal:
## it resolves package pronunciations and treats unknown words as a
## neutral vowel sequence. A production implementation substitutes a
## full grapheme to phoneme stage behind resolve_phonemes().

## Emitted for each viseme of a spoken line, in spoken order.
signal viseme_event(viseme: String, time_seconds: float, duration_seconds: float)
## Emitted when a line starts, with the full viseme timeline.
signal line_started(viseme_timeline: Array)
## Emitted when a line finishes.
signal line_finished

const ReferenceProvider := preload("reference_synthesis_provider.gd")

## The voice this character speaks with.
@export var voice: VoiceAsset

var _provider: RefCounted = null


func _ready() -> void:
	# The skeleton delegates to the reference provider, which is labeled
	# as such. A production implementation selects the provider that
	# matches the package's model runtime.
	_provider = ReferenceProvider.new()


## Speak a line. The emotion selects a delivery preset from the package;
## overrides adjust individual delivery parameters for this line only.
func speak(line: String, emotion: String = "neutral",
		overrides: Dictionary = {}) -> void:
	if voice == null or line.strip_edges().is_empty():
		return

	if voice.model_status == "reference":
		push_warning("[VoiceAsset] '%s' is a reference package. Output " +
				"is placeholder synthesis, not the actor's voice."
				% voice.voice_name)

	var phonemes := resolve_phonemes(line)
	var parameters := {
		"rate": 1.0,
		"pitch_shift": 0.0,
		"intensity": 0.5,
	}
	for key in overrides:
		parameters[key] = overrides[key]

	var result: Dictionary = _provider.synthesize(voice, phonemes,
			parameters)
	var timeline: Array = result.get("visemes", [])
	line_started.emit(timeline)
	for event in timeline:
		viseme_event.emit(str(event["viseme"]),
				float(event["time_seconds"]),
				float(event["duration_seconds"]))
	# A production implementation renders or plays the synthesized audio
	# here, in step with the viseme timeline.
	line_finished.emit()


## Resolve a line to a phoneme sequence. Package pronunciations take
## precedence, per specification section 6.3.
func resolve_phonemes(line: String) -> Array:
	var phonemes: Array = []
	var regex := RegEx.new()
	regex.compile("[a-z']+")
	for match_result in regex.search_all(line.to_lower()):
		var word := match_result.get_string()
		var sequence := voice.pronunciation_for(word)
		if not sequence.is_empty():
			phonemes.append_array(sequence)
		else:
			# Minimal fallback: a neutral vowel per word. Replaced by a
			# grapheme to phoneme stage in production implementations.
			phonemes.append("AH")
		phonemes.append("SIL")
	return phonemes
