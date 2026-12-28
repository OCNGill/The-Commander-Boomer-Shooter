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
        // Round-033: movement input lives in PlayerTick (every frame) — timer
        // bursts crawl because PerformMovement consumes input every frame.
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

    // Fire only — aim is per-frame in PlayerTick (round-033 scar: 0.25s aim
    // staleness gave 8.9% hits against orbiting movement). FireOnce traces
    // the camera forward; the per-frame SetControlRotation keeps it fresh.
    if (Nearest != nullptr && MyChar != nullptr)
    {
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

    // Movement lives in BotMoveTick (0.05s fast timer — round-031 scar:
    // 0.25s AddInputVector bursts crawled at ~7uu/s; movement input must be
    // continuous like the enemy chase). BotTick keeps aim/fire/shots/heartbeat.

    // Throttled heartbeat (2s) + movement diag.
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
            UE_LOG(LogCommander, Display,
                TEXT("BOT MOVE: pos=%s vel=%s mode=%d grounded=%d"),
                *MyChar->GetActorLocation().ToCompactString(),
                *MyChar->GetVelocity().ToCompactString(),
                MC ? (int32)MC->MovementMode : -1,
                MC ? (int32)(MC->MovementMode == MOVE_Walking ? (MC->IsMovingOnGround() ? 1 : 0) : -1) : -1);
        }
    }
}

