#include "OsirisAutomaticDoor.h"
#include "Components/StaticMeshComponent.h"
#include "Components/BoxComponent.h"
#include "Components/AudioComponent.h"
#include "Engine/World.h"
#include "GameFramework/GameStateBase.h"
#include "Net/UnrealNetwork.h"
#include "Sound/SoundBase.h"
#include "TimerManager.h"
#include "UObject/ConstructorHelpers.h"

AOsirisAutomaticDoor::AOsirisAutomaticDoor()
{
    PrimaryActorTick.bCanEverTick = true;
    PrimaryActorTick.bStartWithTickEnabled = false;
    bReplicates = true;
    SetReplicateMovement(false);
    SetNetUpdateFrequency(10.f);
    RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
    Frame = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Frame"));
    LeftLeaf = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("LeftLeaf"));
    RightLeaf = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("RightLeaf"));
    static ConstructorHelpers::FObjectFinder<UStaticMesh> FrameAsset(TEXT("/Game/Materials/Sci_fi_hallway/Models/SM_Doorway_01"));
    static ConstructorHelpers::FObjectFinder<UStaticMesh> LeafAsset(TEXT("/Game/Materials/Sci_fi_hallway/Models/SM_Door_half_01"));
    Frame->SetupAttachment(RootComponent);
    Frame->SetStaticMesh(FrameAsset.Object);
    Frame->SetCollisionProfileName(TEXT("BlockAll"));
    for (UStaticMeshComponent* Leaf : {LeftLeaf.Get(), RightLeaf.Get()})
    {
        Leaf->SetupAttachment(RootComponent);
        Leaf->SetStaticMesh(LeafAsset.Object);
        Leaf->SetMobility(EComponentMobility::Movable);
        Leaf->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Leaf->SetGenerateOverlapEvents(false);
        Leaf->SetCanEverAffectNavigation(false);
    }
    PassageBlocker = CreateDefaultSubobject<UBoxComponent>(TEXT("PassageBlocker"));
    PassageBlocker->SetupAttachment(RootComponent);
    PassageBlocker->SetCollisionProfileName(TEXT("BlockAll"));
    PassageBlocker->SetGenerateOverlapEvents(false);
    PassageBlocker->SetCanEverAffectNavigation(false);
    MotorAudio = CreateDefaultSubobject<UAudioComponent>(TEXT("MotorAudio"));
    MotorAudio->SetupAttachment(RootComponent);
    MotorAudio->bAutoActivate = false;
    MotorAudio->bOverrideAttenuation = true;
    MotorAudio->AttenuationOverrides.bAttenuate = true;
    MotorAudio->AttenuationOverrides.bSpatialize = true;
    MotorAudio->AttenuationOverrides.AttenuationShapeExtents = FVector(150.f, 0.f, 0.f);
    MotorAudio->AttenuationOverrides.FalloffDistance = 1600.f;
    MotorAudio->AttenuationOverrides.bEnableOcclusion = true;
    MotorAudio->AttenuationOverrides.OcclusionVolumeAttenuation = 0.35f;
    MotorAudio->AttenuationOverrides.OcclusionLowPassFilterFrequency = 1800.f;
    MotorAudio->SetVolumeMultiplier(0.65f);
}

void AOsirisAutomaticDoor::OnConstruction(const FTransform& Transform)
{
    Super::OnConstruction(Transform);
    ApplyPose(0.f);
}

void AOsirisAutomaticDoor::BeginPlay()
{
    Super::BeginPlay();
    ApplyPose(GetOpenAmount());
    SetActorTickEnabled(!FMath::IsNearlyEqual(GetOpenAmount(), Motion.To));
    if (HasAuthority())
    {
        LastOccupiedTime = ServerTime();
        CheckApproach();
        GetWorldTimerManager().SetTimer(SensorTimer, this, &AOsirisAutomaticDoor::CheckApproach, 0.1f, true);
    }
}

void AOsirisAutomaticDoor::EndPlay(const EEndPlayReason::Type Reason)
{
    GetWorldTimerManager().ClearTimer(SensorTimer);
    Super::EndPlay(Reason);
}

double AOsirisAutomaticDoor::ServerTime() const
{
    if (const AGameStateBase* State = GetWorld()->GetGameState()) return State->GetServerWorldTimeSeconds();
    return GetWorld()->GetTimeSeconds();
}

float AOsirisAutomaticDoor::GetOpenAmount() const
{
    const float Duration = FMath::Max(0.01f, TravelSeconds * FMath::Abs(Motion.To - Motion.From));
    const float T = FMath::Clamp(float((ServerTime() - Motion.StartedAt) / Duration), 0.f, 1.f);
    return FMath::Lerp(Motion.From, Motion.To, T * T * (3.f - 2.f * T));
}

