#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "VoiceAssetTypes.h"
#include "VoiceActorSpeakerComponent.generated.h"

class UVoiceAssetData;

DECLARE_DYNAMIC_MULTICAST_DELEGATE_OneParam(FOnVoiceVisemeTimeline,
	FVoiceSynthesisResult, Result);
DECLARE_DYNAMIC_MULTICAST_DELEGATE(FOnVoiceLineFinished);

/**
 * A character's voice. Attach to a character, assign a VoiceAssetData,
 * and call Speak. Pronunciations are resolved from the package first,
 * synthesis is delegated to the configured provider, and viseme events
 * are broadcast for the character's facial rig to consume. This mirrors
 * the Unity VoiceActorSpeaker API surface, because the package, not the
 * engine, is the standard (specification section 2.1).
 *
 * The default text analysis in this skeleton is deliberately minimal: it
 * resolves package pronunciations and treats unknown words as a neutral
 * vowel sequence. A production implementation substitutes a full
 * grapheme to phoneme stage behind ResolvePhonemes.
 */
UCLASS(ClassGroup = (Voice), meta = (BlueprintSpawnableComponent))
class VOICEASSET_API UVoiceActorSpeakerComponent : public UActorComponent
{
	GENERATED_BODY()

public:
	UVoiceActorSpeakerComponent();

	/** The voice this character speaks with. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Voice")
	UVoiceAssetData* Voice;

	/** Broadcast with the synthesis result when a line starts. */
	UPROPERTY(BlueprintAssignable, Category = "Voice")
	FOnVoiceVisemeTimeline OnVisemeTimeline;

	/** Broadcast when a line finishes. */
	UPROPERTY(BlueprintAssignable, Category = "Voice")
	FOnVoiceLineFinished OnLineFinished;

	/** Speak a line with the neutral delivery. */
	UFUNCTION(BlueprintCallable, Category = "Voice")
	void Speak(const FString& Line);

	/** Speak a line with a named delivery preset from the package. */
	UFUNCTION(BlueprintCallable, Category = "Voice")
	void SpeakWithEmotion(const FString& Line, const FString& Emotion);

	/**
	 * Resolve a line to a phoneme sequence. Package pronunciations take
	 * precedence, per specification section 6.3.
	 */
	TArray<FString> ResolvePhonemes(const FString& Line) const;
};
