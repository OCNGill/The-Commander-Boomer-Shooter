// The Commander - game mode with the combat loop (v1, 2026-12-13).
// Three waves, fifteen enemies, kill counter, win/lose, engine-draw HUD.

#include "CommanderGameMode.h"

#include "CommanderCharacter.h"
#include "CommanderEnemy.h"
#include "CommanderHUD.h"
#include "CommanderPlayerController.h"
#include "CommanderHealthComponent.h"
#include "Components/CapsuleComponent.h"
#include "Engine/Engine.h"
#include "Engine/World.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerStart.h"
#include "GameFramework/PlayerController.h"
#include "Kismet/GameplayStatics.h"
#include "TheCommanderGame.h"

// Per-wave type counts, in EEnemyType order:
// Graytide, Ratline, Drifter, Bulwark, Harrower.
const int32 ACommanderGameMode::WaveTypeCounts[3][(int32)EEnemyType::Count] = {
    { 2, 1, 0, 0, 0 },  // wave 1: 3 - two seekers, one infiltrator
    { 1, 2, 1, 0, 1 },  // wave 2: 5 - mixed pressure
    { 1, 1, 1, 2, 2 },  // wave 3: 7 - two bulwarks anchor, harrowers flank
};

ACommanderGameMode::ACommanderGameMode()
{
    PlayerControllerClass = ACommanderPlayerController::StaticClass();
    DefaultPawnClass = ACommanderCharacter::StaticClass();
    // Round 006/007 evidence: debug text is a log line, not a HUD. Real canvas
    // HUD - crosshair, health, wave, win/lose banner.
    HUDClass = ACommanderHUD::StaticClass();

    bStartPlayersAsSpectators = false;
}

void ACommanderGameMode::InitGame(const FString& MapName, const FString& Options, FString& ErrorMessage)
{
    Super::InitGame(MapName, Options, ErrorMessage);

    UE_LOG(LogCommander, Log, TEXT("ACommanderGameMode::InitGame map=%s controller=%s pawn=%s"),
        *MapName,
        *GetNameSafe(PlayerControllerClass),
        *GetNameSafe(DefaultPawnClass));
}

void ACommanderGameMode::StartPlay()
{
    Super::StartPlay();

    TotalKills = 0;
    CurrentWave = -1;
    AliveInWave = 0;
    bWon = false;
    bLost = false;

    // First wave lands 1.5 s after play starts so the player can orient.
    GetWorldTimerManager().SetTimer(FirstWaveTimerHandle, this,
        &ACommanderGameMode::SpawnNextWave, 1.5f, false);

    UE_LOG(LogCommander, Log, TEXT("GameMode: combat loop armed, first wave in 1.5s"));
}

FVector ACommanderGameMode::GetSpawnCenter() const
{
    // Prefer the player pawn's position; fall back to the first PlayerStart;
    // fall back to the origin.
    if (const APawn* Player = UGameplayStatics::GetPlayerPawn(this, 0))
    {
        return Player->GetActorLocation();
    }
    TArray<AActor*> Found;
    UGameplayStatics::GetAllActorsOfClass(this, APlayerStart::StaticClass(), Found);
    if (Found.Num() > 0)
    {
        return Found[0]->GetActorLocation();
    }
    return FVector::ZeroVector;
}

void ACommanderGameMode::SpawnNextWave()
{
    if (bWon || bLost)
    {
        return;
    }

    ++CurrentWave;
    if (CurrentWave >= 3)
    {
        EndGame(true);
        return;
    }

    const FVector Center = GetSpawnCenter();
    const float Radius = 1200.0f;
    int32 Slot = 0;
    int32 Spawned = 0;

    for (int32 TypeIdx = 0; TypeIdx < (int32)EEnemyType::Count; ++TypeIdx)
    {
        for (int32 n = 0; n < WaveTypeCounts[CurrentWave][TypeIdx]; ++n)
        {
            const float Angle = (Slot / 8.0f) * 2.0f * PI + FMath::RandRange(-0.2f, 0.2f);
            const FVector Loc = Center + FVector(FMath::Cos(Angle) * Radius, FMath::Sin(Angle) * Radius, 150.0f);
            SpawnEnemyAt((EEnemyType)TypeIdx, Loc);
            ++Spawned;
            ++Slot;
        }
    }

    AliveInWave = Spawned;
    UE_LOG(LogCommander, Log, TEXT("Wave %d: spawned %d enemies"), CurrentWave + 1, Spawned);
}

