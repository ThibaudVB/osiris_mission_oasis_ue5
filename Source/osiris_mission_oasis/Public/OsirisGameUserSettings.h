#pragma once

#include "CoreMinimal.h"
#include "GameFramework/GameUserSettings.h"
#include "OsirisGameUserSettings.generated.h"


// ---------------------------------------------------------
// PRESETS GRAPHIQUES
// ---------------------------------------------------------

UENUM(BlueprintType)
enum class EOsirisGraphicsPreset : uint8
{
	Low		UMETA(DisplayName = "Faible"),
	Medium	UMETA(DisplayName = "Moyenne"),
	High	UMETA(DisplayName = "Élevée"),
	Epic	UMETA(DisplayName = "Épique")
};


// ---------------------------------------------------------
// RÉGLAGES GRAPHIQUES INDIVIDUELS
// ---------------------------------------------------------

UENUM(BlueprintType)
enum class EOsirisQualitySetting : uint8
{
	ViewDistance		UMETA(DisplayName = "Distance d'affichage"),
	AntiAliasing		UMETA(DisplayName = "Anti-Aliasing"),
	Shadows				UMETA(DisplayName = "Ombres"),
	GlobalIllumination	UMETA(DisplayName = "Illumination globale"),
	Reflections			UMETA(DisplayName = "Réflexions"),
	PostProcessing		UMETA(DisplayName = "Post-traitement"),
	Textures			UMETA(DisplayName = "Textures"),
	Effects				UMETA(DisplayName = "Effets"),
	Foliage				UMETA(DisplayName = "Végétation"),
	Shading				UMETA(DisplayName = "Shading")
};


// ---------------------------------------------------------
// MODES D'AFFICHAGE
// ---------------------------------------------------------

UENUM(BlueprintType)
enum class EOsirisWindowMode : uint8
{
	Fullscreen	UMETA(DisplayName = "Plein écran"),
	Borderless	UMETA(DisplayName = "Plein écran fenêtré"),
	Windowed	UMETA(DisplayName = "Fenêtré")
};


// ---------------------------------------------------------
// GAME USER SETTINGS
// ---------------------------------------------------------

UCLASS(Config = GameUserSettings)
class OSIRIS_MISSION_OASIS_API UOsirisGameUserSettings : public UGameUserSettings
{
	GENERATED_BODY()

public:

	// -----------------------------------------------------
	// ACCÈS
	// -----------------------------------------------------

	UFUNCTION(BlueprintPure, Category = "Osiris|Settings")
	static UOsirisGameUserSettings* GetOsirisGameUserSettings();


	// -----------------------------------------------------
	// PRESETS GRAPHIQUES
	// -----------------------------------------------------

	UFUNCTION(BlueprintCallable, Category = "Osiris|Graphics")
	void ApplyGraphicsPreset(
		EOsirisGraphicsPreset Preset
	);

	UFUNCTION(BlueprintCallable, Category = "Osiris|Graphics")
	void ApplyGraphicsPresetFromString(
		const FString& PresetName
	);


	// -----------------------------------------------------
	// DÉTECTION AUTOMATIQUE
	// -----------------------------------------------------

	UFUNCTION(BlueprintCallable, Category = "Osiris|Graphics")
	void AutoDetectGraphics(
		int32 WorkScale = 10
	);


	// -----------------------------------------------------
	// QUALITÉ GRAPHIQUE PERSONNALISÉE
	// -----------------------------------------------------

	UFUNCTION(BlueprintCallable, Category = "Osiris|Graphics")
	void SetQualitySetting(
		EOsirisQualitySetting Setting,
		int32 Level,
		bool bApplyImmediately = true
	);

	UFUNCTION(BlueprintCallable, Category = "Osiris|Graphics")
	void SetQualitySettingFromString(
		EOsirisQualitySetting Setting,
		const FString& LevelName,
		bool bApplyImmediately = true
	);


	// -----------------------------------------------------
	// RÉSOLUTION
	// -----------------------------------------------------

	UFUNCTION(BlueprintCallable, Category = "Osiris|Display")
	bool SetResolutionFromString(
		const FString& Resolution,
		bool bApplyImmediately = true
	);


	// -----------------------------------------------------
	// MODE D'AFFICHAGE
	// -----------------------------------------------------

	UFUNCTION(BlueprintCallable, Category = "Osiris|Display")
	void SetOsirisWindowMode(
		EOsirisWindowMode Mode,
		bool bApplyImmediately = true
	);

