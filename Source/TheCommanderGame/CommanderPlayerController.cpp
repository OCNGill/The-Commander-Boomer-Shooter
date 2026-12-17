#include "CommanderPlayerController.h"

#include "CommanderCharacter.h"
#include "CommanderEnemy.h"
#include "CommanderGameMode.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/GameModeBase.h"
#include "GameFramework/InputSettings.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/PlayerStart.h"
#include "InputCoreTypes.h"
#include "InputKeyEventArgs.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "HAL/PlatformMisc.h"
#include "TheCommanderGame.h"
#include "TimerManager.h"

ACommanderPlayerController::ACommanderPlayerController()
{
    bShowMouseCursor = false;
    bEnableClickEvents = false;
    bEnableMouseOverEvents = false;
    DefaultMouseCursor = EMouseCursor::Default;
}

void ACommanderPlayerController::BeginPlay()
{
    Super::BeginPlay();

    // Retro FPS input: gameplay only, mouse captured and hidden.
    FInputModeGameOnly InputMode;
    SetInputMode(InputMode);
    bShowMouseCursor = false;

    // FInputModeGameOnly only locks the mouse while the button is held down.
    // A shooter wants it locked for good, so set that on the viewport client
    // directly. FInputModeGameOnly has no cursor/lock setters of its own.
    if (UGameViewportClient* ViewportClient = GetWorld() ? GetWorld()->GetGameViewport() : nullptr)
    {
        ViewportClient->SetMouseLockMode(EMouseLockMode::LockAlways);
        ViewportClient->SetHideCursorDuringCapture(true);
    }

    UE_LOG(LogCommander, Log, TEXT("PlayerController %s ready: pawn=%s playerinput=%s"),
        *GetName(),
        *GetNameSafe(GetPawn()),
        *GetNameSafe(PlayerInput));

    if (FParse::Param(FCommandLine::Get(), TEXT("CommanderInputAudit")))
    {
        bInputAuditStarted = true;
        GetWorldTimerManager().SetTimerForNextTick(this, &ACommanderPlayerController::RunInputAudit);
    }

    // Bot playtest arm: -CommanderBotPlaytest OR -CommanderBotPlaytest=<seconds>.
    // Round 001 proved FParse::Param does NOT match the =value form (the param
    // reached the process - LogInit shows it - and the arm line never printed).
    int32 BotSeconds = 90;
    if (FParse::Param(FCommandLine::Get(), TEXT("CommanderBotPlaytest"))
        || FParse::Value(FCommandLine::Get(), TEXT("CommanderBotPlaytest="), BotSeconds))
    {
        bBotPlaytest = true;
        FParse::Value(FCommandLine::Get(), TEXT("CommanderBotPlaytest="), BotSeconds);
        BotDuration = FMath::Clamp(static_cast<float>(BotSeconds), 10.0f, 600.0f);
        UE_LOG(LogCommander, Display, TEXT("=== BOT PLAYTEST ARMED: duration=%.0fs ==="), BotDuration);
        GetWorldTimerManager().SetTimer(BotTimerHandle, this, &ACommanderPlayerController::BotTick, 0.25f, true);
    }
}

