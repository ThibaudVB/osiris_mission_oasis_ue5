#include "OsirisGameUserSettings.h"
#include "Engine/Engine.h"


// ---------------------------------------------------------
// ACCÈS
// ---------------------------------------------------------

UOsirisGameUserSettings* UOsirisGameUserSettings::GetOsirisGameUserSettings()
{
	if (!GEngine)
	{
		return nullptr;
	}

	return Cast<UOsirisGameUserSettings>(
		GEngine->GetGameUserSettings()
	);
}


// ---------------------------------------------------------
// PRESET GLOBAL
// ---------------------------------------------------------

void UOsirisGameUserSettings::ApplyGraphicsPreset(
	EOsirisGraphicsPreset Preset)
{
	int32 QualityLevel = 2;

	switch (Preset)
	{
	case EOsirisGraphicsPreset::Low:
		QualityLevel = 0;
		break;

	case EOsirisGraphicsPreset::Medium:
		QualityLevel = 1;
		break;

	case EOsirisGraphicsPreset::High:
		QualityLevel = 2;
		break;

	case EOsirisGraphicsPreset::Epic:
		QualityLevel = 3;
		break;

	default:
		return;
	}

	SetOverallScalabilityLevel(QualityLevel);
	ApplySettings(false);
}


// ---------------------------------------------------------
// PRESET DEPUIS TEXTE
// ---------------------------------------------------------

void UOsirisGameUserSettings::ApplyGraphicsPresetFromString(
	const FString& PresetName)
{
	const FString Name =
		PresetName.TrimStartAndEnd().ToUpper();

	if (Name == TEXT("AUTO"))
	{
		AutoDetectGraphics();
		return;
	}

	if (Name == TEXT("BASSE") ||
		Name == TEXT("FAIBLE") ||
		Name == TEXT("LOW"))
	{
		ApplyGraphicsPreset(
			EOsirisGraphicsPreset::Low
		);
		return;
	}

	if (Name == TEXT("MOYENNE") ||
		Name == TEXT("MOYEN") ||
		Name == TEXT("MEDIUM"))
	{
		ApplyGraphicsPreset(
			EOsirisGraphicsPreset::Medium
		);
		return;
	}

	if (Name == TEXT("ÉLEVÉE") ||
		Name == TEXT("ELEVEE") ||
		Name == TEXT("ÉLEVÉ") ||
		Name == TEXT("ELEVE") ||
		Name == TEXT("HIGH"))
	{
		ApplyGraphicsPreset(
			EOsirisGraphicsPreset::High
		);
		return;
	}

	if (Name == TEXT("ÉPIQUE") ||
		Name == TEXT("EPIQUE") ||
		Name == TEXT("EPIC"))
	{
		ApplyGraphicsPreset(
			EOsirisGraphicsPreset::Epic
		);
	}
}


// ---------------------------------------------------------
// AUTO
// ---------------------------------------------------------

void UOsirisGameUserSettings::AutoDetectGraphics(
	int32 WorkScale)
{
	WorkScale = FMath::Max(1, WorkScale);

	RunHardwareBenchmark(
		WorkScale,
		1.0f,
		1.0f
	);

	ApplyHardwareBenchmarkResults();
}


// ---------------------------------------------------------
// QUALITÉ INDIVIDUELLE
// ---------------------------------------------------------

void UOsirisGameUserSettings::SetQualitySetting(
	EOsirisQualitySetting Setting,
	int32 Level,
	bool bApplyImmediately)
{
	Level = FMath::Clamp(Level, 0, 4);

	switch (Setting)
	{
	case EOsirisQualitySetting::ViewDistance:
		SetViewDistanceQuality(Level);
		break;

	case EOsirisQualitySetting::AntiAliasing:
		SetAntiAliasingQuality(Level);
		break;

	case EOsirisQualitySetting::Shadows:
		SetShadowQuality(Level);
		break;

	case EOsirisQualitySetting::GlobalIllumination:
		SetGlobalIlluminationQuality(Level);
		break;

	case EOsirisQualitySetting::Reflections:
		SetReflectionQuality(Level);
		break;

	case EOsirisQualitySetting::PostProcessing:
		SetPostProcessingQuality(Level);
		break;

	case EOsirisQualitySetting::Textures:
		SetTextureQuality(Level);
		break;

	case EOsirisQualitySetting::Effects:
		SetVisualEffectQuality(Level);
		break;

	case EOsirisQualitySetting::Foliage:
		SetFoliageQuality(Level);
		break;

	case EOsirisQualitySetting::Shading:
		SetShadingQuality(Level);
		break;

	default:
		return;
	}

	if (bApplyImmediately)
	{
		ApplySettings(false);
	}
}