	UFUNCTION(BlueprintCallable, Category = "Osiris|Display")
	void SetWindowModeFromString(
		const FString& ModeName,
		bool bApplyImmediately = true
	);


	// -----------------------------------------------------
	// VSYNC
	// -----------------------------------------------------

	UFUNCTION(BlueprintCallable, Category = "Osiris|Display")
	void SetOsirisVSync(
		bool bEnabled,
		bool bApplyImmediately = true
	);


	// -----------------------------------------------------
	// LIMITE FPS
	// -----------------------------------------------------

	UFUNCTION(BlueprintCallable, Category = "Osiris|Display")
	void SetOsirisFPSLimit(
		float FPS,
		bool bApplyImmediately = true
	);


	// -----------------------------------------------------
	// ÉCHELLE DE RÉSOLUTION
	// -----------------------------------------------------

	UFUNCTION(BlueprintCallable, Category = "Osiris|Graphics")
	void SetOsirisResolutionScale(
		float Percentage,
		bool bApplyImmediately = true
	);


	// -----------------------------------------------------
	// APPLY / SAVE
	// -----------------------------------------------------

	UFUNCTION(BlueprintCallable, Category = "Osiris|Graphics")
	void ApplyAndSaveSettings();

	UFUNCTION(BlueprintCallable, Category = "Osiris|Display")
	void ConfirmDisplaySettings();

	UFUNCTION(BlueprintCallable, Category = "Osiris|Display")
	void RevertDisplaySettings();

	// -----------------------------------------------------
    // GRAPHICS - GETTERS
    // -----------------------------------------------------

	UFUNCTION(BlueprintPure, Category = "Osiris|Graphics")
	FString GetCurrentResolutionString() const;

	UFUNCTION(BlueprintPure, Category = "Osiris|Display")
	FString GetCurrentWindowModeString() const;

	UFUNCTION(BlueprintPure, Category = "Osiris|Graphics")
	FString GetOverallGraphicsQualityString() const;

	UFUNCTION(BlueprintPure, Category = "Osiris|Graphics")
	FString GetQualitySettingString(
		EOsirisQualitySetting Setting
	) const;

	UFUNCTION(BlueprintPure, Category = "Osiris|Display")
	bool GetOsirisVSync() const;

	UFUNCTION(BlueprintPure, Category = "Osiris|Display")
	float GetOsirisFPSLimit() const;

	UFUNCTION(BlueprintPure, Category = "Osiris|Graphics")
	float GetOsirisResolutionScale() const;


	// -----------------------------------------------------
	// GRAPHICS - SAVE
	// -----------------------------------------------------

	UFUNCTION(BlueprintCallable, Category = "Osiris|Graphics")
	void SaveGraphicsSettings();


	// -----------------------------------------------------
	// AUDIO - SETTERS
	// -----------------------------------------------------

	UFUNCTION(BlueprintCallable, Category = "Osiris|Audio")
	void SetMasterVolume(float Value);

	UFUNCTION(BlueprintCallable, Category = "Osiris|Audio")
	void SetMusicVolume(float Value);

	UFUNCTION(BlueprintCallable, Category = "Osiris|Audio")
	void SetSFXVolume(float Value);


	// -----------------------------------------------------
	// AUDIO - GETTERS
	// -----------------------------------------------------

	UFUNCTION(BlueprintPure, Category = "Osiris|Audio")
	float GetMasterVolume() const;

	UFUNCTION(BlueprintPure, Category = "Osiris|Audio")
	float GetMusicVolume() const;

	UFUNCTION(BlueprintPure, Category = "Osiris|Audio")
	float GetSFXVolume() const;


	// -----------------------------------------------------
	// AUDIO - SAVE
	// -----------------------------------------------------

	UFUNCTION(BlueprintCallable, Category = "Osiris|Audio")
	void SaveAudioSettings();

	UFUNCTION(BlueprintCallable, Category = "Osiris|Display")
	void SetFPSLimitFromString(const FString& FPSLimit);

	UFUNCTION(BlueprintPure, Category = "Osiris|Display")
	FString GetFPSLimitString() const;


protected:

	// -----------------------------------------------------
	// VALEURS AUDIO SAUVEGARDÉES
	// -----------------------------------------------------

	UPROPERTY(Config)
	float MasterVolume = 0.8f;

	UPROPERTY(Config)
	float MusicVolume = 0.6f;

	UPROPERTY(Config)
	float SFXVolume = 0.75f;
};