void ACommanderPlayerController::RunInputAudit()
{
    UWorld* World = GetWorld();
    if (World == nullptr)
    {
        return;
    }

    UE_LOG(LogCommander, Display, TEXT("=== COMMANDER INPUT AUDIT BEGIN ==="));
    UE_LOG(LogCommander, Display, TEXT("Map: %s"), *World->GetMapName());
    UE_LOG(LogCommander, Display, TEXT("GameMode: %s"), *GetNameSafe(World->GetAuthGameMode()));
    UE_LOG(LogCommander, Display, TEXT("PlayerController: %s"), *GetNameSafe(this));
    UE_LOG(LogCommander, Display, TEXT("Pawn: %s"), *GetNameSafe(GetPawn()));
    UE_LOG(LogCommander, Display, TEXT("PlayerInput: %s"), *GetNameSafe(PlayerInput));
    UE_LOG(LogCommander, Display, TEXT("InputComponent: %s"), *GetNameSafe(InputComponent));

    // The PlayerStart the pawn was spawned at, and the pawn itself.
    for (TActorIterator<APlayerStart> It(World); It; ++It)
    {
        UE_LOG(LogCommander, Display, TEXT("PlayerStart: %s at %s"), *It->GetName(), *It->GetActorLocation().ToCompactString());
    }

    // CommandedPawn, not Pawn: AController already has a Pawn member, and
    // shadowing it is a warning (C4458).
    if (const APawn* CommandedPawn = GetPawn())
    {
        UE_LOG(LogCommander, Display, TEXT("PawnLocationBefore: %s"), *CommandedPawn->GetActorLocation().ToCompactString());
        UE_LOG(LogCommander, Display, TEXT("PawnRotationBefore: %s"), *CommandedPawn->GetActorRotation().ToCompactString());
        UE_LOG(LogCommander, Display, TEXT("PawnVelocityBefore: %s"), *CommandedPawn->GetVelocity().ToCompactString());
    }

    // The mappings the live input stack resolved.
    if (const UInputSettings* InputSettings = GetDefault<UInputSettings>())
    {
        for (const FInputAxisKeyMapping& Axis : InputSettings->GetAxisMappings())
        {
            UE_LOG(LogCommander, Display, TEXT("AxisMapping: %s -> %s (scale %.2f)"),
                *Axis.AxisName.ToString(), *Axis.Key.GetDisplayName().ToString(), Axis.Scale);
        }
        for (const FInputActionKeyMapping& Action : InputSettings->GetActionMappings())
        {
            UE_LOG(LogCommander, Display, TEXT("ActionMapping: %s -> %s"),
                *Action.ActionName.ToString(), *Action.Key.GetDisplayName().ToString());
        }
    }

    // Simulate a real key press through the live player controller, so the
    // engine's own input stack does the work.
    InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::W, IE_Pressed, 1.0f));
    InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::MouseX, IE_Axis, 1.0f));

    GetWorldTimerManager().SetTimer(
        InputAuditTimerHandle,
        FTimerDelegate::CreateUObject(this, &ACommanderPlayerController::RunInputAuditAfterTick),
        0.25f,
        false);
}

void ACommanderPlayerController::RunInputAuditAfterTick()
{
    if (const APawn* CommandedPawn = GetPawn())
    {
        UE_LOG(LogCommander, Display, TEXT("PawnLocationAfter: %s"), *CommandedPawn->GetActorLocation().ToCompactString());
        UE_LOG(LogCommander, Display, TEXT("PawnRotationAfter: %s"), *CommandedPawn->GetActorRotation().ToCompactString());
        UE_LOG(LogCommander, Display, TEXT("PawnVelocityAfter: %s"), *CommandedPawn->GetVelocity().ToCompactString());
    }

    UE_LOG(LogCommander, Display, TEXT("ControlRotationAfter: %s"), *GetControlRotation().ToCompactString());

    // Release the simulated keys so a real session is not left holding W.
    InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::W, IE_Released, 0.0f));
    InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::MouseX, IE_Released, 0.0f));

    UE_LOG(LogCommander, Display, TEXT("=== COMMANDER INPUT AUDIT END ==="));

    // Optional graceful exit. The engine writes the stable PSO cache during a
    // normal shutdown, so a run that is force-killed never produces one - and
    // the Steam Deck build needs that cache because vkd3d-proton cannot create
    // the runtime PSOs the game would otherwise build on first draw.
    if (FParse::Param(FCommandLine::Get(), TEXT("CommanderExitAfterAudit")))
    {
        constexpr float GracefulExitDelay = 5.0f;
        UE_LOG(LogCommander, Display, TEXT("=== COMMANDER GRACEFUL EXIT SCHEDULED (delay %.1fs) ==="), GracefulExitDelay);
        GetWorldTimerManager().SetTimer(
            CommanderExitTimerHandle,
            FTimerDelegate::CreateUObject(this, &ACommanderPlayerController::RequestGracefulExit),
            GracefulExitDelay,
            false);
    }
}