void ACommanderPlayerController::PlayerTick(float DeltaSeconds)
{
    Super::PlayerTick(DeltaSeconds);

    if (!bBotPlaytest)
    {
        return;
    }
    APawn* MyPawn = GetPawn();
    if (MyPawn == nullptr)
    {
        return;
    }
    ACommanderCharacter* MyChar = Cast<ACommanderCharacter>(MyPawn);
    if (MyChar == nullptr)
    {
        return;
    }
    UCharacterMovementComponent* MC = MyChar->GetCharacterMovement();
    if (MC == nullptr)
    {
        return;
    }

    // Nearest LIVE enemy, EVERY FRAME (round-033 scar: the 0.25s BotTick aim
    // cadence left the hitscan ray up to 112uu stale against orbiting
    // movement — 8.9% hit rate, wave stuck at 1, last enemy unkillable.
    // Aim every frame like the movement; FireOnce rides the fresh yaw.)
    ACommanderEnemy* Nearest = nullptr;
    float BestDistSq = TNumericLimits<float>::Max();
    const FVector Me = MyPawn->GetActorLocation();
    for (TActorIterator<ACommanderEnemy> It(GetWorld()); It; ++It)
    {
        ACommanderEnemy* E = *It;
        if (E == nullptr || E->IsDead())
        {
            continue;
        }
        // Round-036: never aim at an enemy that fell out of the world (the
        // Z-clamp brings it back; until then it is unkillable void and the
        // ray hits the floor at the bot's feet).
        if (E->GetActorLocation().Z < -200.0f)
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
    if (Nearest != nullptr)
    {
        const FVector ToTarget = Nearest->GetActorLocation() - Me;
        if (!ToTarget.IsNearlyZero())
        {
            // Full 3D aim at the enemy's capsule center (round 002: horizontal
            // traces flew through; pitch matters).
            SetControlRotation(ToTarget.Rotation());
        }
    }

    // Pure CCW orbit, EVERY FRAME (round-033 scar: timer-burst movement
    // input crawled at ~7uu/s because PerformMovement consumes
    // PendingInputVector every frame; the enemy chase — input added per
    // Tick — moves at full speed, and that is the pattern proven here).
    // Enemies (max 450) never catch a 600-speed orbiter; chord drift
    // spirals inward ~450uu/60s — clear of the center pillar (200uu) and
    // the pit (1700uu). AddInputVector is the proven path (engine source:
    // APawn::AddMovementInput is a pure passthrough to the same call).
    const FVector Radial = FVector(Me.X, Me.Y, 0.0f).GetSafeNormal2D();
    const FVector Tangent = Radial.IsNearlyZero()
        ? FVector(1.0f, 0.0f, 0.0f)
        : FVector(-Radial.Y, Radial.X, 0.0f);

    // Round-045c scar (second retest, 2026-12-28): ladder v2 ALSO failed —
    // escapes=41, teleports=0. Telemetry: each 1s backward slide produced a
    // momentary vel>10 blip, the "not pinned" reset fired, and the rung
    // counter wiped before the teleport could ever accumulate its 2s.
    // Velocity-based pin detection is too fragile. Ladder v3 — DISTANCE
    // ANCHORED: stuck time accumulates while the bot is pinned OR hasn't
    // drifted 50uu from the pin anchor (velocity blips irrelevant); free =
    // drifted 50uu+ (reset + re-anchor). Rungs: 2s anchored -> ONE 1s
    // backward-tangent slide; 2s more anchored -> teleport 45 deg ahead on
    // the ring (+50uu lift). Teleport reachable BY CONSTRUCTION: the slide
    // no longer resets the rung counter, and the anchor only clears on real
    // movement. Teleports capped at 6.
    const bool bPinned = MC->IsMovingOnGround()
        && MyChar->GetVelocity().Size2D() < 10.0f;
    if (BotPinAnchor.IsNearlyZero())
    {
        BotPinAnchor = Me;
    }
    const float AnchorDriftSq = FVector::DistSquared2D(Me, BotPinAnchor);
    const bool bAnchored = bPinned || AnchorDriftSq < 2500.0f;  // 50uu
    if (bAnchored)
    {
        BotStuckTime += DeltaSeconds;
    }
    else
    {
        BotStuckTime = 0.0f;
        BotUnstickTime = 0.0f;
        BotEscapes = 0;
        BotPinAnchor = Me;  // re-anchor on real freedom
    }
    if (BotUnstickTime > 0.0f)
    {
        BotUnstickTime -= DeltaSeconds;
        MC->AddInputVector(-Tangent, 1.0f);
    }
    else if (BotStuckTime > 2.0f && BotEscapes < 1)
    {
        ++BotEscapes;
        ++BotEscapeCount;
        BotUnstickTime = 1.0f;
        BotStuckTime = 0.0f;
        UE_LOG(LogCommander, Display,
            TEXT("BOT UNSTICK: backward slide at %s (escapes=%d teleports=%d)"),
            *Me.ToCompactString(), BotEscapeCount, BotTeleports);
        MC->AddInputVector(-Tangent, 1.0f);
    }
    else if (BotStuckTime > 2.0f && BotTeleports < 6)
    {
        const float Radius = 1500.0f;
        const float Angle = FMath::Atan2(Me.Y, Me.X) + FMath::DegreesToRadians(45.0f);
        const FVector Dest(FMath::Cos(Angle) * Radius, FMath::Sin(Angle) * Radius,
                           Me.Z + 50.0f);
        MyChar->SetActorLocation(Dest, false, nullptr, ETeleportType::TeleportPhysics);
        ++BotTeleports;
        BotStuckTime = 0.0f;
        BotEscapes = 0;
        BotPinAnchor = Dest;  // next frame's drift check anchors at the new spot
        UE_LOG(LogCommander, Display,
            TEXT("BOT UNSTICK: teleport #%d -> %s"), BotTeleports,
            *Dest.ToCompactString());
    }
    else
    {
        MC->AddInputVector(Tangent, 1.0f);
    }
}

void ACommanderPlayerController::BotComplete()
{
    GetWorldTimerManager().ClearTimer(BotTimerHandle);
    bBotPlaytest = false;  // stop the PlayerTick orbit the moment the run ends

    APawn* MyPawn = GetPawn();
    ACommanderCharacter* MyChar = MyPawn ? Cast<ACommanderCharacter>(MyPawn) : nullptr;
    ACommanderGameMode* Mode = GetWorld() ? Cast<ACommanderGameMode>(GetWorld()->GetAuthGameMode()) : nullptr;

    const float Health = (MyChar && MyChar->HealthComp) ? MyChar->HealthComp->Health : -1.0f;
    UE_LOG(LogCommander, Display,
        TEXT("BOT SUMMARY: elapsed=%.1f shots=%d hits=%d kills=%d wave=%d health=%.0f won=%d lost=%d escapes=%d teleports=%d"),
        BotElapsed,
        MyChar ? MyChar->ShotsFired : 0,
        MyChar ? MyChar->HitsLanded : 0,
        Mode ? Mode->TotalKills : -1,
        Mode ? Mode->CurrentWave : -99,
        Health,
        Mode ? Mode->bWon : false,
        Mode ? Mode->bLost : false,
        BotEscapeCount,
        BotTeleports);
    UE_LOG(LogCommander, Display, TEXT("=== BOT PLAYTEST COMPLETE ==="));

    RequestGracefulExit();
}

void ACommanderPlayerController::RequestGracefulExit()
{
    UE_LOG(LogCommander, Display, TEXT("=== COMMANDER GRACEFUL EXIT: ProjectSavedDir=%s ==="), *FPaths::ProjectSavedDir());
    UE_LOG(LogCommander, Display, TEXT("=== COMMANDER GRACEFUL EXIT: RequestExit(false) ==="));
    FGenericPlatformMisc::RequestExit(false);
}
