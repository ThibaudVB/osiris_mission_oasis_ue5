#if WITH_DEV_AUTOMATION_TESTS
#include "Misc/AutomationTest.h"
#include "OsirisAutomaticDoor.h"
#include "Components/BoxComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/Engine.h"
#include "Engine/World.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/WorldSettings.h"

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FOsirisDoorProximityTest, "Osiris.Doors.ProximityAndSafety",
    EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)

bool FOsirisDoorProximityTest::RunTest(const FString& Parameters)
{
    UWorld* World = UWorld::CreateWorld(EWorldType::Game, false);
    FWorldContext& Context = GEngine->CreateNewWorldContext(EWorldType::Game);
    Context.SetCurrentWorld(World);
    World->InitializeActorsForPlay(FURL());
    World->BeginPlay();
    World->GetWorldSettings()->NotifyBeginPlay();
    AOsirisAutomaticDoor* Door = World->SpawnActor<AOsirisAutomaticDoor>();
    TestTrue(TEXT("Door begins play in the isolated world"), Door->HasActorBegunPlay());
    auto SpawnPawn = [&](FVector Location)
    {
        APawn* Pawn = World->SpawnActor<APawn>();
        UBoxComponent* Body = NewObject<UBoxComponent>(Pawn);
        Pawn->SetRootComponent(Body);
        Body->SetBoxExtent(FVector(42.f, 42.f, 96.f));
        Body->SetCollisionProfileName(TEXT("Pawn"));
        Body->RegisterComponent();
        Pawn->SetActorLocation(Location);
        return Pawn;
    };
    auto Advance = [&](float Seconds)
    {
        for (int32 I = 0; I < FMath::CeilToInt(Seconds * 60.f); ++I)
        {
            // TimerManager intentionally ticks only once per engine frame.
            ++GFrameCounter;
            World->Tick(LEVELTICK_All, 1.f / 60.f);
        }
    };
    const FVector Away(0.f, 1500.f, 0.f);
    APawn* First = SpawnPawn(Away);
    Advance(.2f);
    TestEqual(TEXT("Default travel takes 0.90 seconds"), Door->TravelSeconds, .9f);
    TestNotNull(TEXT("The fitted bulkhead is loaded"), Door->Frame->GetStaticMesh().Get());
    TestNotNull(TEXT("The replacement housing is loaded"), Door->Housing->GetStaticMesh().Get());
    TestNotNull(TEXT("The overhead panel is loaded"), Door->UpperPanel->GetStaticMesh().Get());
    TestEqual(TEXT("Housing uses its original proportions"), Door->Housing->GetRelativeScale3D(), FVector::OneVector);
    TestEqual(TEXT("Unoccupied door starts closed"), Door->GetOpenAmount(), 0.f);
    TestTrue(TEXT("Closed passage blocks"), Door->PassageBlocker->IsCollisionEnabled());
    const double ClosedUpperZ = Door->UpperPanel->GetRelativeLocation().Z;
    First->SetActorLocation(FVector(0.f,-240.f,0.f));
    Advance(.4f);
    TestTrue(TEXT("Approach starts a progressive animation"), Door->GetOpenAmount() > 0.f && Door->GetOpenAmount() < 1.f);
    TestTrue(TEXT("The overhead panel starts to rise"), Door->UpperPanel->GetRelativeLocation().Z > ClosedUpperZ);
    TestTrue(TEXT("Passage remains blocked until the panels have cleared"), Door->PassageBlocker->IsCollisionEnabled());
    Advance(.65f);
    TestEqual(TEXT("Door reaches fully open"), Door->GetOpenAmount(), 1.f);
    TestFalse(TEXT("Open passage has no blocker"), Door->PassageBlocker->IsCollisionEnabled());
    TestTrue(TEXT("Leaves retract beyond opening"), Door->RightLeaf->GetRelativeLocation().X > Door->OpeningWidth * .5f);
    TestTrue(TEXT("Overhead panel clears the opening"),
        Door->UpperPanel->Bounds.GetBox().Min.Z >= Door->FloorOffset + Door->OpeningHeight);
    FHitResult Hit;
    const double CapsuleZ = Door->FloorOffset + 100.f;
    TestFalse(TEXT("A character capsule fits through the open bulkhead"),
        World->SweepSingleByChannel(Hit, FVector(45.f, -110.f, CapsuleZ), FVector(45.f, 110.f, CapsuleZ),
            FQuat::Identity, ECC_Visibility, FCollisionShape::MakeCapsule(42.f, 96.f)));
    TestTrue(TEXT("The bulkhead seals the former gap beside the door"),
        World->LineTraceSingleByChannel(Hit, FVector(160.f, -110.f, CapsuleZ), FVector(160.f, 110.f, CapsuleZ), ECC_Visibility)
            && Hit.GetComponent() == Door->Frame);
    APawn* Second = SpawnPawn(FVector(0.f,200.f,0.f));
    First->SetActorLocation(Away);
    Advance(3.f);
    TestEqual(TEXT("Second pawn holds door open from opposite side"), Door->GetOpenAmount(), 1.f);
    Second->SetActorLocation(Away);
    Advance(1.f);
    TestEqual(TEXT("Closing delay respected"), Door->GetOpenAmount(), 1.f);
    Advance(1.5f);
    TestTrue(TEXT("Door is closing after delay"), Door->GetOpenAmount() > 0.f && Door->GetOpenAmount() < 1.f);
    First->SetActorLocation(FVector(0.f,0.f,0.f));
    Advance(1.3f);
    TestEqual(TEXT("Re-entry reverses closing safely"), Door->GetOpenAmount(), 1.f);
    First->Destroy();
    Advance(3.5f);
    TestEqual(TEXT("Destroyed pawn does not leave door stuck"), Door->GetOpenAmount(), 0.f);
    TestTrue(TEXT("Closed collision restored"), Door->PassageBlocker->IsCollisionEnabled());
    GEngine->DestroyWorldContext(World);
    World->DestroyWorld(false);
    return true;
}
#endif
