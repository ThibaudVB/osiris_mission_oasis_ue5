#include "OsirisFlashlightAnimInstance.h"
#include "OsirisFlashlightComponent.h"
#include "OsirisMedkitCarryComponent.h"
#include "GameFramework/Actor.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/Character.h"
#include "Components/SkeletalMeshComponent.h"

void UOsirisFlashlightAnimInstance::NativeUpdateAnimation(float DeltaSeconds)
{
    Super::NativeUpdateAnimation(DeltaSeconds);
    const AActor* Owner = GetOwningActor();
    const UOsirisMedkitCarryComponent* Medkit = Owner ? Owner->FindComponentByClass<UOsirisMedkitCarryComponent>() : nullptr;
    MedkitCarryAlpha = FMath::FInterpTo(MedkitCarryAlpha, Medkit && Medkit->IsCarrying() ? 1.f : 0.f, FMath::Max(0.f, DeltaSeconds), 10.f);
    const ACharacter* Character = Cast<ACharacter>(Owner);
    MedkitCrouchAlpha = FMath::FInterpTo(MedkitCrouchAlpha, Medkit && Medkit->IsCarrying() && Character && Character->IsCrouched() ? 1.f : 0.f, FMath::Max(0.f, DeltaSeconds), 10.f);
    const UOsirisFlashlightComponent* Equipment = Owner ? Owner->FindComponentByClass<UOsirisFlashlightComponent>() : nullptr;
    const APawn* Pawn = Cast<APawn>(Owner);
    // Keep natural locomotion hands for the human's own view. Observers still
    // see the equipped arm and flashlight; mannequin behavior is unchanged.
    const bool bHumanOwner = Pawn && Pawn->IsLocallyControlled() && GetSkelMeshComponent()
        && GetSkelMeshComponent()->GetFName() == TEXT("Body");
    const float Target = Equipment && Equipment->IsEquipped() && !bHumanOwner ? 1.f : 0.f;
    if (Pawn && GetSkelMeshComponent())
    {
        const FRotator Aim = Pawn->GetController() ? Pawn->GetControlRotation() : Pawn->GetBaseAimRotation();
        const float Pitch = FMath::Clamp(FRotator::NormalizeAxis(Aim.Pitch), -80.f, 80.f);
        const FVector Axis = GetSkelMeshComponent()->GetComponentQuat().UnrotateVector(-Pawn->GetActorRightVector());
        LookRotation = FQuat(Axis, FMath::DegreesToRadians(Pitch)).Rotator();
    }
    FlashlightOwnerGripAlpha = FMath::FInterpTo(FlashlightOwnerGripAlpha, Pawn && Pawn->IsLocallyControlled() ? Target : 0.f, FMath::Max(0.f, DeltaSeconds), 10.f);
    FlashlightGripAlpha = FMath::FInterpTo(FlashlightGripAlpha, Target, FMath::Max(0.f, DeltaSeconds), 10.f);
}
