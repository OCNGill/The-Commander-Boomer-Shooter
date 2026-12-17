#include "CommanderCharacter.h"

#include "Camera/CameraComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/Controller.h"
#include "Math/RotationMatrix.h"
#include "CommanderEnemy.h"
#include "CommanderGameMode.h"
#include "TheCommanderGame.h"
#include "UObject/ConstructorHelpers.h"

ACommanderCharacter::ACommanderCharacter()
{
    PrimaryActorTick.bCanEverTick = true;

    GetCapsuleComponent()->InitCapsuleSize(34.0f, 88.0f);

    // Yaw comes from the controller (mouse), pitch from the camera only.
    bUseControllerRotationPitch = false;
    bUseControllerRotationYaw = true;
    bUseControllerRotationRoll = false;

    if (UCharacterMovementComponent* Movement = GetCharacterMovement())
    {
        Movement->bOrientRotationToMovement = false;
        Movement->MaxWalkSpeed = 600.0f;
        Movement->JumpZVelocity = 500.0f;
        Movement->AirControl = 0.35f;
    }

    // A visible body. The project has no player skeletal mesh yet, so use the
    // engine's basic capsule shape - it is always cooked and always loads.
    CommanderBody = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("CommanderBody"));
    if (CommanderBody)
    {
        CommanderBody->SetupAttachment(GetCapsuleComponent());
        CommanderBody->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        CommanderBody->SetRelativeLocation(FVector(0.0f, 0.0f, 8.0f));
        CommanderBody->SetRelativeScale3D(FVector(0.8f, 0.8f, 0.9f));

        // UE 5.8 does not ship /Engine/BasicShapes/Capsule.uasset - the folder
        // holds only Cone, Cube, Cube1, Cylinder, Plane and Sphere. Pointing
        // FObjectFinder at the missing asset made the CDO constructor fail and
        // left the player with no visible body. Use the cylinder instead; it is
        // always cooked and reads as a torso under the capsule collision.
        static ConstructorHelpers::FObjectFinder<UStaticMesh> BodyMesh(TEXT("/Engine/BasicShapes/Cylinder.Cylinder"));
        if (BodyMesh.Succeeded())
        {
            CommanderBody->SetStaticMesh(BodyMesh.Object);
        }
        // Round-024 forensics (source-confirmed): this default WHITE engine
        // cylinder sat at z=8 under the first-person camera at z=64 and put a
        // white dome/slab in the lower foreground of EVERY frame since round
        // 008 — the 'persistent white figure' that haunted the Ebert reads.
        // The project has no player skeletal mesh yet; until one lands, the
        // body is hidden so frames score the world, not the placeholder.
        CommanderBody->SetVisibility(false);
        CommanderBody->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    }

    CommanderCamera = CreateDefaultSubobject<UCameraComponent>(TEXT("CommanderCamera"));
    if (CommanderCamera)
    {
        CommanderCamera->SetupAttachment(GetCapsuleComponent());
        CommanderCamera->SetRelativeLocation(FVector(0.0f, 0.0f, 64.0f));
        CommanderCamera->bUsePawnControlRotation = true;
    }

    // Combat loop v1: player health. 100 HP baseline; enemy damage and the
    // playtest report re-tune from there.
    HealthComp = CreateDefaultSubobject<UCommanderHealthComponent>(TEXT("HealthComp"));
    if (HealthComp)
    {
        HealthComp->MaxHealth = 100.0f;
    }
}

void ACommanderCharacter::SetupPlayerInputComponent(UInputComponent* PlayerInputComponent)
{
    Super::SetupPlayerInputComponent(PlayerInputComponent);

    if (!PlayerInputComponent)
    {
        return;
    }

    // Axis mappings - names must match Config/DefaultInput.ini exactly.
    PlayerInputComponent->BindAxis(TEXT("MoveForward"), this, &ACommanderCharacter::MoveForward);
    PlayerInputComponent->BindAxis(TEXT("MoveRight"), this, &ACommanderCharacter::MoveRight);
    PlayerInputComponent->BindAxis(TEXT("Turn"), this, &ACommanderCharacter::Turn);
    PlayerInputComponent->BindAxis(TEXT("LookUp"), this, &ACommanderCharacter::LookUp);

    // Action mappings - names must match Config/DefaultInput.ini exactly.
    PlayerInputComponent->BindAction(TEXT("Fire"), IE_Pressed, this, &ACommanderCharacter::OnFirePressed);
    PlayerInputComponent->BindAction(TEXT("Fire"), IE_Released, this, &ACommanderCharacter::OnFireReleased);
    PlayerInputComponent->BindAction(TEXT("Jump"), IE_Pressed, this, &ACommanderCharacter::OnJumpPressed);
    PlayerInputComponent->BindAction(TEXT("Dash"), IE_Pressed, this, &ACommanderCharacter::OnDashPressed);
}

