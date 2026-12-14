#include "CommanderHUD.h"

#include "Canvas.h"
#include "CommanderCharacter.h"
#include "CommanderGameMode.h"
#include "CommanderHealthComponent.h"
#include "Engine/Canvas.h"
#include "Engine/Engine.h"
#include "Engine/Font.h"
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
    if (PC == nullptr)
    {
        return;
    }

    const float CX = SizeX * 0.5f;
    const float CY = SizeY * 0.5f;

    // ------------------------------------------------------------------
    // Crosshair: four ticks + center dot, dark shadow pass then white.
    // ------------------------------------------------------------------
    const float Gap = 5.0f;
    const float Len = 9.0f;
    const FLinearColor Shadow(0.0f, 0.0f, 0.0f, 0.75f);
    const FLinearColor White(1.0f, 1.0f, 1.0f, 0.95f);
    const float T = 2.0f;
    // up / down / left / right, shadow at +1px then white
    const FVector2D Segments[4][2] = {
        { FVector2D(CX, CY - Gap - Len), FVector2D(CX, CY - Gap) },
        { FVector2D(CX, CY + Gap),       FVector2D(CX, CY + Gap + Len) },
        { FVector2D(CX - Gap - Len, CY), FVector2D(CX - Gap, CY) },
        { FVector2D(CX + Gap, CY),       FVector2D(CX + Gap + Len, CY) },
    };
    for (const auto& Seg : Segments)
    {
        Canvas->DrawLine(Seg[0] + FVector2D(1.0f, 1.0f), Seg[1] + FVector2D(1.0f), Shadow, T);
        Canvas->DrawLine(Seg[0], Seg[1], White, T);
    }
    Canvas->DrawRect(CX - 1.5f + 1.0f, CY - 1.5f + 1.0f, 3.0f, 3.0f, Shadow);
    Canvas->DrawRect(CX - 1.5f, CY - 1.5f, 3.0f, 3.0f, White);

    // ------------------------------------------------------------------
    // Health bar, bottom-left: border, fill, numeric read.
    // ------------------------------------------------------------------
    const FVector BarPos(24.0f, SizeY - 56.0f);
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
    Canvas->DrawRect(BarPos.X - 2.0f, BarPos.Y - 2.0f, BarW + 4.0f, BarH + 4.0f, FLinearColor(0.05f, 0.05f, 0.08f, 0.85f));
    const float Pct = (MaxHealth > 0.0f) ? FMath::Clamp(Health / MaxHealth, 0.0f, 1.0f) : 0.0f;
    const FLinearColor Fill = (Pct > 0.5f) ? FLinearColor(0.25f, 0.85f, 0.3f, 1.0f)
                            : (Pct > 0.25f) ? FLinearColor(0.95f, 0.8f, 0.15f, 1.0f)
                                            : FLinearColor(0.9f, 0.15f, 0.1f, 1.0f);
    Canvas->DrawRect(BarPos.X, BarPos.Y, BarW * Pct, BarH, Fill);
    if (MaxHealth > 0.0f)
    {
        Canvas->DrawText(FString::Printf(TEXT("%.0f / %.0f"), Health, MaxHealth),
            BarPos.X + 8.0f, BarPos.Y + 2.0f, HudFont, 1.1f, FLinearColor::White);
    }

    // ------------------------------------------------------------------
    // Wave / kills, top-left.
    // ------------------------------------------------------------------
    if (ACommanderGameMode* Mode = Cast<ACommanderGameMode>(PC->GetAuthGameMode()))
    {
        const FString WaveText = FString::Printf(TEXT("WAVE %d / 3    KILLS %d"),
            FMath::Min(Mode->CurrentWave + 1, 3), Mode->TotalKills);
        Canvas->DrawText(WaveText, 24.0f, 20.0f, HudFont, 1.3f, FLinearColor(1.0f, 0.85f, 0.4f, 1.0f));

        // ------------------------------------------------------------------
        // Win / lose banner, centered.
        // ------------------------------------------------------------------
        if (Mode->bWon || Mode->bLost)
        {
            const FLinearColor BannerColor = Mode->bWon
                ? FLinearColor(0.3f, 1.0f, 0.45f, 1.0f)
                : FLinearColor(1.0f, 0.2f, 0.15f, 1.0f);
            const FString BannerText = Mode->bWon ? TEXT("ARENA CLEARED") : TEXT("YOU DIED");
            const float Scale = 3.2f;
            const FVector2D TextSize = Canvas->TextSize(BannerText, HudFont, Scale);
            Canvas->DrawText(BannerText,
                (SizeX - TextSize.X) * 0.5f + 2.0f, CY * 0.45f + 2.0f, HudFont, Scale,
                FLinearColor(0.0f, 0.0f, 0.0f, 0.8f));
            Canvas->DrawText(BannerText,
                (SizeX - TextSize.X) * 0.5f, CY * 0.45f, HudFont, Scale, BannerColor);
        }
    }
}