void ACommanderGameMode::SpawnEnemyAt(EEnemyType Type, const FVector& Location)
{
    FActorSpawnParameters Params;
    Params.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AdjustIfPossibleButAlwaysSpawn;

    ACommanderEnemy* Enemy = GetWorld()->SpawnActor<ACommanderEnemy>(
        ACommanderEnemy::StaticClass(), Location, FRotator::ZeroRotator, Params);
    if (Enemy)
    {
        Enemy->ApplyEnemyType(Type);
        UE_LOG(LogCommander, Log, TEXT("SpawnEnemyAt: %s at %s type=%d"),
            *Enemy->GetName(), *Location.ToCompactString(), (int32)Type);
    }
    else
    {
        UE_LOG(LogCommander, Warning, TEXT("SpawnEnemyAt: SPAWN FAILED at %s"), *Location.ToCompactString());
    }
}

void ACommanderGameMode::OnEnemyKilled(ACommanderEnemy* Enemy)
{
    ++TotalKills;
    if (AliveInWave > 0)
    {
        --AliveInWave;
    }

    UE_LOG(LogCommander, Log, TEXT("Kill: %s (total %d, alive in wave %d)"),
        *GetNameSafe(Enemy), TotalKills, AliveInWave);

    if (AliveInWave <= 0 && !bWon && !bLost)
    {
        // Wave cleared - next one lands after a 2 s breather.
        GetWorldTimerManager().SetTimer(FirstWaveTimerHandle, this,
            &ACommanderGameMode::SpawnNextWave, 2.0f, false);
    }
}

void ACommanderGameMode::OnPlayerDeath(ACommanderCharacter* Player)
{
    if (bLost || bWon)
    {
        return;
    }
    bLost = true;

    if (Player)
    {
        if (UCharacterMovementComponent* Movement = Player->GetCharacterMovement())
        {
            Movement->StopMovementImmediately();
            Movement->SetMovementMode(MOVE_None);
        }
        if (APlayerController* PC = Cast<APlayerController>(Player->GetController()))
        {
            PC->DisableInput(PC);
        }
    }

    UE_LOG(LogCommander, Log, TEXT("PLAYER DOWN - run lost after %d kills"), TotalKills);
    EndGame(false);
}

void ACommanderGameMode::EndGame(bool bInWon)
{
    bWon = bInWon;
    bLost = !bInWon;

    GetWorldTimerManager().ClearTimer(FirstWaveTimerHandle);

    // Stop any survivors so the end state is stable.
    TArray<AActor*> Enemies;
    UGameplayStatics::GetAllActorsOfClass(this, ACommanderEnemy::StaticClass(), Enemies);
    for (AActor* Actor : Enemies)
    {
        if (ACommanderEnemy* Enemy = Cast<ACommanderEnemy>(Actor))
        {
            if (!Enemy->IsDead())
            {
                Enemy->TakeEnemyDamage(99999.0f, nullptr);
            }
        }
    }

    if (GEngine)
    {
        const FString Msg = bInWon
            ? TEXT("THE CORRIDOR IS CLEAR - YOU WIN. Press Esc / type 'exit' to quit.")
            : TEXT("YOU ARE DOWN - RUN LOST. Press Esc / type 'exit' to quit.");
        UE_LOG(LogCommander, Log, TEXT("%s"), *Msg);
        GEngine->AddOnScreenDebugMessage(9003, 30.0f,
            bInWon ? FColor::Green : FColor::Red, Msg);
    }
}

void ACommanderGameMode::Tick(float DeltaSeconds)
{
    Super::Tick(DeltaSeconds);
    DrawHud();
}

void ACommanderGameMode::DrawHud() const
{
    if (!GEngine)
    {
        return;
    }

    // Health line.
    if (ACommanderCharacter* Player = Cast<ACommanderCharacter>(UGameplayStatics::GetPlayerPawn(this, 0)))
    {
        if (UCommanderHealthComponent* HC = Player->FindComponentByClass<UCommanderHealthComponent>())
        {
            const float Pct = HC->MaxHealth > 0.0f ? (HC->Health / HC->MaxHealth) * 100.0f : 0.0f;
            GEngine->AddOnScreenDebugMessage(9001, 1.0f,
                Pct > 50.0f ? FColor::Green : (Pct > 25.0f ? FColor::Yellow : FColor::Red),
                FString::Printf(TEXT("HEALTH %.0f / %.0f"), HC->Health, HC->MaxHealth));
        }
    }

    // Hostiles / kill line. (Reskin 2026-12-17: no "WAVE" wording — Theo
    // batch-2 violation finding; matches the canvas HUD reskin.)
    const FString WaveText = FString::Printf(TEXT("HOSTILES LEFT %d   KILLS %d"),
        AliveInWave, TotalKills);
    GEngine->AddOnScreenDebugMessage(9002, 1.0f, FColor::Cyan, WaveText);
}
