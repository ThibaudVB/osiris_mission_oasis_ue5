#pragma once

#include "CoreMinimal.h"
#include "Animation/AnimInstance.h"
#include "OsirisFlashlightAnimInstance.generated.h"

/** Supplies a smooth, replicated-equipment-driven alpha to the right-arm pose layer. */
UCLASS(Transient, Blueprintable)
class OSIRIS_MISSION_OASIS_API UOsirisFlashlightAnimInstance : public UAnimInstance
{
    GENERATED_BODY()
public:
    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Transient, Category="Medkit") float MedkitCarryAlpha = 0.f;
    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Transient, Category="Medkit") float MedkitCrouchAlpha = 0.f;
    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Transient, Category="Flashlight") float FlashlightGripAlpha = 0.f;
    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Transient, Category="Flashlight") float FlashlightOwnerGripAlpha = 0.f;
    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Transient, Category="Flashlight") FRotator LookRotation = FRotator::ZeroRotator;
    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Transient, Category="Flashlight") FVector OwnerHandTarget = FVector::ZeroVector;
    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Transient, Category="Flashlight") FVector OwnerElbowTarget = FVector::ZeroVector;
    virtual void NativeUpdateAnimation(float DeltaSeconds) override;
};