void ACommanderPlayerController::BotTick()
{
    UWorld* World = GetWorld();
    if (World == nullptr)
    {
        return;
    }

    BotElapsed += 0.25f;
    // End early on a decided run (win/lose) - don't burn seconds firing at
    // corpses after the outcome is already on the board.
    ACommanderGameMode* ModeNow = GetWorld() ? Cast<ACommanderGameMode>(GetWorld()->GetAuthGameMode()) : nullptr;
    if (BotElapsed >= BotDuration || (ModeNow && (ModeNow->bWon || ModeNow->bLost)))
    {
        BotComplete();
        return;
    }

    APawn* MyPawn = GetPawn();
    ACommanderCharacter* MyChar = MyPawn ? Cast<ACommanderCharacter>(MyPawn) : nullptr;

    // Nearest LIVE enemy (IsDead corpses are skipped).
    ACommanderEnemy* Nearest = nullptr;
    float BestDistSq = TNumericLimits<float>::Max();
    const FVector Me = MyPawn ? MyPawn->GetActorLocation() : FVector::ZeroVector;
    for (TActorIterator<ACommanderEnemy> It(World); It; ++It)
    {
        ACommanderEnemy* E = *It;
        if (E == nullptr || E->IsDead())
        {
            continue;
        }
        const float DistSq = FVector::DistSquared(E->GetActorLocation(), Me);
        if (DistSq < BestDistSq)
        {
            BestDistSq = DistSq;
            Nearest = E;
        }
    }

    // Aim + fire. Yaw-only rotation on BOTH control and actor: FireOnce traces
    // along GetActorForwardVector(), so the actor yaw is what must turn. A
    // horizontal trace from camera height crosses the enemy capsule (0..~190uu).
    if (Nearest != nullptr && MyChar != nullptr)
    {
        const FVector ToTarget = Nearest->GetActorLocation() - Me;
        if (!ToTarget.IsNearlyZero())
        {
            // Full 3D aim at the enemy's capsule center: the camera uses pawn
            // control rotation and FireOnce traces the camera forward, so the
            // pitch matters now (round 002: horizontal traces flew through).
            SetControlRotation(ToTarget.Rotation());
        }
        MyChar->FireOnce();
    }

    // Bestiary screenshot capture (LOOKS job): opening wide shot at t=3s,
    // then one framed shot per 4s while the nearest enemy is in frame
    // (<=1400uu). The driver scans MAIN for fresh PNGs after the run.
    BotShotCooldown -= 0.25f;
    if (BotShotCount < 8)
    {
        const bool OpeningShot = !bBotShotOpeningDone && BotElapsed >= 3.0f;
        const bool FramedShot = BotShotCooldown <= 0.0f && Nearest != nullptr
            && BestDistSq <= 1400.0f * 1400.0f;
        if (OpeningShot || FramedShot)
        {
            if (GEngine && GEngine->GameViewport)
            {
                GEngine->GameViewport->ConsoleCommand(TEXT("HighResShot 1280x720"));
            }
            BotShotCount++;
            BotShotCooldown = 4.0f;
            bBotShotOpeningDone = true;
            UE_LOG(LogCommander, Display, TEXT("BOT SHOT: elapsed=%.1fs target=%s dist=%.0f count=%d"),
                BotElapsed,
                Nearest ? *Nearest->GetName() : TEXT("level"),
                Nearest ? FMath::Sqrt(BestDistSq) : -1.0f,
                BotShotCount);
        }
    }

    // Kiting v2 (round-028 scar): APawn::AddMovementInput's controller routing
    // is a NO-OP in this build — the enemy chase code documents the same scar
    // and drives the movement component directly (MC->AddInputVector).
    // Round-028 proved it: kiting via AddMovementInput compiled, ran, and
    // moved nothing (distance profiles identical to the no-kiting baseline).
    // v2: ORBIT the arena tangentially, biased away from the nearest enemy's
    // bearing — pure retreat pins the bot against the wall it spawns near
    // (5m from the south wall); orbiting keeps every chaser at a speed
    // disadvantage (bot 600 > max enemy 450) and finally exercises WIN.
    bool bKiting = false;
    if (Nearest != nullptr && MyChar != nullptr)
    {
        if (UCharacterMovementComponent* MC = MyChar->GetCharacterMovement())
        {
            const FVector Radial = FVector(Me.X, Me.Y, 0.0f).GetSafeNormal2D();
            FVector Tangent = FVector(-Radial.Y, Radial.X, 0.0f);
            const FVector ToE = (Nearest->GetActorLocation() - Me).GetSafeNormal2D();
            if (FVector::DotProduct(Tangent, ToE) > 0.0f)
            {
                Tangent = -Tangent;  // run along away from the enemy's bearing
            }
            MC->AddInputVector(Tangent, 1.0f);
            bKiting = true;
        }
    }

    // Strafe periodically (every ~4s for 0.5s) - movement while firing.
    // Same AddInputVector path as kiting (AddMovementInput is a no-op here).
    BotStrafeCooldown -= 0.25f;
    if (!bKiting && BotStrafeCooldown <= 0.0f && BotStrafeTimeLeft <= 0.0f && MyPawn != nullptr)
    {
        const float Yaw = FMath::FRandRange(0.0f, 2.0f) * PI;
        BotStrafeDir = FVector(FMath::Cos(Yaw), FMath::Sin(Yaw), 0.0f);
        BotStrafeTimeLeft = 0.5f;
        BotStrafeCooldown = 4.0f;
    }
    if (!bKiting && BotStrafeTimeLeft > 0.0f && MyChar != nullptr)
    {
        if (UCharacterMovementComponent* MC = MyChar->GetCharacterMovement())
        {
            MC->AddInputVector(BotStrafeDir, 1.0f);
        }
        BotStrafeTimeLeft -= 0.25f;
    }

    // Throttled heartbeat (2s) + movement diag (round-029 scar: the bot never
    // moves — AddMovementInput AND MC->AddInputVector both no-op while enemies
    // chase fine. Log vel/mode/controller/kiting to settle it in one cycle.)
    BotLogCooldown -= 0.25f;
    if (BotLogCooldown <= 0.0f)
    {
        BotLogCooldown = 2.0f;
        UE_LOG(LogCommander, Display, TEXT("BOT: elapsed=%.1fs target=%s dist=%.0f shots=%d hits=%d"),
            BotElapsed,
            Nearest ? *Nearest->GetName() : TEXT("none"),
            Nearest ? FMath::Sqrt(BestDistSq) : -1.0f,
            MyChar ? MyChar->ShotsFired : 0,
            MyChar ? MyChar->HitsLanded : 0);
        if (MyChar != nullptr)
        {
            UCharacterMovementComponent* MC = MyChar->GetCharacterMovement();
            APlayerController* PC = MyChar->GetController()
                ? Cast<APlayerController>(MyChar->GetController()) : nullptr;
            UE_LOG(LogCommander, Display,
                TEXT("BOT MOVE: pos=%s vel=%s mode=%d ctrl=%d local=%d kite=%d grounded=%d"),
                *MyChar->GetActorLocation().ToCompactString(),
                *MyChar->GetVelocity().ToCompactString(),
                MC ? (int32)MC->MovementMode : -1,
                PC != nullptr ? 1 : 0,
                (PC != nullptr && PC->IsLocallyControlled()) ? 1 : 0,
                bKiting ? 1 : 0,
                MC ? (int32)(MC->MovementMode == MOVE_Walking ? (MC->IsMovingOnGround() ? 1 : 0) : -1) : -1);
        }
    }
}

