// The Commander - enemy character implementation.
// Loop v1 AI: chase the player pawn, attack in range, die once. Stats below
// are the loop's first-pass numbers; the playtest report re-tunes them.

#include "CommanderEnemy.h"

#include "Camera/CameraComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "Kismet/GameplayStatics.h"
#include "CommanderHealthComponent.h"
#include "CommanderGameMode.h"
#include "TheCommanderGame.h"
#include "UObject/ConstructorHelpers.h"

ACommanderEnemy::ACommanderEnemy()
{
    PrimaryActorTick.bCanEverTick = true;

    // Chunky capsule: the bestiary bodies are wide, not tall.
    GetCapsuleComponent()->InitCapsuleSize(40.0f, 90.0f);
    bUseControllerRotationPitch = false;
    bUseControllerRotationYaw = false;
    bUseControllerRotationRoll = false;

    if (UCharacterMovementComponent* Movement = GetCharacterMovement())
    {
        Movement->bOrientRotationToMovement = true;
        Movement->RotationRate = FRotator(0.0f, 240.0f, 0.0f);
        Movement->MaxWalkSpeed = 300.0f;
    }

    EnemyMesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("EnemyMesh"));
    if (EnemyMesh)
    {
        EnemyMesh->SetupAttachment(GetCapsuleComponent());
        EnemyMesh->SetRelativeLocation(FVector(0.0f, 0.0f, -88.0f));
        // Collision is carried by the capsule; the mesh is visual only for v1
        // so line traces hit reliably regardless of imported mesh complexity.
        EnemyMesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    }

    HealthComp = CreateDefaultSubobject<UCommanderHealthComponent>(TEXT("HealthComp"));

    // Load the five imported bestiary meshes. Paths match import_bestiary_fbx.py.
    static const TCHAR* MeshPaths[(int32)EEnemyType::Count] = {
        TEXT("/Game/Enemies/BESTIARY/BESTIARY_Graytide.BESTIARY_Graytide"),
        TEXT("/Game/Enemies/BESTIARY/BESTIARY_Ratline.BESTIARY_Ratline"),
        TEXT("/Game/Enemies/BESTIARY/BESTIARY_Drifter.BESTIARY_Drifter"),
        TEXT("/Game/Enemies/BESTIARY/BESTIARY_Bulwark.BESTIARY_Bulwark"),
        TEXT("/Game/Enemies/BESTIARY/BESTIARY_Harrower.BESTIARY_Harrower"),
    };
    for (int32 i = 0; i < (int32)EEnemyType::Count; ++i)
    {
        MeshByType[i] = nullptr;
    }
    // ConstructorHelpers can only bind one object per finder; use a small loop
    // of finders via a helper struct isn't possible in a ctor, so bind each.
    {
        static ConstructorHelpers::FObjectFinder<UStaticMesh> F0(MeshPaths[0]);
        static ConstructorHelpers::FObjectFinder<UStaticMesh> F1(MeshPaths[1]);
        static ConstructorHelpers::FObjectFinder<UStaticMesh> F2(MeshPaths[2]);
        static ConstructorHelpers::FObjectFinder<UStaticMesh> F3(MeshPaths[3]);
        static ConstructorHelpers::FObjectFinder<UStaticMesh> F4(MeshPaths[4]);
        if (F0.Succeeded()) MeshByType[0] = F0.Object;
        if (F1.Succeeded()) MeshByType[1] = F1.Object;
        if (F2.Succeeded()) MeshByType[2] = F2.Object;
        if (F3.Succeeded()) MeshByType[3] = F3.Object;
        if (F4.Succeeded()) MeshByType[4] = F4.Object;
    }

    ApplyEnemyType(EEnemyType::Graytide);
}

