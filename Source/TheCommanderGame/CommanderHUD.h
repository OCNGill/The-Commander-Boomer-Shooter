// The Commander - canvas HUD (LOOKS pass, round 007 evidence).
//
// Round 006/007 in-engine screenshots proved the "HUD" was engine debug
// messages - log lines a player never sees. A boomer shooter without a
// crosshair and a health read is a genre breach. Pure Canvas (AHUD::
// DrawHUD): zero UMG, zero assets, deterministic, survives the Shipping cook.
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/HUD.h"
#include "CommanderHUD.generated.h"

class UFont;

/**
 * Crosshair, health bar, wave/kill state and the win/lose banner, drawn on
 * the engine canvas every frame. Assigned via AGameModeBase::HUDClass.
 */
UCLASS()
class ACommanderHUD : public AHUD
{
    GENERATED_BODY()

public:
    ACommanderHUD();

    virtual void DrawHUD() override;

private:
    /** RobotoDistanceField, resolved in the constructor. */
    UPROPERTY()
    TObjectPtr<UFont> HudFont = nullptr;
};
