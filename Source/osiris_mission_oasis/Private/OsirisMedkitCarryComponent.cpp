#include "OsirisMedkitCarryComponent.h"
#include "OsirisFlashlightAnimInstance.h"
#include "OsirisDroppedItemMovement.h"
#include "Components/InputComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "GameFramework/Character.h"
#include "InputCoreTypes.h"
#include "Math/RotationMatrix.h"
#include "UObject/UnrealType.h"

UOsirisMedkitCarryComponent::UOsirisMedkitCarryComponent()
{
    PrimaryComponentTick.bCanEverTick = true;
    PrimaryComponentTick.TickGroup = TG_PostUpdateWork;
    SetIsReplicatedByDefault(true);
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
    FVector AlongHandle = GetOwner()->GetActorForwardVector();
    if (Body->DoesSocketExist(TEXT("index_01_l")) && Body->DoesSocketExist(TEXT("pinky_01_l"))
        && Body->DoesSocketExist(TEXT("middle_03_l")) && Body->DoesSocketExist(TEXT("ring_03_l")))
    {
        const FVector Index = Body->GetSocketLocation(TEXT("index_01_l"));
        const FVector Pinky = Body->GetSocketLocation(TEXT("pinky_01_l"));
        AlongHandle = FVector::VectorPlaneProject(Index - Pinky, FVector::UpVector).GetSafeNormal();
        if (AlongHandle.IsNearlyZero()) AlongHandle = GetOwner()->GetActorForwardVector();
        if (FVector::DotProduct(AlongHandle, GetOwner()->GetActorForwardVector()) < 0.f) AlongHandle *= -1.f;
        Grip = (Index + Pinky + Body->GetSocketLocation(TEXT("middle_03_l"))
            + Body->GetSocketLocation(TEXT("ring_03_l"))) * .25f;
    }
    const FQuat Orientation = FRotationMatrix::MakeFromXZ(AlongHandle, FVector::UpVector).ToQuat();
    // The source pivot sits 2 cm below the centre of the actual handle crossbar.
    CarriedMedkit->SetRelativeTransform(GripAdjustment * FTransform(Orientation, Grip - FVector(0.f, 0.f, 2.f)).GetRelativeTransform(Hand));
    bCalibrated = true;
}

void UOsirisMedkitCarryComponent::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
    Super::TickComponent(DeltaTime, TickType, ThisTickFunction);
    if (bDropRequested)
    {
        bDropRequested = false;
        ServerDropInventoryItem();
    }
    BindDropInput();
    RefreshPresentation();
}

void UOsirisMedkitCarryComponent::BindDropInput()
{
    const APawn* Pawn = Cast<APawn>(GetOwner());
    UInputComponent* Input = Pawn ? Pawn->InputComponent : nullptr;
    if (!Pawn || !Pawn->IsLocallyControlled() || !Input || BoundInput.Get() == Input) return;
    Input->BindKey(EKeys::G, IE_Pressed, this, &UOsirisMedkitCarryComponent::DropInventoryItem);
    BoundInput = Input;
}

void UOsirisMedkitCarryComponent::DropInventoryItem()
{
    if (!GetOwner()) return;
    if (GetOwner()->HasAuthority()) DropInventoryItemOnServer();
    else if (const APawn* Pawn = Cast<APawn>(GetOwner()); Pawn && Pawn->IsLocallyControlled()) bDropRequested = true;
}

void UOsirisMedkitCarryComponent::ServerDropInventoryItem_Implementation()
{
    if (GetOwner() && GetOwner()->HasAuthority()) DropInventoryItemOnServer();
}

