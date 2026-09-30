#pragma once

#include "CoreMinimal.h"
#include "GameFramework/GameUserSettings.h"
#include "OsirisGameUserSettings.generated.h"


// Presets globaux simples
UENUM(BlueprintType)
enum class EOsirisGraphicsPreset : uint8
{
	Low		UMETA(DisplayName = "Faible"),
	Medium	UMETA(DisplayName = "Moyenne"),
	High	UMETA(DisplayName = "Élevée"),
	Epic	UMETA(DisplayName = "Épique")
};


// Réglages individuels pour le futur mode "Personnalisé"
UENUM(BlueprintType)
enum class EOsirisQualitySetting : uint8
{
	ViewDistance		 UMETA(DisplayName = "Distance d'affichage"),
	AntiAliasing		 UMETA(DisplayName = "Anti-Aliasing"),
	Shadows				 UMETA(DisplayName = "Ombres"),
	GlobalIllumination	 UMETA(DisplayName = "Illumination globale"),
	Reflections			 UMETA(DisplayName = "Réflexions"),
	PostProcessing		 UMETA(DisplayName = "Post-traitement"),
	Textures			 UMETA(DisplayName = "Textures"),
	Effects				 UMETA(DisplayName = "Effets"),
	Foliage				 UMETA(DisplayName = "Végétation"),
	Shading				 UMETA(DisplayName = "Shading")
};


// Modes d'affichage simplifiés
UENUM(BlueprintType)
enum class EOsirisWindowMode : uint8
{
	Fullscreen	UMETA(DisplayName = "Plein écran"),
	Borderless	UMETA(DisplayName = "Plein écran fenêtré"),
	Windowed	UMETA(DisplayName = "Fenêtré")
};


UCLASS(Config = GameUserSettings)
class OSIRIS_MISSION_OASIS_API UOsirisGameUserSettings : public UGameUserSettings
{
	GENERATED_BODY()

public:

	// Récupère directement notre GameUserSettings depuis Blueprint
	UFUNCTION(BlueprintPure, Category = "Osiris|Graphics")
	static UOsirisGameUserSettings* GetOsirisGameUserSettings();


	// PRESETS ------------------------------------------------

	UFUNCTION(BlueprintCallable, Category = "Osiris|Graphics")
	void ApplyGraphicsPreset(EOsirisGraphicsPreset Preset);

	UFUNCTION(BlueprintCallable, Category = "Osiris|Graphics")
	void ApplyGraphicsPresetFromString(const FString& PresetName);


	// AUTO ---------------------------------------------------

	UFUNCTION(BlueprintCallable, Category = "Osiris|Graphics")
	void AutoDetectGraphics(int32 WorkScale = 10);


	// QUALITÉ PERSONNALISÉE ---------------------------------

	UFUNCTION(BlueprintCallable, Category = "Osiris|Graphics")
	void SetQualitySetting(
		EOsirisQualitySetting Setting,
		int32 Level,
		bool bApplyImmediately = true
	);


	// RÉSOLUTION ---------------------------------------------

	UFUNCTION(BlueprintCallable, Category = "Osiris|Display")
	bool SetResolutionFromString(
		const FString& Resolution,
		bool bApplyImmediately = true
	);


	// MODE D'AFFICHAGE ---------------------------------------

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


	// VSYNC --------------------------------------------------

	UFUNCTION(BlueprintCallable, Category = "Osiris|Display")
	void SetOsirisVSync(
		bool bEnabled,
		bool bApplyImmediately = true
	);


	// LIMITE FPS --------------------------------------------

	UFUNCTION(BlueprintCallable, Category = "Osiris|Display")
	void SetOsirisFPSLimit(
		float FPS,
		bool bApplyImmediately = true
	);


	// ÉCHELLE DE RÉSOLUTION ---------------------------------

	UFUNCTION(BlueprintCallable, Category = "Osiris|Graphics")
	void SetOsirisResolutionScale(
		float Percentage,
		bool bApplyImmediately = true
	);


	// APPLIQUER / SAUVEGARDER -------------------------------

	UFUNCTION(BlueprintCallable, Category = "Osiris|Graphics")
	void ApplyAndSaveSettings();


	// Confirmation du changement de résolution
	UFUNCTION(BlueprintCallable, Category = "Osiris|Display")
	void ConfirmDisplaySettings();


	// Annulation du changement de résolution
	UFUNCTION(BlueprintCallable, Category = "Osiris|Display")
	void RevertDisplaySettings();
};

