#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "OsirisDroppedItemMovement.generated.h"

class UStaticMeshComponent;

/** Server-driven gravity with swept collision and no restitution or rigid-body bounce. */
UCLASS()
class OSIRIS_MISSION_OASIS_API UOsirisDroppedItemMovement : public UActorComponent
{
    GENERATED_BODY()
public:
    UOsirisDroppedItemMovement();
    void Initialize(UStaticMeshComponent* Mesh, AActor* Dropper);
    virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;
    UFUNCTION(BlueprintPure, Category="Inventory") bool IsSettled() const { return bSettled; }
private:
    UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Visual;
    TWeakObjectPtr<AActor> DroppedBy;
    float FallSpeed = 0.f;
    bool bSettled = false;
};
