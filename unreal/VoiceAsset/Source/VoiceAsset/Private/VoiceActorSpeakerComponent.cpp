#include "VoiceActorSpeakerComponent.h"
#include "VoiceAssetData.h"
#include "VoiceSynthesisProvider.h"

UVoiceActorSpeakerComponent::UVoiceActorSpeakerComponent()
{
	PrimaryComponentTick.bCanEverTick = false;
}

void UVoiceActorSpeakerComponent::Speak(const FString& Line)
{
	SpeakWithEmotion(Line, TEXT("neutral"));
}

void UVoiceActorSpeakerComponent::SpeakWithEmotion(const FString& Line,
												   const FString& Emotion)
{
	if (!Voice || Line.IsEmpty())
	{
		return;
	}

	if (Voice->Status == EVoiceModelStatus::Reference)
	{
		UE_LOG(LogTemp, Warning,
			   TEXT("[VoiceAsset] '%s' is a reference package. Output is "
					"placeholder synthesis, not the actor's voice."),
			   *Voice->VoiceName);
	}

	TArray<FString> Phonemes = ResolvePhonemes(Line);

	TMap<FString, float> Parameters;
	Parameters.Add(TEXT("rate"), 1.0f);
	Parameters.Add(TEXT("pitch_shift"), 0.0f);
	Parameters.Add(TEXT("intensity"), 0.5f);

	// The skeleton delegates to the reference provider, which is labeled
	// as such. A production implementation selects the provider that
	// matches the package's model runtime.
	FReferenceSynthesisProvider Provider;
	FVoiceSynthesisResult Result =
		Provider.Synthesize(Voice, Phonemes, Parameters);

	OnVisemeTimeline.Broadcast(Result);
	// A production implementation renders or plays the synthesized audio
	// here, in step with the viseme timeline.
	OnLineFinished.Broadcast();
}

TArray<FString> UVoiceActorSpeakerComponent::ResolvePhonemes(
	const FString& Line) const
{
	TArray<FString> Phonemes;
	TArray<FString> Words;
	Line.ToLower().ParseIntoArray(Words, TEXT(" "), true);
	for (const FString& Word : Words)
	{
		if (const FString* Sequence =
				Voice->PronunciationByWord.Find(Word))
		{
			TArray<FString> Parts;
			Sequence->ParseIntoArray(Parts, TEXT(" "), true);
			Phonemes.Append(Parts);
		}
		else
		{
			// Minimal fallback: a neutral vowel per word. Replaced by a
			// grapheme to phoneme stage in production implementations.
			Phonemes.Add(TEXT("AH"));
		}
		Phonemes.Add(TEXT("SIL"));
	}
	return Phonemes;
}
