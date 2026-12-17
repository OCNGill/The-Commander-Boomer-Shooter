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
    // Round-002 evidence: 52 shots, 0 enemy hits - every trace passed THROUGH
    // the capsule and hit a wall. Make the movement capsule block the
    // Visibility channel explicitly so hitscan lands.
    GetCapsuleComponent()->SetCollisionResponseToChannel(ECC_Visibility, ECR_Block);
    bUseControllerRotationPitch = false;
    bUseControllerRotationYaw = false;
    bUseControllerRotationRoll = false;

    if (UCharacterMovementComponent* Movement = GetCharacterMovement())
    {
        Movement->bOrientRotationToMovement = true;
        Movement->RotationRate = FRotator(0.0f, 240.0f, 0.0f);
        Movement->MaxWalkSpeed = 300.0f;
        // ROOT CAUSE OF FROZEN ENEMIES: unpossessed characters skip
        // ControlledCharacterMove entirely unless this is set (engine
        // CharacterMovementComponent.cpp: bShouldPerformControlledCharMove =
        // IsLocallyControlled() || (!Controller && bRunPhysicsWithNoController)
        // || ...). Without it: no gravity, no acceleration, mode stuck, vel=0.
        Movement->bRunPhysicsWithNoController = true;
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

    // Spawned characters can sit in MOVE_None; force the falling state once
    // (safety net - the root cause was bRunPhysicsWithNoController=false).
    if (UCharacterMovementComponent* MC = GetCharacterMovement())
    {
        if (MC->MovementMode == EMovementMode::MOVE_None)
        {
            MC->SetMovementMode(EMovementMode::MOVE_Falling);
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

    // Round-036 scar: enemies fall out of the world and keep falling — the
    // bot's nearest-live-enemy aim found one at -284,684uu (284 KM below the
    // map) and shot the floor at its feet for 92% of a round; the wave never
    // cleared because the void enemy was "alive" and unkillable. Clamp:
    // anything past -300 teleports back over open floor and drops.
    if (GetActorLocation().Z < -300.0f)
    {
        // Round-038: log the fall's XY — the deterministic fall (same 3 enemy
        // ids every run) means a specific bad spot; the XY cluster names it
        // (pit? floor seam? map edge? knockback corridor?).
        const FVector FallPos = GetActorLocation();
        SetActorLocation(FVector(0.0f, -800.0f, 300.0f), false, nullptr, ETeleportType::TeleportPhysics);
        if (UCharacterMovementComponent* EMC = GetCharacterMovement())
        {
            EMC->StopMovementImmediately();
        }
        UE_LOG(LogCommander, Warning,
            TEXT("Enemy %s fell out of the world at XY=(%.0f,%.0f) Z=%.0f - clamped back to arena"),
            *GetName(), FallPos.X, FallPos.Y, FallPos.Z);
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
        // Chase: drive the movement component's input vector directly.
        // (AddInputVector is unambiguous for unpossessed characters; the
        // APawn::AddMovementInput controller routing is not.)
        const FVector Dir = ToPlayer.GetSafeNormal2D();
        if (UCharacterMovementComponent* MC = GetCharacterMovement())
        {
            MC->AddInputVector(Dir, 1.0f);
        }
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
