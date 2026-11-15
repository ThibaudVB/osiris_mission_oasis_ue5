#include "OsirisFlashlightComponent.h"
#include "OsirisFlashlightAnimInstance.h"
#include "Components/InputComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "GameFramework/Character.h"
#include "InputCoreTypes.h"
#include "Math/RotationMatrix.h"
#include "Net/UnrealNetwork.h"

UOsirisFlashlightComponent::UOsirisFlashlightComponent()
{
    PrimaryComponentTick.bCanEverTick = true;
    PrimaryComponentTick.TickGroup = TG_PostUpdateWork;
    SetIsReplicatedByDefault(true);
}

void UOsirisFlashlightComponent::GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const
{
    Super::GetLifetimeReplicatedProps(OutLifetimeProps);
    DOREPLIFETIME(UOsirisFlashlightComponent, bEquipped);
}

void UOsirisFlashlightComponent::BeginPlay()
{
    Super::BeginPlay();
    if (GetOwner()->HasAuthority()) bEquipped = bStartEquipped;
    WorldFlashlight = CreateVisual(TEXT("FlashlightWorld"));
    FirstPersonFlashlight = CreateVisual(TEXT("FlashlightFirstPerson"));
    FirstPersonFlashlight->SetOnlyOwnerSee(true);
    FindBodyMeshes();
    RefreshPresentation();
}

UStaticMeshComponent* UOsirisFlashlightComponent::CreateVisual(FName Name)
{
    UStaticMeshComponent* Visual = NewObject<UStaticMeshComponent>(GetOwner(), Name);
    GetOwner()->AddInstanceComponent(Visual);
    Visual->SetMobility(EComponentMobility::Movable);
    Visual->SetStaticMesh(FlashlightMesh);
    Visual->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Visual->SetGenerateOverlapEvents(false);
    Visual->SetCanEverAffectNavigation(false);
    Visual->ComponentTags.Add(TEXT("OsirisFlashlightVisual"));
    Visual->RegisterComponent();
    return Visual;
}

void UOsirisFlashlightComponent::FindBodyMeshes()
{
    ACharacter* Character = Cast<ACharacter>(GetOwner());
    USkeletalMeshComponent* NewBody = Character ? Character->GetMesh() : nullptr;
    USkeletalMeshComponent* NewFirstPerson = nullptr;
    TInlineComponentArray<USkeletalMeshComponent*> Meshes(GetOwner());
    for (USkeletalMeshComponent* Mesh : Meshes)
    {
        if (Mesh->GetFName() == TEXT("Body") && Mesh->DoesSocketExist(HandSocket)) NewBody = Mesh;
        if (Mesh->GetFName() == TEXT("FirstPersonMesh")) NewFirstPerson = Mesh;
    }
    if (VisualBody != NewBody) { VisualBody = NewBody; bWorldGripCalibrated = false; }
    if (FirstPersonBody != NewFirstPerson) { FirstPersonBody = NewFirstPerson; bFirstPersonGripCalibrated = false; }
}

void UOsirisFlashlightComponent::SetEquipped(bool bNewEquipped)
{
    if (!GetOwner()) return;
    if (!GetOwner()->HasAuthority())
    {
        const APawn* Pawn = Cast<APawn>(GetOwner());
        if (Pawn && Pawn->IsLocallyControlled()) PendingClientEquip = bNewEquipped;
        return;
    }
    if (bEquipped == bNewEquipped) return;
    bEquipped = bNewEquipped;
    OnRep_Equipped();
    GetOwner()->ForceNetUpdate();
}

void UOsirisFlashlightComponent::ServerSetEquipped_Implementation(bool bNewEquipped)
{
    // Also guard editor/standalone callspaces: an RPC must never re-forward itself.
    if (GetOwner() && GetOwner()->HasAuthority()) SetEquipped(bNewEquipped);
}

void UOsirisFlashlightComponent::ToggleEquipped() { SetEquipped(!PendingClientEquip.Get(bEquipped)); }

void UOsirisFlashlightComponent::OnRep_Equipped()
{
    bWorldGripCalibrated = false;
    bFirstPersonGripCalibrated = false;
    RefreshPresentation();
}

