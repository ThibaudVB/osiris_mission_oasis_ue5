#include "OsirisMedkitCarryComponent.h"
#include "OsirisFlashlightAnimInstance.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "GameFramework/Character.h"
#include "Math/RotationMatrix.h"
#include "UObject/UnrealType.h"

UOsirisMedkitCarryComponent::UOsirisMedkitCarryComponent()
{
    PrimaryComponentTick.bCanEverTick = true;
    PrimaryComponentTick.TickGroup = TG_PostUpdateWork;
}

bool UOsirisMedkitCarryComponent::IsCarrying() const
{
    const AActor* Owner = GetOwner();
    const FBoolProperty* Inventory = Owner ? FindFProperty<FBoolProperty>(Owner->GetClass(), TEXT("HasMedKit")) : nullptr;
    return Inventory && Inventory->GetPropertyValue_InContainer(Owner);
}

void UOsirisMedkitCarryComponent::BeginPlay()
{
    Super::BeginPlay();
    CarriedMedkit = NewObject<UStaticMeshComponent>(GetOwner(), TEXT("MedkitLeftHand"));
    GetOwner()->AddInstanceComponent(CarriedMedkit);
    CarriedMedkit->SetMobility(EComponentMobility::Movable);
    CarriedMedkit->SetStaticMesh(MedkitMesh);
    CarriedMedkit->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    CarriedMedkit->SetGenerateOverlapEvents(false);
    CarriedMedkit->SetCanEverAffectNavigation(false);
    CarriedMedkit->ComponentTags.Add(TEXT("OsirisMedkitVisual"));
    CarriedMedkit->RegisterComponent();
    RefreshPresentation();
}

void UOsirisMedkitCarryComponent::RefreshPresentation()
{
    if (!CarriedMedkit) return;
    const ACharacter* Character = Cast<ACharacter>(GetOwner());
    USkeletalMeshComponent* Candidate = Character ? Character->GetMesh() : nullptr;
    TInlineComponentArray<USkeletalMeshComponent*> Meshes(GetOwner());
    for (USkeletalMeshComponent* Mesh : Meshes)
        if (Mesh->GetFName() == TEXT("Body") && Mesh->DoesSocketExist(TEXT("hand_l"))) Candidate = Mesh;
    if (Body != Candidate) { Body = Candidate; bCalibrated = false; }
    const bool bShow = IsCarrying() && Body && MedkitMesh && Body->DoesSocketExist(TEXT("hand_l"));
    CarriedMedkit->SetHiddenInGame(!bShow);
    // A physical world object: the owner sees it by looking down to the left.
    // Keep it visible when the owner's crouched body is hidden.
    CarriedMedkit->SetOwnerNoSee(false);
    if (!bShow) { bCalibrated = false; return; }
    if (CarriedMedkit->GetAttachParent() != Body)
    {
        CarriedMedkit->AttachToComponent(Body, FAttachmentTransformRules::SnapToTargetNotIncludingScale, TEXT("hand_l"));
        bCalibrated = false;
    }
    const UOsirisFlashlightAnimInstance* Pose = Cast<UOsirisFlashlightAnimInstance>(Body->GetAnimInstance());
    if (bCalibrated || (Pose && Pose->MedkitCarryAlpha < .98f)) return;
    const FTransform Hand = Body->GetSocketTransform(TEXT("hand_l"), RTS_World);
    FVector Grip = Hand.GetLocation();
    if (Body->DoesSocketExist(TEXT("middle_01_l")) && Body->DoesSocketExist(TEXT("middle_03_l")))
        Grip = (Body->GetSocketLocation(TEXT("middle_01_l")) + Body->GetSocketLocation(TEXT("middle_03_l"))) * .5f;
    const FQuat Orientation = FRotationMatrix::MakeFromXZ(GetOwner()->GetActorForwardVector(), FVector::UpVector).ToQuat();
    CarriedMedkit->SetRelativeTransform(GripAdjustment * FTransform(Orientation, Grip).GetRelativeTransform(Hand));
    bCalibrated = true;
}

void UOsirisMedkitCarryComponent::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
    Super::TickComponent(DeltaTime, TickType, ThisTickFunction);
    RefreshPresentation();
}

void UOsirisMedkitCarryComponent::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
    if (CarriedMedkit) CarriedMedkit->DestroyComponent();
    Super::EndPlay(EndPlayReason);
}
