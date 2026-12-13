// The Commander - shared health component implementation.
// Flat damage model: float in, float out, one death event. See header.

#include "CommanderHealthComponent.h"
#include "TheCommanderGame.h"

UCommanderHealthComponent::UCommanderHealthComponent()
{
    PrimaryComponentTick.bCanEverTick = false;
    SetIsReplicatedByDefault(false);
}

void UCommanderHealthComponent::BeginPlay()
{
    Super::BeginPlay();
    Health = MaxHealth;
    OnHealthChanged.Broadcast(Health, MaxHealth);
}

float UCommanderHealthComponent::TakeDamage(float Damage, AActor* Instigator)
{
    if (bDead || Damage <= 0.0f)
    {
        return Health;
    }

    Health = FMath::Max(0.0f, Health - Damage);
    UE_LOG(LogCommander, Log, TEXT("Health: %s took %.1f -> %.1f"),
        *GetNameSafe(GetOwner()), Damage, Health);
    OnHealthChanged.Broadcast(Health, MaxHealth);

    if (Health <= 0.0f && !bDead)
    {
        bDead = true;
        UE_LOG(LogCommander, Log, TEXT("Health: %s DIED"), *GetNameSafe(GetOwner()));
        OnDeath.Broadcast(Instigator, Damage);
    }
    return Health;
}

void UCommanderHealthComponent::Heal(float Amount)
{
    if (bDead || Amount <= 0.0f)
    {
        return;
    }
    Health = FMath::Min(MaxHealth, Health + Amount);
    OnHealthChanged.Broadcast(Health, MaxHealth);
}
