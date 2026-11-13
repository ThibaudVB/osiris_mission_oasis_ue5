#include "OsirisDroppedItemMovement.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/Pawn.h"

UOsirisDroppedItemMovement::UOsirisDroppedItemMovement()
{
    PrimaryComponentTick.bCanEverTick = true;
}

void UOsirisDroppedItemMovement::Initialize(UStaticMeshComponent* Mesh, AActor* Dropper)
{
    Visual = Mesh;
    DroppedBy = Dropper;
}

void UOsirisDroppedItemMovement::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
    Super::TickComponent(DeltaTime, TickType, ThisTickFunction);
    AActor* Item = GetOwner();
    if (!Item || !Item->HasAuthority() || !Visual || !Visual->GetStaticMesh() || bSettled) return;

    FCollisionQueryParams Query(SCENE_QUERY_STAT(OsirisDrop), true, Item);
    Query.AddIgnoredActor(DroppedBy.Get());
    // Hands and player capsules must not become a floor for the dropped item.
    for (TActorIterator<APawn> Pawn(GetWorld()); Pawn; ++Pawn) Query.AddIgnoredActor(*Pawn);
    float Remaining = FMath::Min(FMath::Max(DeltaTime, 0.f), .25f);
    while (Remaining > SMALL_NUMBER)
    {
        const float Step = FMath::Min(Remaining, 1.f / 60.f);
        Remaining -= Step;
        FallSpeed = FMath::Min(FallSpeed + FMath::Max(0.f, -GetWorld()->GetGravityZ()) * Step, 2000.f);
        const FVector Delta(0.f, 0.f, -FallSpeed * Step);
        const FBoxSphereBounds Bounds = Visual->GetStaticMesh()->GetBounds().TransformBy(Visual->GetComponentTransform());
        FHitResult Hit;
        const bool bHit = GetWorld()->SweepSingleByChannel(Hit, Bounds.Origin, Bounds.Origin + Delta,
            FQuat::Identity, ECC_Visibility, FCollisionShape::MakeBox(Bounds.BoxExtent.ComponentMax(FVector(.5f))), Query);
        if (bHit)
        {
            Item->AddActorWorldOffset(Delta * Hit.Time + FVector(0.f, 0.f, .1f));
            FallSpeed = 0.f;
            bSettled = true;
            Item->ForceNetUpdate();
            SetComponentTickEnabled(false);
            break;
        }
        Item->AddActorWorldOffset(Delta);
    }
}
