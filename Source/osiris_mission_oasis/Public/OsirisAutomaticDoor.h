#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "OsirisAutomaticDoor.generated.h"

class UStaticMeshComponent;
class UBoxComponent;
class UAudioComponent;
class USoundBase;

USTRUCT()
struct FOsirisDoorMotion
{
    GENERATED_BODY()
    UPROPERTY() float From = 0.f;
    UPROPERTY() float To = 0.f;
    UPROPERTY() double StartedAt = 0.;
};

/** Three-panel station door. Server owns proximity, clients reproduce the same timed motion. */
UCLASS(Blueprintable)
class OSIRIS_MISSION_OASIS_API AOsirisAutomaticDoor : public AActor
{
    GENERATED_BODY()
public:
    AOsirisAutomaticDoor();
    virtual void Tick(float DeltaSeconds) override;
    virtual void OnConstruction(const FTransform& Transform) override;
    virtual void GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const override;

    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Door") TObjectPtr<UStaticMeshComponent> Frame;
    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Door") TObjectPtr<UStaticMeshComponent> Housing;
    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Door") TObjectPtr<UStaticMeshComponent> LeftLeaf;
    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Door") TObjectPtr<UStaticMeshComponent> RightLeaf;
    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Door") TObjectPtr<UStaticMeshComponent> UpperPanel;
    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Door") TObjectPtr<UBoxComponent> PassageBlocker;
    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Door") TObjectPtr<UAudioComponent> MotorAudio;

    // The blocker and proximity sensor use the bulkhead's maximum clear dimensions in centimetres.
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Door", meta=(ClampMin="90")) float OpeningWidth = 190.f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Door", meta=(ClampMin="192")) float OpeningHeight = 256.f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Door") float FloorOffset = -166.108856f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Door") float LeafDepth = -19.952586f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Door", meta=(ClampMin="0.2")) float TravelSeconds = 0.9f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Door", meta=(ClampMin="0.5")) float CloseDelay = 2.f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Door", meta=(ClampMin="150")) float ApproachDistance = 280.f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Door") TObjectPtr<USoundBase> OpenSound;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Door") TObjectPtr<USoundBase> CloseSound;
    UFUNCTION(BlueprintPure, Category="Door") float GetOpenAmount() const;

protected:
    virtual void BeginPlay() override;
    virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;

private:
    UPROPERTY() TObjectPtr<UStaticMeshComponent> LeftLatch;
    UPROPERTY() TObjectPtr<UStaticMeshComponent> RightLatch;
    UPROPERTY() TObjectPtr<UStaticMeshComponent> CentreLatches;
    UPROPERTY(ReplicatedUsing=OnRep_Motion) FOsirisDoorMotion Motion;
    UFUNCTION() void OnRep_Motion();
    void CheckApproach();
    bool HasPawnInSensor() const;
    void SetOpen(bool bOpen);
    void FitVisuals();
    void ApplyPose(float Alpha);
    double ServerTime() const;
    FTimerHandle SensorTimer;
    double LastOccupiedTime = 0.;
};