void ACommanderPlayerController::BotComplete()
{
    GetWorldTimerManager().ClearTimer(BotTimerHandle);

    APawn* MyPawn = GetPawn();
    ACommanderCharacter* MyChar = MyPawn ? Cast<ACommanderCharacter>(MyPawn) : nullptr;
    ACommanderGameMode* Mode = GetWorld() ? Cast<ACommanderGameMode>(GetWorld()->GetAuthGameMode()) : nullptr;

    const float Health = (MyChar && MyChar->HealthComp) ? MyChar->HealthComp->Health : -1.0f;
    UE_LOG(LogCommander, Display,
        TEXT("BOT SUMMARY: elapsed=%.1f shots=%d hits=%d kills=%d wave=%d health=%.0f won=%d lost=%d"),
        BotElapsed,
        MyChar ? MyChar->ShotsFired : 0,
        MyChar ? MyChar->HitsLanded : 0,
        Mode ? Mode->TotalKills : -1,
        Mode ? Mode->CurrentWave : -99,
        Health,
        Mode ? Mode->bWon : false,
        Mode ? Mode->bLost : false);
    UE_LOG(LogCommander, Display, TEXT("=== BOT PLAYTEST COMPLETE ==="));

    RequestGracefulExit();
}

void ACommanderPlayerController::RequestGracefulExit()
{
    UE_LOG(LogCommander, Display, TEXT("=== COMMANDER GRACEFUL EXIT: ProjectSavedDir=%s ==="), *FPaths::ProjectSavedDir());
    UE_LOG(LogCommander, Display, TEXT("=== COMMANDER GRACEFUL EXIT: RequestExit(false) ==="));
    FGenericPlatformMisc::RequestExit(false);
}