bool AOsirisAutomaticDoor::HasPawnInSensor() const
{
    const FVector Centre(0.f, LeafDepth, FloorOffset + OpeningHeight * 0.5f);
    const FVector Extent(OpeningWidth * 0.5f + 35.f, ApproachDistance, OpeningHeight * 0.5f + 25.f);
    FCollisionObjectQueryParams Objects(ECC_Pawn);
    FCollisionQueryParams Params(SCENE_QUERY_STAT(AutomaticDoorSensor), false, this);
    return GetWorld()->OverlapAnyTestByObjectType(GetActorTransform().TransformPosition(Centre), GetActorQuat(),
        Objects, FCollisionShape::MakeBox(Extent * GetActorScale3D().GetAbs()), Params);
}

void AOsirisAutomaticDoor::CheckApproach()
{
    if (HasPawnInSensor())
    {
        LastOccupiedTime = ServerTime();
        SetOpen(true);
    }
    else if (ServerTime() - LastOccupiedTime >= CloseDelay) SetOpen(false);
}

void AOsirisAutomaticDoor::SetOpen(bool bOpen)
{
    if (!HasAuthority() || Motion.To == (bOpen ? 1.f : 0.f)) return;
    Motion.From = GetOpenAmount();
    Motion.To = bOpen ? 1.f : 0.f;
    Motion.StartedAt = ServerTime();
    ForceNetUpdate();
    OnRep_Motion();
}

void AOsirisAutomaticDoor::OnRep_Motion()
{
    SetActorTickEnabled(true);
    ApplyPose(GetOpenAmount());
    // Joining clients receive the current pose without replaying an old sound.
    const float Elapsed = FMath::Max(0.f, float(ServerTime() - Motion.StartedAt));
    if (GetNetMode() != NM_DedicatedServer && Elapsed < TravelSeconds * FMath::Abs(Motion.To - Motion.From))
    {
        MotorAudio->Stop();
        MotorAudio->SetSound(Motion.To > 0.f ? OpenSound : CloseSound);
        MotorAudio->Play(Elapsed);
    }
}

void AOsirisAutomaticDoor::ApplyPose(float Alpha)
{
    const float HalfWidth = OpeningWidth * 0.25f;
    const float CentreZ = FloorOffset + OpeningHeight * 0.5f;
    const float Travel = OpeningWidth * 0.5f + 6.f;
    const FVector Scale(OpeningWidth * 0.5f / 71.170684f, 1.f, OpeningHeight / 219.742248f);
    LeftLeaf->SetRelativeScale3D(Scale);
    RightLeaf->SetRelativeScale3D(Scale);
    RightLeaf->SetRelativeRotation(FRotator(0.f, 180.f, 0.f));
    LeftLeaf->SetRelativeLocation(FVector(-HalfWidth - Alpha * Travel, LeafDepth, CentreZ));
    RightLeaf->SetRelativeLocation(FVector(HalfWidth + Alpha * Travel, LeafDepth, CentreZ));
    PassageBlocker->SetRelativeLocation(FVector(0.f, LeafDepth, CentreZ));
    PassageBlocker->SetBoxExtent(FVector(OpeningWidth * 0.5f, 12.f, OpeningHeight * 0.5f));
    // Release only after enough clearance for a capsule. During closing, never
    // re-enable the blocker until shut; the sensor reverses any occupied closure.
    const bool bBlock = Alpha <= KINDA_SMALL_NUMBER || (Motion.To > 0.f && Motion.From == 0.f && Alpha < .65f);
    PassageBlocker->SetCollisionEnabled(bBlock ? ECollisionEnabled::QueryAndPhysics : ECollisionEnabled::NoCollision);
    MotorAudio->SetRelativeLocation(FVector(0.f, 0.f, CentreZ));
}

void AOsirisAutomaticDoor::Tick(float DeltaSeconds)
{
    Super::Tick(DeltaSeconds);
    if (HasAuthority() && Motion.To == 0.f && HasPawnInSensor())
    {
        LastOccupiedTime = ServerTime();
        SetOpen(true);
    }
    const float Alpha = GetOpenAmount();
    ApplyPose(Alpha);
    if (FMath::IsNearlyEqual(Alpha, Motion.To)) SetActorTickEnabled(false);
}

void AOsirisAutomaticDoor::GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const
{
    Super::GetLifetimeReplicatedProps(OutLifetimeProps);
    DOREPLIFETIME(AOsirisAutomaticDoor, Motion);
}