void UOsirisMedkitCarryComponent::DropInventoryItemOnServer()
{
    ACharacter* Character = Cast<ACharacter>(GetOwner());
    if (!Character || !Character->HasAuthority()) return;
    FByteProperty* Slot = FindFProperty<FByteProperty>(Character->GetClass(), TEXT("SecondSlotItem"));
    if (!Slot) return;
    const uint8 Type = Slot->GetPropertyValue_InContainer(Character);
    // E_ItemType: None=0, Flashlight=1, Fuse=2, MedKit=3. The flashlight never drops.
    if (Type != 2 && Type != 3) return;
    TSubclassOf<AActor> Class = Type == 3 ? MedkitPickupClass : FusePickupClass;
    if (!Class) return;
    const float HalfHeight = Character->GetCapsuleComponent()->GetScaledCapsuleHalfHeight();
    const float Radius = Character->GetCapsuleComponent()->GetScaledCapsuleRadius();
    const FVector Feet = Character->GetActorLocation() - FVector(0.f, 0.f, HalfHeight);
    const FRotator Rotation(0.f, Character->GetActorRotation().Yaw, 0.f);
    FVector Start = Feet + Character->GetActorForwardVector() * (Radius + 35.f) + FVector(0.f, 0.f, 45.f);
    if (Type == 3 && CarriedMedkit && !CarriedMedkit->bHiddenInGame)
    {
        // Release the visible case where the hand actually holds it, including while crouched.
        Start = CarriedMedkit->GetComponentLocation() - FVector(0.f, 0.f, 30.621306f);
        Start.Z = FMath::Max(Start.Z, Feet.Z + .25f);
    }
    const FTransform Transform(Rotation, Start);
    AActor* Pickup = GetWorld()->SpawnActorDeferred<AActor>(Class, Transform, nullptr, nullptr,
        ESpawnActorCollisionHandlingMethod::AlwaysSpawn);
    if (!Pickup) return;
    FByteProperty* ItemType = FindFProperty<FByteProperty>(Pickup->GetClass(), TEXT("ItemType"));
    if (!ItemType) { Pickup->Destroy(); return; }
    ItemType->SetPropertyValue_InContainer(Pickup, Type);
    Pickup->FinishSpawning(Transform);
    UStaticMeshComponent* Mesh = Pickup->FindComponentByClass<UStaticMeshComponent>();
    if (!Mesh || !Mesh->GetStaticMesh()) { Pickup->Destroy(); return; }
    Pickup->SetReplicates(true);
    Pickup->SetReplicateMovement(true);
    Pickup->SetNetUpdateFrequency(60.f);
    TInlineComponentArray<USceneComponent*> SceneParts(Pickup);
    for (USceneComponent* Part : SceneParts) Part->SetMobility(EComponentMobility::Movable);
    Mesh->SetSimulatePhysics(false);
    Mesh->SetCollisionResponseToChannel(ECC_Pawn, ECR_Ignore);

    // Keep the entire item clear of walls at release; no forward impulse or bounce.
    FCollisionQueryParams Query(SCENE_QUERY_STAT(OsirisDropRelease), true, Character);
    Query.AddIgnoredActor(Pickup);
    const FBoxSphereBounds Bounds = Mesh->GetStaticMesh()->GetBounds().TransformBy(Mesh->GetComponentTransform());
    const FVector Offset = Bounds.Origin - Pickup->GetActorLocation();
    const FVector From = Feet + FVector(0.f, 0.f, 45.f) + Offset;
    FHitResult Hit;
    if (GetWorld()->SweepSingleByChannel(Hit, From, Bounds.Origin, FQuat::Identity, ECC_Visibility,
        FCollisionShape::MakeBox(Bounds.BoxExtent.ComponentMax(FVector(.5f))), Query))
    {
        if (Hit.bStartPenetrating) { Pickup->Destroy(); return; }
        Pickup->SetActorLocation(Hit.Location - Offset + Hit.Normal * .5f);
    }
    UOsirisDroppedItemMovement* Movement = NewObject<UOsirisDroppedItemMovement>(Pickup);
    Pickup->AddInstanceComponent(Movement);
    Movement->Initialize(Mesh, Character);
    Movement->RegisterComponent();
    // Commit only after a valid, recoverable pickup exists. This also makes repeated G harmless.
    Slot->SetPropertyValue_InContainer(Character, 0);
    for (FName Flag : { FName(TEXT("HasMedKit")), FName(TEXT("HasFuse")) })
        if (FBoolProperty* Property = FindFProperty<FBoolProperty>(Character->GetClass(), Flag))
            Property->SetPropertyValue_InContainer(Character, false);
    if (UFunction* Notify = Character->FindFunction(TEXT("OnRep_SecondSlotItem"))) Character->ProcessEvent(Notify, nullptr);
    Character->ForceNetUpdate();
    RefreshPresentation();
}

void UOsirisMedkitCarryComponent::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
    if (CarriedMedkit) CarriedMedkit->DestroyComponent();
    Super::EndPlay(EndPlayReason);
}