void UOsirisFlashlightComponent::UpdateGrip(UStaticMeshComponent* Lamp, USkeletalMeshComponent* Body, bool& bCalibrated)
{
    if (!Lamp || !Body || !Body->DoesSocketExist(HandSocket)) return;
    if (Lamp->GetAttachParent() != Body)
    {
        Lamp->AttachToComponent(Body, FAttachmentTransformRules::SnapToTargetNotIncludingScale, HandSocket);
        bCalibrated = false;
    }
    const UOsirisFlashlightAnimInstance* Pose = VisualBody ? Cast<UOsirisFlashlightAnimInstance>(VisualBody->GetAnimInstance()) : nullptr;
    if (bCalibrated || !Pose || Pose->FlashlightGripAlpha < 0.1f) return;

    const FTransform Hand = Body->GetSocketTransform(HandSocket, RTS_World);
    FVector Center = Hand.GetLocation();
    FVector Forward = GetOwner()->GetActorForwardVector();
    if (Body->DoesSocketExist(TEXT("index_01_r")) && Body->DoesSocketExist(TEXT("pinky_01_r")))
    {
        const FVector Index = Body->GetSocketLocation(TEXT("index_01_r"));
        const FVector Pinky = Body->GetSocketLocation(TEXT("pinky_01_r"));
        Forward = (Index - Pinky).GetSafeNormal();
        if (Forward.IsNearlyZero()) Forward = GetOwner()->GetActorForwardVector();
        // The cylinder can be held in either grip; the lens still points ahead.
        if (FVector::DotProduct(Forward, GetOwner()->GetActorForwardVector()) < 0.f) Forward *= -1.f;
        Center = (Index + Pinky) * 0.5f;
        if (Body->DoesSocketExist(TEXT("middle_03_r")) && Body->DoesSocketExist(TEXT("ring_03_r")))
            Center = (Index + Pinky + Body->GetSocketLocation(TEXT("middle_03_r")) + Body->GetSocketLocation(TEXT("ring_03_r"))) * 0.25f;
    }
    // Calibrate the human lens against the view, rather than the finger spread:
    // the MetaHuman hand's spread axis has a downward offset in its reference pose.
    if (Body->GetFName() == TEXT("Body"))
    {
        if (const APawn* Pawn = Cast<APawn>(GetOwner()))
        {
            const FRotator Aim = Pawn->GetController() ? Pawn->GetControlRotation() : Pawn->GetBaseAimRotation();
            Forward = Aim.Vector();
        }
    }
    FVector Up = FVector::VectorPlaneProject(GetOwner()->GetActorUpVector(), Forward).GetSafeNormal();
    if (Up.IsNearlyZero()) Up = GetOwner()->GetActorRightVector();
    const FQuat Rotation = FRotationMatrix::MakeFromXZ(Forward, Up).ToQuat();
    const FTransform Desired(Rotation, Center, FVector::OneVector);
    Lamp->SetRelativeTransform(GripAdjustment * Desired.GetRelativeTransform(Hand));
    bCalibrated = Pose->FlashlightGripAlpha >= 0.98f;
}

void UOsirisFlashlightComponent::RefreshPresentation()
{
    const ACharacter* Character = Cast<ACharacter>(GetOwner());
    const bool bFullBodySkin = Character && VisualBody && VisualBody != Character->GetMesh();
    UpdateCrouchOwnerVisibility();
    if (WorldFlashlight)
    {
        // The human uses the same visible body and hand for both views.
        // The mannequin retains its separate first-person equipment mesh.
        WorldFlashlight->SetOwnerNoSee(!bFullBodySkin || (Character && Character->IsCrouched()));
        WorldFlashlight->SetHiddenInGame(!bEquipped || !VisualBody || !FlashlightMesh);
    }
    if (FirstPersonFlashlight)
        FirstPersonFlashlight->SetHiddenInGame(!bEquipped || bFullBodySkin || !FirstPersonBody || !FlashlightMesh);
    if (bEquipped)
    {
        UpdateGrip(WorldFlashlight, VisualBody, bWorldGripCalibrated);
        UpdateGrip(FirstPersonFlashlight, FirstPersonBody, bFirstPersonGripCalibrated);
    }
}

void UOsirisFlashlightComponent::UpdateCrouchOwnerVisibility()
{
    const ACharacter* Character = Cast<ACharacter>(GetOwner());
    if (!Character || !VisualBody || VisualBody->GetFName() != TEXT("Body")) return;
    TInlineComponentArray<UPrimitiveComponent*> Parts(GetOwner());
    for (UPrimitiveComponent* Part : Parts)
    {
        if ((Part != VisualBody && !Part->IsAttachedTo(VisualBody))
            || Part->ComponentHasTag(TEXT("OsirisFlashlightVisual"))
            || Part->ComponentHasTag(TEXT("OsirisMedkitVisual"))) continue;
        const TWeakObjectPtr<UPrimitiveComponent> Key(Part);
        bool* Original = StandingOwnerVisibility.Find(Key);
        if (!Original) Original = &StandingOwnerVisibility.Add(Key, Part->bOwnerNoSee);
        // Per-view owner visibility preserves rendering for every other player.
        Part->SetOwnerNoSee(Character->IsCrouched() || *Original);
    }
}

void UOsirisFlashlightComponent::BindEquipmentInput()
{
    const APawn* Pawn = Cast<APawn>(GetOwner());
    UInputComponent* Input = Pawn ? Pawn->InputComponent : nullptr;
    if (!Pawn || !Pawn->IsLocallyControlled() || !Input || BoundInput.Get() == Input) return;
    // Keep the existing robot input; the MetaHuman uses F to change stance.
    Input->BindKey(VisualBody && VisualBody->GetFName() == TEXT("Body") ? EKeys::F : EKeys::One,
        IE_Pressed, this, &UOsirisFlashlightComponent::ToggleEquipped);
    BoundInput = Input;
}

void UOsirisFlashlightComponent::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
    Super::TickComponent(DeltaTime, TickType, ThisTickFunction);
    if (PendingClientEquip.IsSet())
    {
        const bool bRequested = PendingClientEquip.GetValue();
        PendingClientEquip.Reset();
        // Dispatch from the game tick, outside any editor scripting callspace guard.
        ServerSetEquipped(bRequested);
    }
    FindBodyMeshes();
    BindEquipmentInput();
    RefreshPresentation();
}

void UOsirisFlashlightComponent::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
    for (const auto& Entry : StandingOwnerVisibility)
        if (UPrimitiveComponent* Part = Entry.Key.Get()) Part->SetOwnerNoSee(Entry.Value);
    StandingOwnerVisibility.Reset();
    if (WorldFlashlight) WorldFlashlight->DestroyComponent();
    if (FirstPersonFlashlight) FirstPersonFlashlight->DestroyComponent();
    Super::EndPlay(EndPlayReason);
}
