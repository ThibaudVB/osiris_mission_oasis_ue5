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
    Housing = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Housing"));
    LeftLeaf = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("LeftLeaf"));
    RightLeaf = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("RightLeaf"));
    UpperPanel = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("UpperPanel"));
    LeftLatch = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("LeftLatch"));
    RightLatch = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("RightLatch"));
    CentreLatches = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("CentreLatches"));

    // The bulkhead closes the old rectangular aperture around the new housing.
    static ConstructorHelpers::FObjectFinder<UStaticMesh> FrameAsset(TEXT("/Game/FirstPerson/SciFiDoors/ONeal/SM_ONeal_Bulkhead"));
    Frame->SetupAttachment(RootComponent);
    Frame->SetStaticMesh(FrameAsset.Object);
    Frame->SetCollisionProfileName(TEXT("BlockAll"));

    static ConstructorHelpers::FObjectFinder<UStaticMesh> HousingAsset(TEXT("/Game/FirstPerson/SciFiDoors/ONeal/SM_ONeal_Frame"));
    static ConstructorHelpers::FObjectFinder<UStaticMesh> LeftAsset(TEXT("/Game/FirstPerson/SciFiDoors/ONeal/SM_ONeal_NegativePanel"));
    static ConstructorHelpers::FObjectFinder<UStaticMesh> RightAsset(TEXT("/Game/FirstPerson/SciFiDoors/ONeal/SM_ONeal_PositivePanel"));
    static ConstructorHelpers::FObjectFinder<UStaticMesh> UpperAsset(TEXT("/Game/FirstPerson/SciFiDoors/ONeal/SM_ONeal_UpperPanel"));
    static ConstructorHelpers::FObjectFinder<UStaticMesh> LeftLatchAsset(TEXT("/Game/FirstPerson/SciFiDoors/ONeal/SM_ONeal_NegativeLatch"));
    static ConstructorHelpers::FObjectFinder<UStaticMesh> RightLatchAsset(TEXT("/Game/FirstPerson/SciFiDoors/ONeal/SM_ONeal_PositiveLatch"));
    static ConstructorHelpers::FObjectFinder<UStaticMesh> CentreLatchesAsset(TEXT("/Game/FirstPerson/SciFiDoors/ONeal/SM_ONeal_CentreLatches"));
    Housing->SetStaticMesh(HousingAsset.Object);
    LeftLeaf->SetStaticMesh(LeftAsset.Object);
    RightLeaf->SetStaticMesh(RightAsset.Object);
    UpperPanel->SetStaticMesh(UpperAsset.Object);
    LeftLatch->SetStaticMesh(LeftLatchAsset.Object);
    RightLatch->SetStaticMesh(RightLatchAsset.Object);
    CentreLatches->SetStaticMesh(CentreLatchesAsset.Object);
    for (UStaticMeshComponent* Part : {Housing.Get(), LeftLeaf.Get(), RightLeaf.Get(), UpperPanel.Get(),
        LeftLatch.Get(), RightLatch.Get(), CentreLatches.Get()})
    {
        Part->SetupAttachment(RootComponent);
        Part->SetMobility(EComponentMobility::Movable);
        Part->SetCollisionProfileName(TEXT("NoCollision"));
        Part->SetGenerateOverlapEvents(false);
        Part->SetCanEverAffectNavigation(false);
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
    FitVisuals();
    ApplyPose(0.f);
}

void AOsirisAutomaticDoor::OnConstruction(const FTransform& Transform)
{
    Super::OnConstruction(Transform);
    FitVisuals();
    ApplyPose(0.f);
}

void AOsirisAutomaticDoor::BeginPlay()
{
    Super::BeginPlay();
    FitVisuals();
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
        const float Pitch = FMath::Clamp(1.15f / TravelSeconds, 0.5f, 2.f);
        MotorAudio->SetPitchMultiplier(Pitch);
        MotorAudio->Play(Elapsed * Pitch);
    }
}

void AOsirisAutomaticDoor::FitVisuals()
{
    // Restore the imported proportions on instances saved with the previous fit.
    const FVector Origin(0.f, LeafDepth, FloorOffset - 4.f);
    Frame->SetVisibility(true);
    Frame->EmptyOverrideMaterials();
    Frame->SetRelativeLocation(Origin);
    Housing->SetRelativeLocation(Origin);
    for (UStaticMeshComponent* Part : {Frame.Get(), Housing.Get(), LeftLeaf.Get(), RightLeaf.Get(), UpperPanel.Get(),
        LeftLatch.Get(), RightLatch.Get(), CentreLatches.Get()})
    {
        Part->SetRelativeScale3D(FVector::OneVector);
        Part->SetRelativeRotation(FRotator::ZeroRotator);
    }
}

void AOsirisAutomaticDoor::ApplyPose(float Alpha)
{
    // The catches withdraw first, then the side panels and the overhead panel slide away.
    const float Unlatch = FMath::SmoothStep(0.f, .22f, Alpha);
    const float Slide = FMath::SmoothStep(.18f, 1.f, Alpha);
    const FVector Origin = Housing->GetRelativeLocation();
    const float Travel = 105.f * Slide;
    LeftLeaf->SetRelativeLocation(Origin + FVector(-Travel, 0.f, 0.f));
    RightLeaf->SetRelativeLocation(Origin + FVector(Travel, 0.f, 0.f));
    UpperPanel->SetRelativeLocation(Origin + FVector(0.f, 0.f, 128.f * Slide));
    LeftLatch->SetRelativeLocation(Origin + FVector(-Travel, -2.f * Unlatch, -10.f * Unlatch));
    RightLatch->SetRelativeLocation(Origin + FVector(Travel, -2.f * Unlatch, -10.f * Unlatch));
    CentreLatches->SetRelativeLocation(Origin + FVector(-Travel - 7.f * Unlatch * (1.f - Slide), -Unlatch, 0.f));

    const float CentreZ = FloorOffset + OpeningHeight * 0.5f;
    PassageBlocker->SetRelativeLocation(FVector(0.f, LeafDepth, CentreZ));
    PassageBlocker->SetBoxExtent(FVector(OpeningWidth * 0.5f, 12.f, OpeningHeight * 0.5f));
    // Release only after enough clearance for a capsule. During closing, never
    // re-enable the blocker until shut; the sensor reverses any occupied closure.
    const bool bBlock = Alpha <= KINDA_SMALL_NUMBER || (Motion.To > 0.f && Motion.From == 0.f && Slide < .72f);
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
