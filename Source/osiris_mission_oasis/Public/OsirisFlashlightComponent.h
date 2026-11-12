#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "OsirisFlashlightComponent.generated.h"

class UInputComponent;
class USkeletalMeshComponent;
class UStaticMesh;
class UStaticMeshComponent;
class UPrimitiveComponent;

/** Replicated equipment state; each machine attaches its own visuals to the animated hand. */
UCLASS(ClassGroup=(Osiris), BlueprintType, Blueprintable, meta=(BlueprintSpawnableComponent))
class OSIRIS_MISSION_OASIS_API UOsirisFlashlightComponent : public UActorComponent
{
    GENERATED_BODY()

public:
    UOsirisFlashlightComponent();
    virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;
    virtual void GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const override;

    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Flashlight") TObjectPtr<UStaticMesh> FlashlightMesh;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Flashlight") FName HandSocket = TEXT("hand_r");
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Flashlight") bool bStartEquipped = true;
    /** Small character-specific correction after automatic palm alignment. Model +X points toward the lens; +Z points toward the button. */
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Flashlight") FTransform GripAdjustment = FTransform::Identity;
    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Transient, Category="Flashlight") TObjectPtr<UStaticMeshComponent> WorldFlashlight;
    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Transient, Category="Flashlight") TObjectPtr<UStaticMeshComponent> FirstPersonFlashlight;

    UFUNCTION(BlueprintPure, Category="Flashlight") bool IsEquipped() const { return bEquipped; }
    UFUNCTION(BlueprintCallable, Category="Flashlight") void SetEquipped(bool bNewEquipped);
    UFUNCTION(BlueprintCallable, Category="Flashlight") void ToggleEquipped();

protected:
    virtual void BeginPlay() override;
    virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;

private:
    UPROPERTY(ReplicatedUsing=OnRep_Equipped) bool bEquipped = true;
    UPROPERTY(Transient) TObjectPtr<USkeletalMeshComponent> VisualBody;
    UPROPERTY(Transient) TObjectPtr<USkeletalMeshComponent> FirstPersonBody;
    TWeakObjectPtr<UInputComponent> BoundInput;
    bool bWorldGripCalibrated = false;
    bool bFirstPersonGripCalibrated = false;
    TOptional<bool> PendingClientEquip;
    TMap<TWeakObjectPtr<UPrimitiveComponent>, bool> StandingOwnerVisibility;

    UFUNCTION(Server, Reliable) void ServerSetEquipped(bool bNewEquipped);
    UFUNCTION() void OnRep_Equipped();
    void RefreshPresentation();
    void FindBodyMeshes();
    UStaticMeshComponent* CreateVisual(FName Name);
    void UpdateGrip(UStaticMeshComponent* Lamp, USkeletalMeshComponent* Body, bool& bCalibrated);
    void BindEquipmentInput();
    void UpdateCrouchOwnerVisibility();
};
