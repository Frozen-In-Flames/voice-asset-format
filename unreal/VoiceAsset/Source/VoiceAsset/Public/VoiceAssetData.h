#pragma once

#include "CoreMinimal.h"
#include "Engine/DataAsset.h"
#include "VoiceAssetTypes.h"
#include "VoiceAssetData.generated.h"

/**
 * A voice imported from a .voicepack package (Voice Asset Format,
 * specification version 1.0.0). The asset carries the identity, credit,
 * license, provenance, model status, and phoneme to viseme mapping of the
 * package it was imported from.
 */
UCLASS(BlueprintType)
class VOICEASSET_API UVoiceAssetData : public UDataAsset
{
	GENERATED_BODY()

public:
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Voice|Identity")
	FString VoiceId;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Voice|Identity")
	FString VoiceName;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Voice|Identity")
	FString Actor;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Voice|Identity")
	FString License;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Voice|Identity")
	FString FormatVersion;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Voice|Model")
	EVoiceModelStatus Status = EVoiceModelStatus::Reference;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Voice|Model")
	FString ModelRuntime;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Voice|Model")
	int32 SampleRate = 22050;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Voice|Provenance")
	FString SourceRecordings;

	/** recorded, clone-generated, or none (specification section 4.1.1). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Voice|Provenance")
	FString CorpusSource;

	/** Provenance metadata: the platform hosting the voice clone, when
	 *  CorpusSource is clone-generated. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Voice|Provenance")
	FString ClonePlatform;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Voice|Provenance")
	FString CreationTool;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Voice|Provenance")
	FString Consent;

	/** Phoneme to viseme mapping from phonemes.json. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Voice|Lip Sync")
	TMap<FString, FString> VisemeByPhoneme;

	/** Word to phoneme sequence overrides from pronunciations.json. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Voice|Lip Sync")
	TMap<FString, FString> PronunciationByWord;

	/** Returns the viseme for a phoneme, or "sil". */
	FString VisemeFor(const FString& Phoneme) const;

	/** True if this voice is a trained model of the actor. */
	bool IsTrainedVoice() const
	{
		return Status == EVoiceModelStatus::Trained;
	}
};
