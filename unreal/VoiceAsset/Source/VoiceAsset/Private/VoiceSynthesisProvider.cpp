#include "VoiceSynthesisProvider.h"
#include "VoiceAssetData.h"

static float NominalDuration(const FString& Phoneme)
{
	if (Phoneme == TEXT("SIL"))
	{
		return 0.06f;
	}
	if (Phoneme == TEXT("S") || Phoneme == TEXT("Z") ||
		Phoneme == TEXT("F") || Phoneme == TEXT("V") ||
		Phoneme == TEXT("SH") || Phoneme == TEXT("ZH") ||
		Phoneme == TEXT("TH") || Phoneme == TEXT("DH"))
	{
		return 0.09f;
	}
	if (Phoneme == TEXT("P") || Phoneme == TEXT("B") ||
		Phoneme == TEXT("T") || Phoneme == TEXT("D") ||
		Phoneme == TEXT("K") || Phoneme == TEXT("G"))
	{
		return 0.07f;
	}
	return 0.11f;
}

FVoiceSynthesisResult FReferenceSynthesisProvider::Synthesize(
	const UVoiceAssetData* Voice,
	const TArray<FString>& Phonemes,
	const TMap<FString, float>& DeliveryParameters)
{
	// Placeholder timing model: each phoneme occupies a fixed nominal
	// duration scaled by the delivery rate. A production reference
	// provider would render formant tones from the package's
	// model/reference.json parameter set; the viseme timeline, which is
	// the part lip sync depends on, is exact under either implementation.
	FVoiceSynthesisResult Result;
	Result.bIsReferenceOutput = true;

	float Rate = 1.0f;
	if (const float* Found = DeliveryParameters.Find(TEXT("rate")))
	{
		Rate = *Found;
	}

	float Cursor = 0.0f;
	for (const FString& Phoneme : Phonemes)
	{
		FVoiceVisemeEvent Event;
		Event.Viseme = Voice ? Voice->VisemeFor(Phoneme) : TEXT("sil");
		Event.TimeSeconds = Cursor;
		Event.DurationSeconds = NominalDuration(Phoneme) / Rate;
		Cursor += Event.DurationSeconds;
		Result.Visemes.Add(Event);
	}
	return Result;
}
