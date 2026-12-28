// The Commander - player controller.
//
// The packaged build used to run with the engine's default APlayerController
// and the legacy UPlayerInput class, which is what produced the engine log
// warning:
//   "UEnhancedInputLocalPlayerSubsystem for Local Player 'LocalPlayer_0' does
//    not have a valid PlayerInput object."
//
// The fix has two halves:
//   1. Config/DefaultInput.ini sets DefaultPlayerInputClass to
//      /Script/EnhancedInput.EnhancedPlayerInput, so the local player owns a
//      real EnhancedPlayerInput and the subsystem warning disappears.
//   2. This controller sets the gameplay input mode (mouse captured, no
//      cursor) so the mouse axes in DefaultInput.ini actually reach the pawn.
//
// The axis and action BINDINGS live on the pawn
// (ACommanderCharacter::SetupPlayerInputComponent), because that is where
// the engine expects a character's movement bindings to be.

#pragma once

#include "CoreMinimal.h"
#include "GameFramework/PlayerController.h"
#include "TimerManager.h"
#include "CommanderPlayerController.generated.h"

/**
 * Player controller for The Commander.
 *
 * Owns the input mode for the game and hosts the in-engine input audit
 * (enabled with the -CommanderInputAudit command line switch) which prints
 * the resolved mappings and the pawn's real response to a simulated input.
 */
UCLASS()
class ACommanderPlayerController : public APlayerController
{
    GENERATED_BODY()

public:
    ACommanderPlayerController();

    virtual void BeginPlay() override;

    /** Print the live input state, then simulate a real key press and re-read it. */
    void RunInputAudit();

    /** Second half of the audit: read the pawn after the simulated input ticked. */
    void RunInputAuditAfterTick();

    /**
     * Bot playtest tick (-CommanderBotPlaytest[=seconds]).
     *
     * The night-iteration lane needs gameplay evidence without human hands
     * (Code Bear pattern: the model plays the game and fixes what it sees).
     * Every 0.25s the bot aims at the nearest LIVE enemy, pulls the trigger
     * (FireOnce is cooldown-gated, so every-tick calls are safe) and strafes
     * periodically so it is not a static turret.
     */
    void BotTick();

    /**
     * Per-frame controller tick (round-032/033 scar).
     *
     * Movement input on ANY timer crawls: PerformMovement consumes
     * PendingInputVector EVERY frame, so burst input decays to ~7uu/s
     * (measured at both 0.25s and 0.05s). The enemy chase proves the fix:
     * add input EVERY frame. PlayerTick (gated on bBotPlaytest) drives the
     * pure CCW orbit; human play is untouched (flag false).
     */
    virtual void PlayerTick(float DeltaSeconds) override;

    /** Bot playtest end: log the BOT SUMMARY line, then graceful exit. */
    void BotComplete();

    /**
     * Ask the engine to shut down normally.
     *
     * A killed process never runs FEngineLoop::PreExit, which is where the
     * engine writes the stable PSO cache. The Steam Deck build dies on the
     * first runtime-created PSO because vkd3d-proton cannot create it, and the
     * only way to get that PSO into a cache we can ship is to let a run
     * finish and record it.
     */
    void RequestGracefulExit();

protected:
    /** True once the audit has been kicked off. */
    bool bInputAuditStarted = false;

    /** Handle for the audit's follow-up timer. */
    FTimerHandle InputAuditTimerHandle;

    /** Handle for the post-audit graceful-exit timer. */
    FTimerHandle CommanderExitTimerHandle;

    // --- bot playtest state (-CommanderBotPlaytest[=seconds]) ---
    bool bBotPlaytest = false;
    float BotDuration = 90.0f;
    float BotElapsed = 0.0f;
    FTimerHandle BotTimerHandle;
    float BotLogCooldown = 0.0f;
    FVector BotStrafeDir = FVector::ZeroVector;
    // Round-045 (2026-12-28): orbit-unstuck ladder state (see PlayerTick).
    float BotStuckTime = 0.0f;
    float BotUnstickTime = 0.0f;
    int32 BotTeleports = 0;
    int32 BotEscapes = 0;       // ladder rung counter (reset on free/teleport)
    int32 BotEscapeCount = 0;   // cumulative escapes this round (summary line)
    FVector BotPinAnchor = FVector::ZeroVector;  // round-045c: drift anchor
    float BotStrafeTimeLeft = 0.0f;
    float BotStrafeCooldown = 2.0f;

    // --- bestiary screenshot capture (LOOKS job, round 006+) ---
    // One opening wide shot at t=3s, then a framed shot every 4s while the
    // nearest LIVE enemy is within 1400uu. HighResShot PNGs are scanned and
    // pulled back by Tools/ue/nightshift_run.py after the run.
    int32 BotShotCount = 0;
    float BotShotCooldown = 4.0f;
    bool bBotShotOpeningDone = false;
};