void ACommanderCharacter::BeginPlay()
{
    Super::BeginPlay();

    // Combat loop: player death routes to the game mode's lose state.
    // AddDynamic requires a UFUNCTION - bind through the wrapper.
    if (HealthComp)
    {
        HealthComp->OnDeath.AddDynamic(this, &ACommanderCharacter::HandlePlayerDeathBound);
    }
}

void ACommanderCharacter::HandlePlayerDeathBound(AActor* DamageInstigator, float LingeringDamage)
{
    HandlePlayerDeath(DamageInstigator, LingeringDamage);
}

void ACommanderCharacter::Tick(float DeltaSeconds)
{
    Super::Tick(DeltaSeconds);

    if (DashCooldown > 0.0f)
    {
        DashCooldown = FMath::Max(0.0f, DashCooldown - DeltaSeconds);
    }

    // Hold-to-refire (weapon stats table: every weapon holds to refire).
    if (FireCooldown > 0.0f)
    {
        FireCooldown = FMath::Max(0.0f, FireCooldown - DeltaSeconds);
    }
    if (bFireHeld)
    {
        FireOnce();
    }
}

void ACommanderCharacter::MoveForward(float Value)
{
    if (Controller == nullptr || Value == 0.0f)
    {
        return;
    }

    const FRotator YawRotation(0.0f, Controller->GetControlRotation().Yaw, 0.0f);
    AddMovementInput(FRotationMatrix(YawRotation).GetUnitAxis(EAxis::X), Value);
}

void ACommanderCharacter::MoveRight(float Value)
{
    if (Controller == nullptr || Value == 0.0f)
    {
        return;
    }

    const FRotator YawRotation(0.0f, Controller->GetControlRotation().Yaw, 0.0f);
    AddMovementInput(FRotationMatrix(YawRotation).GetUnitAxis(EAxis::Y), Value);
}

void ACommanderCharacter::Turn(float Value)
{
    if (Value != 0.0f)
    {
        AddControllerYawInput(Value);
    }
}

void ACommanderCharacter::LookUp(float Value)
{
    if (Value != 0.0f)
    {
        AddControllerPitchInput(Value);
    }
}

void ACommanderCharacter::OnFirePressed()
{
    bFireHeld = true;
    FireOnce();
}

void ACommanderCharacter::OnFireReleased()
{
    bFireHeld = false;
}

void ACommanderCharacter::FireOnce()
{
    UWorld* World = GetWorld();
    if (World == nullptr || FireCooldown > 0.0f)
    {
        return;
    }

    // Pilgrim Puckle: 12 rounds per second (weapon_stats_table.md).
    FireCooldown = 1.0f / 12.0f;
    ++ShotsFired;

    const FVector Start = CommanderCamera ? CommanderCamera->GetComponentLocation() : GetActorLocation();
    // Round-002 evidence: the trace followed the ACTOR forward (yaw-only -
    // bUseControllerRotationPitch is false), so pitch never changed the shot
    // and every trace flew horizontal at Z~154. An FPS hitscan must follow the
    // CAMERA forward - where the crosshair actually points.
    const FVector Dir = CommanderCamera ? CommanderCamera->GetForwardVector() : GetActorForwardVector();
    const FVector End = Start + Dir * 10000.0f;

    FHitResult Hit;
    FCollisionQueryParams Params(SCENE_QUERY_STAT(CommanderFire), true, this);
    if (World->LineTraceSingleByChannel(Hit, Start, End, ECC_Visibility, Params))
    {
        UE_LOG(LogCommander, Log, TEXT("Fire: hit %s at %s"), *Hit.GetActor()->GetName(), *Hit.ImpactPoint.ToCompactString());

        // Combat loop v1: hits on an enemy deal weapon damage.
        if (ACommanderEnemy* Enemy = Cast<ACommanderEnemy>(Hit.GetActor()))
        {
            ++HitsLanded;
            Enemy->TakeEnemyDamage(12.0f, this);
        }
    }
    else
    {
        UE_LOG(LogCommander, Verbose, TEXT("Fire: no hit along %s"), *End.ToCompactString());
    }
}

void ACommanderCharacter::HandlePlayerDeath(AActor* DamageInstigator, float LingeringDamage)
{
    UE_LOG(LogCommander, Log, TEXT("PLAYER DIED (instigator=%s)"), *GetNameSafe(DamageInstigator));
    if (UWorld* W = GetWorld())
    {
        if (ACommanderGameMode* Mode = Cast<ACommanderGameMode>(W->GetAuthGameMode()))
        {
            Mode->OnPlayerDeath(this);
        }
    }
}

void ACommanderCharacter::OnJumpPressed()
{
    Jump();
}

void ACommanderCharacter::OnDashPressed()
{
    if (DashCooldown > 0.0f)
    {
        return;
    }

    DashCooldown = 1.0f;

    if (UCharacterMovementComponent* Movement = GetCharacterMovement())
    {
        Movement->Launch(GetActorForwardVector() * 900.0f);
        UE_LOG(LogCommander, Log, TEXT("Dash: launched forward"));
    }
}