void ACommanderEnemy::ApplyEnemyType(EEnemyType InType)
{
    EnemyType = InType;

    // Stat block: loop-v1 first pass. Graytide is the baseline melee; Ratline
    // is fast/fragile; Drifter medium; Bulwark slow tank; Harrower balanced.
    switch (InType)
    {
    case EEnemyType::Graytide:
        TypeMaxHealth = 100.0f; TypeDamage = 10.0f; TypeMoveSpeed = 300.0f;
        TypeAttackRange = 200.0f; TypeAttackInterval = 1.0f;
        GetCapsuleComponent()->SetCapsuleSize(40.0f, 90.0f, true);
        break;
    case EEnemyType::Ratline:
        TypeMaxHealth = 60.0f; TypeDamage = 8.0f; TypeMoveSpeed = 450.0f;
        TypeAttackRange = 180.0f; TypeAttackInterval = 0.7f;
        GetCapsuleComponent()->SetCapsuleSize(34.0f, 80.0f, true);
        break;
    case EEnemyType::Drifter:
        TypeMaxHealth = 80.0f; TypeDamage = 12.0f; TypeMoveSpeed = 350.0f;
        TypeAttackRange = 220.0f; TypeAttackInterval = 1.2f;
        GetCapsuleComponent()->SetCapsuleSize(46.0f, 70.0f, true);
        break;
    case EEnemyType::Bulwark:
        TypeMaxHealth = 200.0f; TypeDamage = 20.0f; TypeMoveSpeed = 200.0f;
        TypeAttackRange = 240.0f; TypeAttackInterval = 1.5f;
        GetCapsuleComponent()->SetCapsuleSize(52.0f, 100.0f, true);
        break;
    case EEnemyType::Harrower:
        TypeMaxHealth = 120.0f; TypeDamage = 15.0f; TypeMoveSpeed = 400.0f;
        TypeAttackRange = 190.0f; TypeAttackInterval = 0.9f;
        GetCapsuleComponent()->SetCapsuleSize(38.0f, 88.0f, true);
        break;
    default:
        break;
    }

    if (HealthComp)
    {
        HealthComp->SetMaxHealth(TypeMaxHealth);
    }

    if (UCharacterMovementComponent* Movement = GetCharacterMovement())
    {
        Movement->MaxWalkSpeed = TypeMoveSpeed;
    }

    // Mesh + scale. The imported FBX units are not guaranteed to be centimeters,
    // so normalize: scale so the mesh's bounding-box height matches the
    // bestiary's documented height (Graytide 1.39 m etc.) x 100.
    if (EnemyMesh && MeshByType[(int32)InType])
    {
        EnemyMesh->SetStaticMesh(MeshByType[(int32)InType]);
        const FVector BoxExtent = EnemyMesh->Bounds.BoxExtent;
        const float CurrentHeight = (BoxExtent.Z * 2.0f) * EnemyMesh->GetRelativeScale3D().Z;
        const float TargetHeightCm = 120.0f; // baseline; per-type tweak below
        float TargetCm = TargetHeightCm;
        switch (InType)
        {
        case EEnemyType::Graytide: TargetCm = 139.0f; break;
        case EEnemyType::Ratline:  TargetCm = 95.0f;  break;
        case EEnemyType::Drifter:  TargetCm = 80.0f;  break;
        case EEnemyType::Bulwark:  TargetCm = 170.0f; break;
        case EEnemyType::Harrower: TargetCm = 130.0f; break;
        default: break;
        }
        if (CurrentHeight > KINDA_SMALL_NUMBER)
        {
            const float S = FMath::Clamp(TargetCm / CurrentHeight, 0.01f, 100.0f);
            EnemyMesh->SetRelativeScale3D(EnemyMesh->GetRelativeScale3D() * S);
        }
    }
}

void ACommanderEnemy::BeginPlay()
{
    Super::BeginPlay();
    if (HealthComp)
    {
        // AddDynamic requires a UFUNCTION - bind through the UFUNCTION wrapper.
        HealthComp->OnDeath.AddDynamic(this, &ACommanderEnemy::HandleDeathBound);
    }

    // Spawned characters can sit in MOVE_None (no gravity, no walking,
    // AddMovementInput inert). Force the falling state once; the movement
    // component transitions to Walking on landing.
    if (UCharacterMovementComponent* MC = GetCharacterMovement())
    {
        UE_LOG(LogCommander, Log, TEXT("Enemy BeginPlay: %s MC=%s tickOn=%d canTick=%d mode=%d"),
            *GetName(), MC ? *MC->GetName() : TEXT("NULL"),
            MC ? MC->IsComponentTickEnabled() : false,
            MC ? MC->PrimaryComponentTick.bCanEverTick : false,
            MC ? (int32)MC->MovementMode : -1);
        if (MC && MC->MovementMode == EMovementMode::MOVE_None)
        {
            MC->SetMovementMode(EMovementMode::MOVE_Falling);
        }
        // Diag proved the component can sit unticked (frozen at mode=0, vel=0).
        if (MC && !MC->IsComponentTickEnabled())
        {
            MC->SetComponentTickEnabled(true);
            UE_LOG(LogCommander, Warning, TEXT("Enemy: re-enabled movement component tick on %s"), *GetName());
        }
        // Decisive physics probe: is UpdatedComponent registered? Does LaunchCharacter move us?
        if (MC)
        {
            USceneComponent* UC = MC->GetUpdatedComponent();
            UE_LOG(LogCommander, Log, TEXT("Enemy phys probe: %s UpdatedComp=%s registered=%d HasValidData=%d StillInWorld=%d role=%d"),
                *GetName(), UC ? *UC->GetName() : TEXT("NULL"), UC ? UC->IsRegistered() : false,
                MC->HasValidData(), CheckStillInWorld(), (int32)GetLocalRole());
            LaunchCharacter(FVector(0.0f, 0.0f, 120.0f), true, true);
        }
    }

    UE_LOG(LogCommander, Log, TEXT("Enemy spawn: %s type=%d hp=%.0f"),
        *GetName(), (int32)EnemyType, TypeMaxHealth);
}

