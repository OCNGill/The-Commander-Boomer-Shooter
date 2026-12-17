// The Commander - game mode with the combat loop (v1, 2026-12-13).
//
// Owns the wave spawner, the kill counter and the win/lose state. Before this
// the game mode only named the controller and pawn classes; there was no loop.
// HUD is engine on-screen debug messages (zero UI work) - the playtest report
// decides whether a real HUD is ever needed.

#pragma once

#include "CoreMinimal.h"
#include "GameFramework/GameModeBase.h"
#include "CommanderEnemy.h"
#include "CommanderGameMode.generated.h"

class ACommanderEnemy;
class ACommanderCharacter;

UCLASS()
class ACommanderGameMode : public AGameModeBase
{
    GENERATED_BODY()

public:
    ACommanderGameMode();

    virtual void InitGame(const FString& MapName, const FString& Options, FString& ErrorMessage) override;
    virtual void StartPlay() override;
    virtual void Tick(float DeltaSeconds) override;

    /** Called by ACommanderEnemy when its health component dies. */
    void OnEnemyKilled(ACommanderEnemy* Enemy);

    /** Called by ACommanderCharacter when its health component dies. */
    void OnPlayerDeath(ACommanderCharacter* Player);

    /** Read directly by the -CommanderBotPlaytest BOT SUMMARY line. */
    /** Current wave index (0-based); -1 before the first wave. */
    int32 CurrentWave = -1;
    /** Kills this session. */
    int32 TotalKills = 0;
    /** Enemies spawned in the current wave that are still alive. Public for
     *  the canvas HUD hostiles counter (pkg29 de-wave reskin, round-024). */
    int32 AliveInWave = 0;
    bool bWon = false;
    bool bLost = false;

protected:
    /** Waves: per-wave count of each enemy type (order = EEnemyType order). */
    static const int32 WaveTypeCounts[3][(int32)EEnemyType::Count];

    /** Handle for the delayed first wave. */
    FTimerHandle FirstWaveTimerHandle;

    void SpawnNextWave();
    void SpawnEnemyAt(EEnemyType Type, const FVector& Location);
    FVector GetSpawnCenter() const;
    void DrawHud() const;
    void EndGame(bool bInWon);
};
