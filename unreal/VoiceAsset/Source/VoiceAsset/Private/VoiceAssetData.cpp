#include "VoiceAssetData.h"

FString UVoiceAssetData::VisemeFor(const FString& Phoneme) const
{
	if (const FString* Viseme = VisemeByPhoneme.Find(Phoneme))
	{
		return *Viseme;
	}
	return TEXT("sil");
}
