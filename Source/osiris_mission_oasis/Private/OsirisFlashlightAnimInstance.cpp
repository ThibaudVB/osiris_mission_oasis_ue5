#include "OsirisFlashlightAnimInstance.h"
#include "OsirisFlashlightComponent.h"
#include "GameFramework/Actor.h"
#include "GameFramework/Pawn.h"

void UOsirisFlashlightAnimInstance::NativeUpdateAnimation(float DeltaSeconds)
{
    Super::NativeUpdateAnimation(DeltaSeconds);
    const AActor* Owner = GetOwningActor();
    const UOsirisFlashlightComponent* Equipment = Owner ? Owner->FindComponentByClass<UOsirisFlashlightComponent>() : nullptr;
    const float Target = Equipment && Equipment->IsEquipped() ? 1.f : 0.f;
    const APawn* Pawn = Cast<APawn>(Owner);
    FlashlightOwnerGripAlpha = FMath::FInterpTo(FlashlightOwnerGripAlpha, Pawn && Pawn->IsLocallyControlled() ? Target : 0.f, FMath::Max(0.f, DeltaSeconds), 10.f);
    FlashlightGripAlpha = FMath::FInterpTo(FlashlightGripAlpha, Target, FMath::Max(0.f, DeltaSeconds), 10.f);
}
