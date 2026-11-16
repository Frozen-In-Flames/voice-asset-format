#pragma once

#include "CoreMinimal.h"
#include "VoiceAssetTypes.h"

/**
 * Synthesis back end for a voice. Implementations execute either a
 * trained model (for example an ONNX runtime provider) or a reference
 * parameter set. Providers are interchangeable behind this interface,
 * and a provider must report honestly, through
 * FVoiceSynthesisResult::bIsReferenceOutput, when its output is
 * reference output.
 */
class IVoiceSynthesisProvider
{
public:
	virtual ~IVoiceSynthesisProvider() = default;

	/** Short provider name, shown wherever it is selected. */
	virtual FString GetProviderName() const = 0;

	/** True if this provider executes reference packages. */
	virtual bool IsReferenceProvider() const = 0;

	virtual FVoiceSynthesisResult Synthesize(
		const class UVoiceAssetData* Voice,
		const TArray<FString>& Phonemes,
		const TMap<FString, float>& DeliveryParameters) = 0;
};

/**
 * REFERENCE PROVIDER. This provider executes the deterministic formant
 * reference parameter set carried by reference packages. Its output is
 * placeholder synthesis: clearly synthetic tones shaped by the phoneme
 * sequence. It is not the actor's voice, and it must never be presented
 * as the actor's voice (specification section 7). Its purpose is
 * development: characters can be blocked in and lip sync can be tuned
 * before a trained model of the voice exists.
 */
class FReferenceSynthesisProvider : public IVoiceSynthesisProvider
{
public:
	virtual FString GetProviderName() const override
	{
		return TEXT("Reference (formant placeholder)");
	}

	virtual bool IsReferenceProvider() const override { return true; }

	virtual FVoiceSynthesisResult Synthesize(
		const UVoiceAssetData* Voice,
		const TArray<FString>& Phonemes,
		const TMap<FString, float>& DeliveryParameters) override;
};
