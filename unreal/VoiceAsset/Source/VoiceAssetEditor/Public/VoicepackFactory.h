#pragma once

#include "CoreMinimal.h"
#include "Factories/Factory.h"
#include "VoicepackFactory.generated.h"

class UVoiceAssetData;

/**
 * Importer factory stub for .voicepack packages (Voice Asset Format,
 * specification version 1.0.0). A production implementation performs the
 * following, in order:
 *
 *   1. Open the file as a ZIP archive and read manifest.json.
 *   2. Validate the package: required entries present, model.status
 *      declared and valid (specification section 7), every content hash
 *      matching (section 4.3), and the phoneme mapping covering the
 *      required viseme set (section 6.1). Refuse an invalid package.
 *      The reference validator is tools/voicepack.py in this repository.
 *   3. Create a UVoiceAssetData and copy the identity, credit, license,
 *      provenance (including corpus source and, for clone-generated
 *      corpora, the clone platform), model declaration, phoneme to
 *      viseme mapping, and pronunciation table into it. The model status
 *      must not be stripped or altered.
 *
 * ZIP reading and JSON parsing are intentionally not implemented in this
 * skeleton; the factory currently declines every import so that no
 * partially specified asset can be produced silently.
 */
UCLASS()
class VOICEASSETEDITOR_API UVoicepackFactory : public UFactory
{
	GENERATED_BODY()

public:
	UVoicepackFactory();

	virtual UObject* FactoryCreateFile(
		UClass* InClass, UObject* InParent, FName InName, EObjectFlags Flags,
		const FString& Filename, const TCHAR* Parms, FFeedbackContext* Warn,
		bool& bOutOperationCanceled) override;
};