// ---------------------------------------------------------
// QUALITÉ INDIVIDUELLE DEPUIS TEXTE
// ---------------------------------------------------------

void UOsirisGameUserSettings::SetQualitySettingFromString(
	EOsirisQualitySetting Setting,
	const FString& LevelName,
	bool bApplyImmediately)
{
	const FString Name =
		LevelName.TrimStartAndEnd().ToUpper();

	int32 Level = INDEX_NONE;

	if (Name == TEXT("BASSE") ||
		Name == TEXT("FAIBLE") ||
		Name == TEXT("LOW"))
	{
		Level = 0;
	}
	else if (Name == TEXT("MOYENNE") ||
		Name == TEXT("MOYEN") ||
		Name == TEXT("MEDIUM"))
	{
		Level = 1;
	}
	else if (Name == TEXT("ÉLEVÉE") ||
		Name == TEXT("ELEVEE") ||
		Name == TEXT("ÉLEVÉ") ||
		Name == TEXT("ELEVE") ||
		Name == TEXT("HIGH"))
	{
		Level = 2;
	}
	else if (Name == TEXT("ÉPIQUE") ||
		Name == TEXT("EPIQUE") ||
		Name == TEXT("EPIC"))
	{
		Level = 3;
	}
	else if (Name == TEXT("CINÉMATIQUE") ||
		Name == TEXT("CINEMATIQUE") ||
		Name == TEXT("CINEMATIC"))
	{
		Level = 4;
	}

	if (Level == INDEX_NONE)
	{
		return;
	}

	SetQualitySetting(
		Setting,
		Level,
		bApplyImmediately
	);
}


// ---------------------------------------------------------
// RÉSOLUTION
// ---------------------------------------------------------

bool UOsirisGameUserSettings::SetResolutionFromString(
	const FString& Resolution,
	bool bApplyImmediately)
{
	FString WidthString;
	FString HeightString;

	if (!Resolution.Split(
		TEXT("x"),
		&WidthString,
		&HeightString,
		ESearchCase::IgnoreCase))
	{
		return false;
	}

	WidthString =
		WidthString.TrimStartAndEnd();

	HeightString =
		HeightString.TrimStartAndEnd();

	if (!WidthString.IsNumeric() ||
		!HeightString.IsNumeric())
	{
		return false;
	}

	const int32 Width =
		FCString::Atoi(*WidthString);

	const int32 Height =
		FCString::Atoi(*HeightString);

	if (Width <= 0 || Height <= 0)
	{
		return false;
	}

	SetScreenResolution(
		FIntPoint(Width, Height)
	);

	if (bApplyImmediately)
	{
		ApplyResolutionSettings(false);
		ConfirmVideoMode();
		SaveSettings();
	}

	return true;
}


// ---------------------------------------------------------
// MODE D'AFFICHAGE
// ---------------------------------------------------------

void UOsirisGameUserSettings::SetOsirisWindowMode(
	EOsirisWindowMode Mode,
	bool bApplyImmediately)
{
	switch (Mode)
	{
	case EOsirisWindowMode::Fullscreen:
		SetFullscreenMode(
			EWindowMode::Fullscreen
		);
		break;

	case EOsirisWindowMode::Borderless:
		SetFullscreenMode(
			EWindowMode::WindowedFullscreen
		);
		break;

	case EOsirisWindowMode::Windowed:
		SetFullscreenMode(
			EWindowMode::Windowed
		);
		break;

	default:
		return;
	}

	if (bApplyImmediately)
	{
		ApplyResolutionSettings(false);
		ConfirmVideoMode();
		SaveSettings();
	}
}


// ---------------------------------------------------------
// MODE D'AFFICHAGE DEPUIS TEXTE
// ---------------------------------------------------------

