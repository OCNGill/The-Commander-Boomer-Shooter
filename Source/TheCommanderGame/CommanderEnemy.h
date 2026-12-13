// The Commander - enemy character (combat loop v1).
//
// One actor class covers the whole v3 bestiary. EnemyType selects the imported
// BESTIARY_* static mesh (loaded in the constructor), the stat block (health /
// damage / speed / range, from the bestiary design pass), and the body scale.
// AI is deliberately dumb and deterministic for loop v1: walk at the player,
// swing when in range. No pathfinding, no senses, no behavior tree - the loop
// has to EXIST before it has to be smart.

#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Character.h"
#include "CommanderEnemy.generated.h"

class UStaticMeshComponent;
class UStaticMesh;
class UCommanderHealthComponent;

UENUM(BlueprintType)
enum class EEnemyType : uint8
{
    Graytide UMETA(DisplayName = "Graytide Seeker"),
    Ratline  UMETA(DisplayName = "Ratline Infiltrator"),
    Drifter  UMETA(DisplayName = "Drifter"),
    Bulwark  UMETA(DisplayName = "Bulwark"),
    Harrower UMETA(DisplayName = "Harrower"),
    Count    UMETA(Hidden)
};

UCLASS()
class ACommanderEnemy : public ACharacter
{
    GENERATED_BODY()

public:
    ACommanderEnemy();

    virtual void BeginPlay() override;
    virtual void Tick(float DeltaSeconds) override;

    /** Which bestiary entry this actor is. Call right after SpawnActor. */
    UFUNCTION(BlueprintCallable, Category = "Commander|Enemy")
    void ApplyEnemyType(EEnemyType InType);

    UPROPERTY(EditAnywhere, Category = "Commander|Enemy")
    EEnemyType EnemyType = EEnemyType::Graytide;

    /** Damage entry point for the player's fire. Flat damage, v1. */
    UFUNCTION(BlueprintCallable, Category = "Commander|Enemy")
    void TakeEnemyDamage(float Damage, AActor* DamageInstigator);

    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Commander|Enemy")
    TObjectPtr<UCommanderHealthComponent> HealthComp;

    /** Stat readout for the HUD / playtest report. */
    UFUNCTION(BlueprintPure, Category = "Commander|Enemy")
    float GetHealth() const;

    UFUNCTION(BlueprintPure, Category = "Commander|Enemy")
    bool IsDead() const { return bDead; }

protected:
    /** Static mesh driven by EnemyType. */
    UPROPERTY(VisibleAnywhere, Category = "Commander|Enemy")
    TObjectPtr<UStaticMeshComponent> EnemyMesh;

    /** Per-type meshes, loaded in the constructor from /Game/Enemies/BESTIARY.
     *  Size must stay a literal for UHT; = EEnemyType::Count. */
    UPROPERTY()
    TObjectPtr<UStaticMesh> MeshByType[5];

    /** True once health hit zero: AI stops, collision drops, corpse remains. */
    bool bDead = false;

    /** Per-type stats, set by ApplyEnemyType. */
    float TypeMaxHealth = 100.0f;
    float TypeDamage = 10.0f;
    float TypeMoveSpeed = 300.0f;
    float TypeAttackRange = 200.0f;
    float TypeAttackInterval = 1.0f;

    /** Seconds until the next swing is allowed. */
    float AttackCooldown = 0.0f;

    /** Throttled diagnostic log timer (loop bring-up). */
    float DiagCooldown = 0.5f;

    /** Cached player pawn, refreshed every tick (cheap: one find). */
    APawn* CachedPlayer = nullptr;

    void HandleDeath(AActor* DamageInstigator, float LingeringDamage);
    void DoAttack(APawn* Player);

    UFUNCTION()
    void HandleDeathBound(AActor* DamageInstigator, float LingeringDamage);
};
