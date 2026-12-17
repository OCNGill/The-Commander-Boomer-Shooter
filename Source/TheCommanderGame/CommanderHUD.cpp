#include "CommanderHUD.h"

#include "CommanderCharacter.h"
#include "CommanderGameMode.h"
#include "CommanderHealthComponent.h"
#include "Engine/Canvas.h"
#include "Engine/Engine.h"
#include "Engine/Font.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "UObject/ConstructorHelpers.h"

ACommanderHUD::ACommanderHUD()
{
    static ConstructorHelpers::FObjectFinder<UFont> FontFinder(
        TEXT("/Engine/EngineFonts/RobotoDistanceField.RobotoDistanceField"));
    if (FontFinder.Succeeded())
    {
        HudFont = FontFinder.Object;
    }
}

void ACommanderHUD::DrawHUD()
{
    Super::DrawHUD();

    if (Canvas == nullptr || HudFont == nullptr)
    {
        return;
    }

    APlayerController* PC = GetOwningPlayerController();
    if (PC == nullptr || PC->GetWorld() == nullptr)
    {
        return;
    }

    // Screen size from the player controller (5.8 AHUD carries no SizeX/SizeY).
    int32 ViewW = 0, ViewH = 0;
    PC->GetViewportSize(ViewW, ViewH);
    if (ViewW <= 0) { ViewW = static_cast<int32>(Canvas->ClipX); }
    if (ViewH <= 0) { ViewH = static_cast<int32>(Canvas->ClipY); }
    if (ViewW <= 0 || ViewH <= 0)
    {
        return;
    }

    const float CX = ViewW * 0.5f;
    const float CY = ViewH * 0.5f;

    // ------------------------------------------------------------------
    // Crosshair: four ticks + center dot. Dark shadow pass, then white.
    // ------------------------------------------------------------------
    const float Gap = 5.0f;
    const float Len = 9.0f;
    const float T = 2.0f;
    const FLinearColor Shadow(0.0f, 0.0f, 0.0f, 0.75f);
    const FLinearColor White(1.0f, 1.0f, 1.0f, 0.95f);
    const FVector2D Segments[4][2] = {
        { FVector2D(CX, CY - Gap - Len), FVector2D(CX, CY - Gap) },
        { FVector2D(CX, CY + Gap),       FVector2D(CX, CY + Gap + Len) },
        { FVector2D(CX - Gap - Len, CY), FVector2D(CX - Gap, CY) },
        { FVector2D(CX + Gap, CY),       FVector2D(CX + Gap + Len, CY) },
    };
    for (const auto& Seg : Segments)
    {
        Canvas->K2_DrawLine(Seg[0] + FVector2D(1.0f, 1.0f), Seg[1] + FVector2D(1.0f), T, Shadow);
        Canvas->K2_DrawLine(Seg[0], Seg[1], T, White);
    }
    Canvas->K2_DrawLine(FVector2D(CX - 1.0f, CY), FVector2D(CX + 1.0f, CY), 3.0f, Shadow);
    Canvas->K2_DrawLine(FVector2D(CX, CY - 1.0f), FVector2D(CX, CY + 1.0f), 3.0f, Shadow);

    // ------------------------------------------------------------------
    // Health bar, bottom-left: dark backing band, colored fill band, number.
    // ------------------------------------------------------------------
    const float BarX = 24.0f;
    const float BarY = ViewH - 56.0f;
    const float BarW = 260.0f;
    const float BarH = 20.0f;
    float Health = -1.0f;
    float MaxHealth = -1.0f;
    if (ACommanderCharacter* Player = Cast<ACommanderCharacter>(PC->GetPawn()))
    {
        if (UCommanderHealthComponent* HC = Player->HealthComp)
        {
            Health = HC->Health;
            MaxHealth = HC->MaxHealth;
        }
    }
    Canvas->K2_DrawLine(FVector2D(BarX, BarY), FVector2D(BarX + BarW, BarY), BarH + 4.0f,
        FLinearColor(0.05f, 0.05f, 0.08f, 0.85f));
    const float Pct = (MaxHealth > 0.0f) ? FMath::Clamp(Health / MaxHealth, 0.0f, 1.0f) : 0.0f;
    const FLinearColor Fill = (Pct > 0.5f) ? FLinearColor(0.25f, 0.85f, 0.3f, 1.0f)
                            : (Pct > 0.25f) ? FLinearColor(0.95f, 0.8f, 0.15f, 1.0f)
                                            : FLinearColor(0.9f, 0.15f, 0.1f, 1.0f);
    if (Pct > 0.0f)
    {
        Canvas->K2_DrawLine(FVector2D(BarX, BarY), FVector2D(BarX + BarW * Pct, BarY), BarH, Fill);
    }
    if (MaxHealth > 0.0f)
    {
        Canvas->K2_DrawText(HudFont,
            FString::Printf(TEXT("%.0f / %.0f"), Health, MaxHealth),
            FVector2D(BarX + 8.0f, BarY - BarH * 0.5f - 6.0f),
            FVector2D(1.1f, 1.1f), FLinearColor::White,
            0.0f, FLinearColor(0.0f, 0.0f, 0.0f, 0.8f), FVector2D(1.0f, 1.0f));
    }

    // ------------------------------------------------------------------
    // Hostiles / kills, top-left. (Reskin 2026-12-17, Theo batch-2 finding:
    // the literal "WAVE 1 / 3" read in every packaged shot violated the
    // no-waves / H1Z1-open-structure directive. The internal spawner is still
    // wave-shaped until the Commander greenlights the encounter-lattice
    // refactor; the HUD no longer advertises it.)
    // ------------------------------------------------------------------
    if (ACommanderGameMode* Mode = Cast<ACommanderGameMode>(PC->GetWorld()->GetAuthGameMode()))
    {
        Canvas->K2_DrawText(HudFont,
            FString::Printf(TEXT("HOSTILES %d    KILLS %d"),
                Mode->AliveInWave, Mode->TotalKills),
            FVector2D(24.0f, 20.0f), FVector2D(1.3f, 1.3f),
            FLinearColor(1.0f, 0.85f, 0.4f, 1.0f),
            0.0f, FLinearColor(0.0f, 0.0f, 0.0f, 0.8f), FVector2D(1.0f, 1.0f));

        // ------------------------------------------------------------------
        // Win / lose banner, centered (bCentreX handles placement).
        // ------------------------------------------------------------------
        if (Mode->bWon || Mode->bLost)
        {
            const FLinearColor BannerColor = Mode->bWon
                ? FLinearColor(0.3f, 1.0f, 0.45f, 1.0f)
                : FLinearColor(1.0f, 0.2f, 0.15f, 1.0f);
            Canvas->K2_DrawText(HudFont,
                Mode->bWon ? TEXT("DISTRICT SECURED") : TEXT("YOU DIED"),
                FVector2D(ViewW * 0.5f, ViewH * 0.42f),
                FVector2D(3.2f, 3.2f), BannerColor,
                0.0f, FLinearColor(0.0f, 0.0f, 0.0f, 0.8f), FVector2D(2.0f, 2.0f),
                /*bCentreX*/ true);
        }
    }
}