void UOsirisGameUserSettings::SetWindowModeFromString(
	const FString& ModeName,
	bool bApplyImmediately)
{
	const FString Name =
		ModeName.TrimStartAndEnd().ToUpper();

	if (Name == TEXT("PLEIN ÉCRAN") ||
		Name == TEXT("PLEIN ECRAN") ||
		Name == TEXT("FULLSCREEN"))
	{
		SetOsirisWindowMode(
			EOsirisWindowMode::Fullscreen,
			bApplyImmediately
		);

		return;
	}

	if (Name == TEXT("PLEIN ÉCRAN FENÊTRÉ") ||
		Name == TEXT("PLEIN ECRAN FENETRE") ||
		Name == TEXT("BORDERLESS"))
	{
		SetOsirisWindowMode(
			EOsirisWindowMode::Borderless,
			bApplyImmediately
		);

		return;
	}

	if (Name == TEXT("FENÊTRÉ") ||
		Name == TEXT("FENETRE") ||
		Name == TEXT("WINDOWED"))
	{
		SetOsirisWindowMode(
			EOsirisWindowMode::Windowed,
			bApplyImmediately
		);
	}
}


// ---------------------------------------------------------
// VSYNC
// ---------------------------------------------------------

void UOsirisGameUserSettings::SetOsirisVSync(
	bool bEnabled,
	bool bApplyImmediately)
{
	SetVSyncEnabled(bEnabled);

	if (bApplyImmediately)
	{
		ApplySettings(false);
	}
}


// ---------------------------------------------------------
// LIMITE FPS
// ---------------------------------------------------------

void UOsirisGameUserSettings::SetOsirisFPSLimit(
	float FPS,
	bool bApplyImmediately)
{
	FPS = FMath::Max(0.0f, FPS);

	SetFrameRateLimit(FPS);

	if (bApplyImmediately)
	{
		ApplySettings(false);
	}
}


// ---------------------------------------------------------
// ÉCHELLE DE RÉSOLUTION
// ---------------------------------------------------------

void UOsirisGameUserSettings::SetOsirisResolutionScale(
	float Percentage,
	bool bApplyImmediately)
{
	float CurrentNormalized;
	float CurrentValue;
	float MinValue;
	float MaxValue;

	GetResolutionScaleInformationEx(
		CurrentNormalized,
		CurrentValue,
		MinValue,
		MaxValue
	);

	Percentage = FMath::Clamp(
		Percentage,
		MinValue,
		MaxValue
	);

	SetResolutionScaleValueEx(
		Percentage
	);

	if (bApplyImmediately)
	{
		ApplySettings(false);
	}
}


// ---------------------------------------------------------
// APPLY + SAVE
// ---------------------------------------------------------

void UOsirisGameUserSettings::ApplyAndSaveSettings()
{
	ApplySettings(false);
}


// ---------------------------------------------------------
// CONFIRMER MODE VIDÉO
// ---------------------------------------------------------

void UOsirisGameUserSettings::ConfirmDisplaySettings()
{
	ConfirmVideoMode();
	SaveSettings();
}


// ---------------------------------------------------------
// ANNULER MODE VIDÉO
// ---------------------------------------------------------

void UOsirisGameUserSettings::RevertDisplaySettings()
{
	RevertVideoMode();
	ApplyResolutionSettings(false);
}


// ---------------------------------------------------------
// AUDIO - SETTERS
// ---------------------------------------------------------

void UOsirisGameUserSettings::SetMasterVolume(
	float Value)
{
	MasterVolume = FMath::Clamp(
		Value,
		0.0f,
		1.0f
	);
}

void UOsirisGameUserSettings::SetMusicVolume(
	float Value)
{
	MusicVolume = FMath::Clamp(
		Value,
		0.0f,
		1.0f
	);
}

void UOsirisGameUserSettings::SetSFXVolume(
	float Value)
{
	SFXVolume = FMath::Clamp(
		Value,
		0.0f,
		1.0f
	);
}


// ---------------------------------------------------------
// AUDIO - GETTERS
// ---------------------------------------------------------

float UOsirisGameUserSettings::GetMasterVolume() const
{
	return MasterVolume;
}

float UOsirisGameUserSettings::GetMusicVolume() const
{
	return MusicVolume;
}

float UOsirisGameUserSettings::GetSFXVolume() const
{
	return SFXVolume;
}


// ---------------------------------------------------------
// AUDIO - SAVE
// ---------------------------------------------------------

void UOsirisGameUserSettings::SaveAudioSettings()
{
	SaveSettings();
}