void ACommanderEnemy::HandleDeathBound(AActor* DamageInstigator, float LingeringDamage)
{
    HandleDeath(DamageInstigator, LingeringDamage);
}

void ACommanderEnemy::Tick(float DeltaSeconds)
{
    Super::Tick(DeltaSeconds);

    if (bDead)
    {
        return;
    }

    // Refresh the player target (one cheap find per tick per enemy; wave sizes
    // are single digits, this is fine).
    CachedPlayer = UGameplayStatics::GetPlayerPawn(this, 0);
    if (CachedPlayer == nullptr)
    {
        DiagCooldown -= DeltaSeconds;
        if (DiagCooldown <= 0.0f)
        {
            DiagCooldown = 2.0f;
            UE_LOG(LogCommander, Warning, TEXT("Enemy diag: %s NO PLAYER PAWN"), *GetName());
        }
        return;
    }

    // Throttled diagnostics (loop v1 bring-up): where is this enemy, is it moving?
    DiagCooldown -= DeltaSeconds;
    if (DiagCooldown <= 0.0f)
    {
        DiagCooldown = 2.0f;
        UCharacterMovementComponent* MoveComp = GetCharacterMovement();
        UE_LOG(LogCommander, Log, TEXT("Enemy diag: %s pos=%s dist2d=%.0f vel=%s mode=%d"),
            *GetName(), *GetActorLocation().ToCompactString(),
            (CachedPlayer->GetActorLocation() - GetActorLocation()).Size2D(),
            *GetVelocity().ToCompactString(),
            (int32)(MoveComp ? MoveComp->MovementMode : 255));
    }

    const FVector ToPlayer = CachedPlayer->GetActorLocation() - GetActorLocation();
    const float DistSq = ToPlayer.SizeSquared2D();
    const float RangeSq = TypeAttackRange * TypeAttackRange;

    if (DistSq > RangeSq * 0.64f)
    {
        // Chase: move toward the player, facing from movement.
        const FVector Dir = ToPlayer.GetSafeNormal2D();
        AddMovementInput(Dir, 1.0f);
    }
    else
    {
        // In range: stop and swing on interval.
        AddMovementInput(FVector::ZeroVector, 0.0f);
        AttackCooldown -= DeltaSeconds;
        if (AttackCooldown <= 0.0f)
        {
            AttackCooldown = TypeAttackInterval;
            DoAttack(CachedPlayer);
        }
    }
}

void ACommanderEnemy::DoAttack(APawn* Player)
{
    if (Player == nullptr)
    {
        return;
    }
    UE_LOG(LogCommander, Log, TEXT("Enemy attack: %s hits player for %.0f"),
        *GetName(), TypeDamage);
    // Route through the player's health component if it has one.
    if (UCommanderHealthComponent* PlayerHealth = Player->FindComponentByClass<UCommanderHealthComponent>())
    {
        PlayerHealth->TakeDamage(TypeDamage, this);
    }
}

void ACommanderEnemy::TakeEnemyDamage(float Damage, AActor* DamageInstigator)
{
    if (bDead || !HealthComp)
    {
        return;
    }
    HealthComp->TakeDamage(Damage, DamageInstigator);
}

float ACommanderEnemy::GetHealth() const
{
    return HealthComp ? HealthComp->Health : 0.0f;
}

void ACommanderEnemy::HandleDeath(AActor* DamageInstigator, float LingeringDamage)
{
    bDead = true;

    UE_LOG(LogCommander, Log, TEXT("Enemy death: %s type=%d killer=%s"),
        *GetName(), (int32)EnemyType, *GetNameSafe(DamageInstigator));

    // Corpse v1: stop moving, drop collision, tip over. No ragdoll, no gibs yet.
    if (UCharacterMovementComponent* Movement = GetCharacterMovement())
    {
        Movement->StopMovementImmediately();
        Movement->SetMovementMode(MOVE_None);
    }
    GetCapsuleComponent()->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    GetCapsuleComponent()->SetCollisionResponseToAllChannels(ECR_Ignore);
    if (EnemyMesh)
    {
        EnemyMesh->SetRelativeRotation(FRotator(90.0f, 0.0f, 0.0f));
        EnemyMesh->SetRelativeLocation(FVector(0.0f, 0.0f, -40.0f));
    }

    // Tell the game mode so it can count the kill and advance the wave.
    if (UWorld* W = GetWorld())
    {
        if (ACommanderGameMode* Mode = Cast<ACommanderGameMode>(W->GetAuthGameMode()))
        {
            Mode->OnEnemyKilled(this);
        }
    }
}
