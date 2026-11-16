#pragma once

#include "CoreMinimal.h"
#include "VoiceAssetTypes.generated.h"

/**
 * Model status of a voice package, per the honesty rule of the Voice
 * Asset Format specification, section 7. Reference means the package
 * holds a reference implementation; its output is placeholder synthesis
 * and is not the actor's voice. The status must be surfaced wherever the
 * voice is presented and must never be stripped by an importer.
 */
UENUM(BlueprintType)
enum class EVoiceModelStatus : uint8
{
	Trained,
	Reference
};

/** A viseme event emitted during speech, for lip synchronization. */
USTRUCT(BlueprintType)
struct FVoiceVisemeEvent
{
	GENERATED_BODY()

	/** Viseme identifier from the required viseme set (SPEC section 6.1). */
	UPROPERTY(BlueprintReadOnly, Category = "Voice")
	FString Viseme;

	UPROPERTY(BlueprintReadOnly, Category = "Voice")
	float TimeSeconds = 0.0f;

	UPROPERTY(BlueprintReadOnly, Category = "Voice")
	float DurationSeconds = 0.0f;
};

/** The result of a synthesis request. */
USTRUCT(BlueprintType)
struct FVoiceSynthesisResult
{
	GENERATED_BODY()

	/** Viseme timeline for the line, in spoken order. */
	UPROPERTY(BlueprintReadOnly, Category = "Voice")
	TArray<FVoiceVisemeEvent> Visemes;

	/**
	 * True if the audio was produced by a reference implementation.
	 * Reference output is placeholder synthesis and is not the actor's
	 * voice (specification section 7).
	 */
	UPROPERTY(BlueprintReadOnly, Category = "Voice")
	bool bIsReferenceOutput = false;
};
