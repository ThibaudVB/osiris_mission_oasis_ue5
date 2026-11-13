#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "OsirisMedkitCarryComponent.generated.h"

class UStaticMesh;
class UStaticMeshComponent;
class USkeletalMeshComponent;
class UInputComponent;

/** Presents the existing replicated Blueprint HasMedKit inventory item. */
UCLASS(ClassGroup=(Osiris), BlueprintType, meta=(BlueprintSpawnableComponent))
class OSIRIS_MISSION_OASIS_API UOsirisMedkitCarryComponent : public UActorComponent
{
    GENERATED_BODY()
public:
    UOsirisMedkitCarryComponent();
    virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Medkit") TObjectPtr<UStaticMesh> MedkitMesh;
    /** Model pivot is the centre of the carrying handle, in centimetres. */
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Medkit") FTransform GripAdjustment = FTransform::Identity;
    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Transient, Category="Medkit") TObjectPtr<UStaticMeshComponent> CarriedMedkit;
    UFUNCTION(BlueprintPure, Category="Medkit") bool IsCarrying() const;
    /** Release the non-flashlight inventory slot. The server owns the item and its fall. */
    UFUNCTION(BlueprintCallable, Category="Inventory") void DropInventoryItem();
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Inventory") TSubclassOf<AActor> MedkitPickupClass;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Inventory") TSubclassOf<AActor> FusePickupClass;
protected:
    virtual void BeginPlay() override;
    virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;
private:
    UPROPERTY(Transient) TObjectPtr<USkeletalMeshComponent> Body;
    bool bCalibrated = false;
    bool bDropRequested = false;
    TWeakObjectPtr<UInputComponent> BoundInput;
    UFUNCTION(Server, Reliable) void ServerDropInventoryItem();
    void DropInventoryItemOnServer();
    void BindDropInput();
    void RefreshPresentation();
};
