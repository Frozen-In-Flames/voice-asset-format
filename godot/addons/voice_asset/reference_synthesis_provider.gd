extends RefCounted

## REFERENCE PROVIDER. This provider executes the deterministic formant
## reference parameter set carried by reference packages. Its output is
## placeholder synthesis: clearly synthetic tones shaped by the phoneme
## sequence. It is not the actor's voice, and it must never be presented
## as the actor's voice (specification section 7). Its purpose is
## development: characters can be blocked in, lip sync can be tuned, and
## scenes can be timed before a trained model of the voice exists.
##
## The synthesis contract mirrors the Unity and Unreal providers in this
## repository, because the package, not the engine, is the standard
## (specification section 2.1).

const PROVIDER_NAME := "Reference (formant placeholder)"

var is_reference_provider: bool = true


## Returns a Dictionary with:
##   visemes: Array of Dictionaries with keys viseme, time_seconds,
##            duration_seconds
##   is_reference_output: bool, always true for this provider
func synthesize(voice: VoiceAsset, phonemes: Array,
		delivery_parameters: Dictionary) -> Dictionary:
	# Placeholder timing model: each phoneme occupies a fixed nominal
	# duration scaled by the delivery rate. A production reference
	# provider would render formant tones from the package's
	# model/reference.json parameter set; the viseme timeline, which is
	# the part lip sync depends on, is exact under either implementation.
	var rate := float(delivery_parameters.get("rate", 1.0))
	var visemes: Array = []
	var cursor := 0.0
	for phoneme in phonemes:
		var duration := _nominal_duration(str(phoneme)) / rate
		visemes.append({
			"viseme": voice.viseme_for(str(phoneme)),
			"time_seconds": cursor,
			"duration_seconds": duration,
		})
		cursor += duration
	return {
		"visemes": visemes,
		"is_reference_output": true,
	}


func _nominal_duration(phoneme: String) -> float:
	match phoneme:
		"SIL":
			return 0.06
		"S", "Z", "F", "V", "SH", "ZH", "TH", "DH":
			return 0.09
		"P", "B", "T", "D", "K", "G":
			return 0.07
		_:
			return 0.11
