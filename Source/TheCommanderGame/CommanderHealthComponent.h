// The Commander - shared health component.
//
// One component owns health for both sides of the loop: the player character
// and every enemy. Damage in, death out, delegates for HUD and game-mode
// bookkeeping. v1 of the combat loop (2026-12-13): no armor, no resistances,
// no damage types - flat float in, flat float out. Feel-tuning comes from the
// playtest report, not from speculative subsystems.

#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "CommanderHealthComponent.generated.h"

DECLARE_DYNAMIC_MULTICAST_DELEGATE_TwoParams(FOnCommanderHealthChanged, float, NewHealth, float, MaxHealth);
DECLARE_DYNAMIC_MULTICAST_DELEGATE_TwoParams(FOnCommanderDied, AActor*, Instigator, float, LingeringDamage);

UCLASS(ClassGroup=(Commander), meta=(BlueprintSpawnableComponent))
class UCommanderHealthComponent : public UActorComponent
{
    GENERATED_BODY()

public:
    UCommanderHealthComponent();

    virtual void BeginPlay() override;

    /** Maximum health. Set before BeginPlay or via the setter. */
    UPROPERTY(EditAnywhere, Category = "Commander|Health")
    float MaxHealth = 100.0f;

    /** Current health. */
    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Commander|Health")
    float Health = 100.0f;

    /** Fired on every damage event (and heal) with the post-change values. */
    UPROPERTY(BlueprintAssignable, Category = "Commander|Health")
    FOnCommanderHealthChanged OnHealthChanged;

    /** Fired once, the moment health reaches zero. */
    UPROPERTY(BlueprintAssignable, Category = "Commander|Health")
    FOnCommanderDied OnDeath;

    /** Apply damage. Returns the health value after the hit. Ignored once dead. */
    UFUNCTION(BlueprintCallable, Category = "Commander|Health")
    float TakeDamage(float Damage, AActor* Instigator);

    /** Restore health, clamped to MaxHealth. Ignored once dead. */
    UFUNCTION(BlueprintCallable, Category = "Commander|Health")
    void Heal(float Amount);

    UFUNCTION(BlueprintPure, Category = "Commander|Health")
    bool IsDead() const { return bDead; }

    UFUNCTION(BlueprintCallable, Category = "Commander|Health")
    void SetMaxHealth(float InMax)
    {
        MaxHealth = FMath::Max(1.0f, InMax);
        Health = FMath::Min(Health, MaxHealth);
    }

protected:
    /** True once OnDeath has fired; blocks further damage and heals. */
    bool bDead = false;
};
