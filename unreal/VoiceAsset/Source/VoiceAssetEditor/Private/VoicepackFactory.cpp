#include "VoicepackFactory.h"
#include "VoiceAssetData.h"

UVoicepackFactory::UVoicepackFactory()
{
	Formats.Add(TEXT("voicepack;Voice Asset Package"));
	SupportedClass = UVoiceAssetData::StaticClass();
	bCreateNew = false;
	bEditorImport = true;
}

UObject* UVoicepackFactory::FactoryCreateFile(
	UClass* InClass, UObject* InParent, FName InName, EObjectFlags Flags,
	const FString& Filename, const TCHAR* Parms, FFeedbackContext* Warn,
	bool& bOutOperationCanceled)
{
	// Stub: see the class comment in VoicepackFactory.h for the full
	// import procedure this factory is specified to perform. Returning
	// nullptr declines the import rather than producing an asset that
	// does not faithfully carry the package.
	bOutOperationCanceled = false;
	return nullptr;
}
