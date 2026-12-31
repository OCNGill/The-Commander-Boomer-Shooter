#include "CommanderLevelFixSubsystem.h"

#include "CommanderLevelFix.h"
#include "CommanderLevelFixValues.h"

#include "Components/DirectionalLightComponent.h"
#include "Components/ExponentialHeightFogComponent.h"
#include "Components/SkyAtmosphereComponent.h"
#include "Components/SkyLightComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/LocalLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Components/PrimitiveComponent.h"
#include "Components/ActorComponent.h"
#include "Components/BrushComponent.h"
#include "Engine/DirectionalLight.h"
#include "Engine/ExponentialHeightFog.h"
#include "Engine/PostProcessVolume.h"
#include "Engine/SkyLight.h"
#include "Engine/PointLight.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Materials/MaterialInterface.h"
#include "UObject/ConstructorHelpers.h"
#include "UObject/UObjectGlobals.h"

namespace
{
	/**
	 * Promotes an actor's primitive components to Movable.
	 *
	 * A static-mobility component refuses to move once play has begun: the
	 * move is rejected and the level fix silently does nothing, so the arena
	 * ships with the original geometry. Every actor this subsystem repositions
	 * has to be made movable first.
	 */
	void MakeActorMovable(AActor& Actor)
	{
		for (UActorComponent* Component : Actor.GetComponents())
		{
			if (UPrimitiveComponent* Primitive = Cast<UPrimitiveComponent>(Component))
			{
				Primitive->SetMobility(EComponentMobility::Movable);
			}
		}
	}
}

using namespace CommanderLevelFixValues;

namespace CommanderLevelFixPrivate
{
	// FNames of the map actors, as stored in Content/Maps/M_Blockout01.umap.
	// Actor labels ("BO_PitRim_W") do NOT survive a Shipping cook, so the
	// always-serialized FNames are the only reliable handle.
	static const TCHAR* RimNames[] =
	{
		TEXT("StaticMeshActor_36"), // BO_PitRim_W
		TEXT("StaticMeshActor_37"), // BO_PitRim_N
		TEXT("StaticMeshActor_38"), // BO_PitRim_S
		TEXT("StaticMeshActor_43"), // BO_PitRim_E1
		TEXT("StaticMeshActor_44"), // BO_PitRim_E2
	};
	static const int32 RimCount = UE_ARRAY_COUNT(RimNames);

	static const TCHAR* LedgeNames[] =
	{
		TEXT("StaticMeshActor_56"), // BO_PillarStep_1
		TEXT("StaticMeshActor_57"), // BO_PillarStep_2
		TEXT("StaticMeshActor_58"), // BO_PillarStep_3
	};
	static const int32 LedgeCount = UE_ARRAY_COUNT(LedgeNames);

	static const TCHAR* PitRampName = TEXT("StaticMeshActor_52");  // BO_Ramp_Pit
	static const TCHAR* PillarName = TEXT("StaticMeshActor_23");   // BO_Pillar_Center
	static const TCHAR* CoverTemplateName = TEXT("StaticMeshActor_24"); // BO_Cover_00
	static const TCHAR* KeycardName = TEXT("StaticMeshActor_13");  // PU_KeyGreen_PillarTop
}

UCommanderLevelFixSubsystem::UCommanderLevelFixSubsystem(const FObjectInitializer& ObjectInitializer)
	: Super(ObjectInitializer)
{
	// Hard references so the engine meshes are cooked into the package:
	// a Shipping cook drops anything only referenced at runtime.
	static ConstructorHelpers::FObjectFinder<UStaticMesh> CubeFinder(TEXT("/Engine/BasicShapes/Cube.Cube"));
	if (CubeFinder.Succeeded())
	{
		CubeMesh = CubeFinder.Object;
	}
	static ConstructorHelpers::FObjectFinder<UStaticMesh> CylinderFinder(TEXT("/Engine/BasicShapes/Cylinder.Cylinder"));
	if (CylinderFinder.Succeeded())
	{
		CylinderMesh = CylinderFinder.Object;
	}
}

bool UCommanderLevelFixSubsystem::ShouldCreateSubsystem(UObject* Outer) const
{
	if (!Super::ShouldCreateSubsystem(Outer))
	{
		return false;
	}
	const UWorld* World = Cast<UWorld>(Outer);
	if (!World)
	{
		return false;
	}
	const EWorldType::Type WorldType = World->WorldType;
	return WorldType == EWorldType::Game || WorldType == EWorldType::PIE
		|| (WorldType == EWorldType::Editor
			&& FParse::Param(FCommandLine::Get(), TEXT("CommanderLevelFixEditor")));
}

void UCommanderLevelFixSubsystem::Initialize(FSubsystemCollectionBase& Collection)
{
	Super::Initialize(Collection);

#if WITH_EDITOR
	// Headless editor verification only: OnWorldBeginPlay never fires for an
	// editor world, so without this hook the runtime fixes are unobservable
	// outside PIE/game. Gated on -CommanderLevelFixEditor (commandlet flag);
	// a normal editor session is untouched. A deferred timer proved racy
	// (UnrealEditor-Cmd may exit ~2s after the Python script returns, before
	// any world tick), so apply synchronously if the world already holds
	// actors; load_map creates the world after spawning its persistent level.
	if (UWorld* World = GetWorld())
	{
		if (World->WorldType == EWorldType::Editor
			&& FParse::Param(FCommandLine::Get(), TEXT("CommanderLevelFixEditor")))
		{
			UE_LOG(LogCommanderLevelFix, Log,
				TEXT("Editor hook: applying fixes to %s"), *World->GetName());
			ApplyFixesToWorld(*World);
			// Retry once next tick: Initialize fires before the persistent
			// level's actors spawn, so anchor-dependent fixes (pit rim,
			// pillar ledges) miss on the first pass. ApplyFixesToWorld is
			// idempotent for spawns (FindByName guards), so no duplicates.
			FTimerHandle Handle;
			World->GetTimerManager().SetTimerForNextTick(
				[this, World]()
				{
					if (IsValid(this) && IsValid(World))
					{
						ApplyFixesToWorld(*World);
					}
				});
		}
	}
#endif
}

void UCommanderLevelFixSubsystem::OnWorldBeginPlay(UWorld& InWorld)
{
	Super::OnWorldBeginPlay(InWorld);
	ApplyFixesToWorld(InWorld);
}

void UCommanderLevelFixSubsystem::ApplyFixes()
{
	if (UWorld* World = GetWorld())
	{
		ApplyFixesToWorld(*World);
	}
}

AActor* UCommanderLevelFixSubsystem::FindByName(UWorld& World, const TCHAR* Name)
{
	for (TActorIterator<AActor> It(&World); It; ++It)
	{
		if (It->GetFName() == FName(Name))
		{
			return *It;
		}
	}
	return nullptr;
}

bool UCommanderLevelFixSubsystem::SetHeightBand(AActor& Actor, double BottomZ, double TopZ)
{
	UStaticMeshComponent* Mesh = Actor.GetRootComponent() ? Cast<UStaticMeshComponent>(Actor.GetRootComponent()) : nullptr;
	if (!Mesh)
	{
		return false;
	}

	// UE 5.8: UStaticMeshComponent::GetLocalBounds takes the min/max out
	// parameters, and it hides the zero-argument USceneComponent overload.
	FVector BoundsMin = FVector::ZeroVector;
	FVector BoundsMax = FVector::ZeroVector;
	Mesh->GetLocalBounds(BoundsMin, BoundsMax);
	const double LocalHeight = BoundsMax.Z - BoundsMin.Z;
	if (LocalHeight <= KINDA_SMALL_NUMBER)
	{
		// Flat geometry (a plane): just move it so its surface sits at TopZ.
		FVector Location = Actor.GetActorLocation();
		Location.Z = TopZ - BoundsMax.Z;
		MakeActorMovable(Actor);
		Actor.SetActorLocation(Location);
		return true;
	}

	const FVector Location = Actor.GetActorLocation();
	const FVector Scale = Actor.GetActorScale3D();

	// World height of the mesh along Z, and the mesh's local top offset from
	// the actor origin.
	const double WorldHeight = LocalHeight * FMath::Abs(Scale.Z);
	if (WorldHeight <= KINDA_SMALL_NUMBER)
	{
		return false;
	}
	const double LocalTopOffset = BoundsMax.Z;

	// Scale the actor so the mesh spans the requested band, then move it.
	const double NewScaleZ = (TopZ - BottomZ) / WorldHeight * FMath::Sign(Scale.Z == 0.0 ? 1.0 : Scale.Z);
	FVector NewScale = Scale;
	NewScale.Z = NewScaleZ;
	MakeActorMovable(Actor);
	Actor.SetActorScale3D(NewScale);

	// After scaling about the actor origin, the mesh top sits at
	// Location.Z + NewScaleZ * LocalTopOffset. Solve for Location.Z.
	const double NewLocationZ = TopZ - NewScaleZ * LocalTopOffset;
	FVector NewLocation = Location;
	NewLocation.Z = NewLocationZ;
	MakeActorMovable(Actor);
	Actor.SetActorLocation(NewLocation);
	return true;
}

UMaterialInterface* UCommanderLevelFixSubsystem::GrabMapMaterial(UWorld& World, const TCHAR* Name)
{
	AActor* Source = FindByName(World, Name);
	if (!Source)
	{
		return nullptr;
	}
	UStaticMeshComponent* Mesh = Cast<UStaticMeshComponent>(Source->GetRootComponent());
	return Mesh ? Mesh->GetMaterial(0) : nullptr;
}

void UCommanderLevelFixSubsystem::ApplyFixesToWorld(UWorld& World)
{
	using namespace CommanderLevelFixPrivate;

	int32 Fixed = 0;

	// ------------------------------------------------------------------
	// 1. The pit rim posts.
	//
	// Five 1x1x2 m posts whose tops stand 1.00 m above the arena floor turn
	// the pit into a walled pen on flat ground. Sink them to a 0.25 m lip
	// that still reaches the pit floor, so the hole reads as a hole.
	// ------------------------------------------------------------------
	for (int32 i = 0; i < RimCount; ++i)
	{
		AActor* Rim = FindByName(World, RimNames[i]);
		if (!Rim)
		{
			UE_LOG(LogCommanderLevelFix, Warning, TEXT("Pit rim actor %s not found"), RimNames[i]);
			continue;
		}
		if (SetHeightBand(*Rim, PitRimBottomZ * 100.0, PitRimTopZ * 100.0))
		{
			++Fixed;
			UE_LOG(LogCommanderLevelFix, Log, TEXT("Pit rim %s lowered to a %.2f m lip"),
				RimNames[i], PitRimHeightAboveFloorM);
		}
	}

	// ------------------------------------------------------------------
	// 2. The pit ramp.
	//
	// BO_Ramp_Pit is a 0.50 m thick slab rolled 29.055 degrees. Its top face
	// runs z=-0.78 at the pit end to z=+0.22 at the arena end, so the exit is
	// a 0.22 m lip and the bottom end floats above the pit floor. Sink it by
	// 0.22 m: the top face then lands flush with the arena floor at the east
	// rim and flush with the pit floor at the bottom.
	// ------------------------------------------------------------------
	if (AActor* Ramp = FindByName(World, PitRampName))
	{
		FVector Location = Ramp->GetActorLocation();
		Location.Z -= PitRampLowerM * 100.0;
		MakeActorMovable(*Ramp);
		Ramp->SetActorLocation(Location);
		++Fixed;
		UE_LOG(LogCommanderLevelFix, Log, TEXT("Pit ramp %s sunk %.2f m (flush landing)"),
			PitRampName, PitRampLowerM);
	}
	else
	{
		UE_LOG(LogCommanderLevelFix, Warning, TEXT("Pit ramp actor %s not found"), PitRampName);
	}

	// ------------------------------------------------------------------
	// 3. The pillar climb.
	//
	// The three ledges sat at 30, 150 and 270 degrees around the solid
	// 4.00 m pillar post: 3.28 m edge to edge with the pillar body between
	// them. Re-space them to a 60 degree spiral on a 3.20 m radius. The
	// vertical rises are unchanged (2.00 / 3.90 / 5.80 m ledge tops), so
	// every hop stays inside the 2.50 m jump budget, and the jump arc now
	// clears the pillar instead of crossing it.
	// ------------------------------------------------------------------
	static const double LedgeAngles[3] = { PillarLedgeAngle1Deg, PillarLedgeAngle2Deg, PillarLedgeAngle3Deg };
	for (int32 i = 0; i < LedgeCount; ++i)
	{
		AActor* Ledge = FindByName(World, LedgeNames[i]);
		if (!Ledge)
		{
			UE_LOG(LogCommanderLevelFix, Warning, TEXT("Pillar ledge actor %s not found"), LedgeNames[i]);
			continue;
		}
		const double Angle = FMath::DegreesToRadians(LedgeAngles[i]);
		FVector Location = Ledge->GetActorLocation();
		Location.X = FMath::Cos(Angle) * PillarLedgeRadiusM * 100.0;
		Location.Y = FMath::Sin(Angle) * PillarLedgeRadiusM * 100.0;
		MakeActorMovable(*Ledge);
		Ledge->SetActorLocation(Location);
		++Fixed;
		UE_LOG(LogCommanderLevelFix, Log, TEXT("Pillar ledge %s moved to %.0f deg / %.2f m radius"),
			LedgeNames[i], LedgeAngles[i], PillarLedgeRadiusM);
	}

	// ------------------------------------------------------------------
	// 4. Cover around the pillar.
	//
	// There were ZERO cover blocks within 8 m of the pillar axis, so the
	// fight at the objective had no cover. Add two blocks on the east/west
	// tangent lines, 6.50 m out - inside 8 m of the axis, clear of the ledge
	// spiral and of the drop-to-pillar sight line.
	// ------------------------------------------------------------------
	{
		UMaterialInterface* CoverMaterial = GrabMapMaterial(World, CoverTemplateName);
		UMaterialInterface* PillarMaterial = GrabMapMaterial(World, PillarName);

		// Runtime load, NOT ConstructorHelpers::FObjectFinder. FObjectFinder is
		// legal only inside a constructor; calling it from BeginPlay asserts
		// "FObjectFinders can't be used outside of constructors" and hard-crashes
		// the packaged game on the first world load. The cooked CDO references
		// (CubeMesh / CylinderMesh) are tried first; LoadObject is the fallback
		// for a cook that dropped the engine primitives.
		UStaticMesh* Cube = CubeMesh ? CubeMesh.Get()
			: LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cube.Cube"));
		UStaticMesh* Cylinder = CylinderMesh ? CylinderMesh.Get()
			: LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cylinder.Cylinder"));

		const float SpawnZ = PillarCoverHeightM * 50.0f;

		for (int32 Side = 0; Side < 2; ++Side)
		{
			const float X = (Side == 0 ? PillarCoverX : -PillarCoverX) * 100.0f;
			const float Y = PillarCoverY * 100.0f;

			FActorSpawnParameters Params;
			Params.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
			Params.Name = FName(*FString::Printf(TEXT("CommanderCover_%d"), Side));

			AStaticMeshActor* Cover = World.SpawnActor<AStaticMeshActor>(
				AStaticMeshActor::StaticClass(), FVector(X, Y, SpawnZ), FRotator::ZeroRotator, Params);
			if (!Cover)
			{
				continue;
			}
			if (UStaticMeshComponent* Mesh = Cover->GetStaticMeshComponent())
			{
				if (Cube)
				{
					Mesh->SetStaticMesh(Cube);
				}
				Mesh->SetRelativeScale3D(FVector(PillarCoverSizeM, PillarCoverSizeM, PillarCoverHeightM));
				if (CoverMaterial)
				{
					Mesh->SetMaterial(0, CoverMaterial);
				}
				Mesh->SetCollisionProfileName(TEXT("BlockAll"));
			}
			++Fixed;
			UE_LOG(LogCommanderLevelFix, Log, TEXT("Cover block added at x=%.2f m near the pillar"), X / 100.0f);
		}

		// ------------------------------------------------------------------
		// 5. The keycard landmark.
		//
		// PU_KeyGreen_PillarTop is a 0.55 m emissive cube that renders 6.8 x
		// 9.0 px at 38 m - a 7-pixel speck, off-frame in four of six ground
		// frames. Give the pillar top a lit column beside the keycard so the
		// objective reads from anywhere on the arena floor.
		// ------------------------------------------------------------------
		{
			FActorSpawnParameters Params;
			Params.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
			Params.Name = TEXT("CommanderKeycardBeacon");

			const FVector BeaconLocation(
				BeaconOffsetX * 100.0f,
				BeaconOffsetY * 100.0f,
				(PillarTopZ + BeaconHeightM * 0.5f) * 100.0f);

			AStaticMeshActor* Beacon = World.SpawnActor<AStaticMeshActor>(
				AStaticMeshActor::StaticClass(), BeaconLocation, FRotator::ZeroRotator, Params);
			if (Beacon)
			{
				if (UStaticMeshComponent* Mesh = Beacon->GetStaticMeshComponent())
				{
					if (Cylinder)
					{
						Mesh->SetStaticMesh(Cylinder);
					}
					Mesh->SetRelativeScale3D(FVector(BeaconRadiusM * 2.0f, BeaconRadiusM * 2.0f, BeaconHeightM));
					if (PillarMaterial)
					{
						Mesh->SetMaterial(0, PillarMaterial);
					}
					Mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
				}
				++Fixed;
				UE_LOG(LogCommanderLevelFix, Log, TEXT("Keycard beacon column added on the pillar top"));
			}
		}
		// ------------------------------------------------------------------
		// 6. Sky dome, ambient fill, depth fog.
		//
		// Round 006/007 in-engine screenshots: the frozen map carries one
		// soft light and no sky - the arena floats in a black void. Spawn
		// the three actors that give it a sky dome, sky-tinted ambient fill
		// and subtle depth fog. Same spawn pattern as the beacon; idempotent
		// by FName. API names verified against the 5.8 engine headers.
		// ------------------------------------------------------------------
		if (!FindByName(World, TEXT("CommanderSkyAtmosphere")))
		{
			FActorSpawnParameters Params;
			Params.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
			Params.Name = TEXT("CommanderSkyAtmosphere");
			AStaticMeshActor* Holder = World.SpawnActor<AStaticMeshActor>(
				AStaticMeshActor::StaticClass(), FVector(0.0f, 0.0f, 600.0f), FRotator::ZeroRotator, Params);
			if (Holder)
			{
				USkyAtmosphereComponent* Sky = NewObject<USkyAtmosphereComponent>(Holder, TEXT("CommanderSkyComp"));
				if (Sky)
				{
					// CYCLE-2 NIGHT ATMOSPHERE (2026-12-31, evidence: v6_ae pixel
					// A/B + vision reads). Cycle 1 (histogram AE at engine defaults)
					// measured: crush>25% 2/8 -> 1/8 (worst 59.5 -> 35.1) but
					// blow>15% 4/8 -> 5/8 (worst 44.8 -> 58.1). Both residual
					// failures trace to ONE outlier: the default Earth atmosphere
					// renders a PALE DAYLIGHT sky over a night district.
					// - shot 00005 (sun-facing, big sky): AE lifted to mid-gray ->
					//   sky + sunlit ground 58% >=200 luma; vision: "reads as
					//   daylight", no night mood.
					// - shot 00006 (wall-facing, thin sky sliver): the near-white
					//   band dominated the histogram -> AE DARKENED already-dark
					//   walls -> 35% crushed. The sky swings the meter both ways.
					// Fix at the source: scale the scattering coefficients down so
					// the dome reads NIGHT (the district identity, fix #4: harbor
					// floods + streetlamps). Ratios, not absolutes — engine
					// defaults are physics-normalized (Rayleigh scale = 0.0331,
					// Multi = 1.0; verified in 5.8 SkyAtmosphereComponent.cpp),
					// so scale multiplicatively and re-measure. SkyLight 2.0
					// captures the dome, so ambient follows — practicals (6b) +
					// sun carry the fill; AE re-adapts. If cycle 2 over-darkens
					// (crush regression), cycle 3 raises SkyLight or eases ratios.
					// (Cycle 3 did exactly that — see the CYCLE-3 note below.)
					// CYCLE-3 (2026-12-31): x0.25 still left a "bright blue
					// gradient" sky (v7 shot 00005 vision: 40% frame clean
					// daytime-blue while the district side crushed to a
					// 51.7% void — AE kept chasing the sky). Deepen to a true
					// night dome so the meter reads the DISTRICT, not the sky.
					Sky->RayleighScatteringScale *= 0.10f;
					Sky->MieScatteringScale *= 0.10f;
					Sky->MultiScatteringFactor *= 0.20f;
					Sky->RegisterComponent();
					Sky->AttachToComponent(Holder->GetRootComponent(), FAttachmentTransformRules::KeepRelativeTransform);
					++Fixed;
					UE_LOG(LogCommanderLevelFix, Log, TEXT("Sky atmosphere dome added"));
				}
			}
		}
		if (!FindByName(World, TEXT("CommanderSkyLight")))
		{
			FActorSpawnParameters Params;
			Params.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
			Params.Name = TEXT("CommanderSkyLight");
			ASkyLight* SkyLight = World.SpawnActor<ASkyLight>(
				ASkyLight::StaticClass(), FVector::ZeroVector, FRotator::ZeroRotator, Params);
			if (SkyLight)
			{
				if (USkyLightComponent* LC = SkyLight->GetLightComponent())
				{
					LC->SetMobility(EComponentMobility::Movable);
					LC->SetRealTimeCapture(true);
					// Round-008 evidence: skylight at full default doubled the ambient
					// on already-blown walls. Half-strength fill keeps the sky tint
					// without washing the arena out.
					// ROUND-041 EBERT REBALANCE (3.45/7 FAIL): Ebert's pixel analysis
					// measured 50-64% crushed-black pixels (<40 luma) AND up to 27.2%
					// blown (>=200) in the SAME frames — one harsh sun, ambient too weak
					// to lift shadows. The old 0.55 fill was tuned against WHITE graybox
					// walls; the district now carries DARK textured surfaces (asphalt/
					// brick), so ambient can rise without re-blowing. Target (Ebert):
					// no frame >25% crushed AND >15% blown. 1.2 lifts the shadow floor.
					// ROUND-041b EBERT RE-SCORE (3.575, +0.125): SkyLight 1.2 was
					// UNDER-TUNED for shadow-dominated framings — aggregate crushed stayed
					// flat (24.5->24.6%), shot_01 54.1% / shot_04 63.8% still voids, and
					// shot_07 REGRESSED into dual-clip (28.3 crushed + 18.9 blown). Ebert:
					// "raise shadow floor further (SkyLight ~2.0-2.5) ... paired with
					// practical lights." -> 2.0 global lift HERE + practicals below carry
					// the localized shadow fill (so ambient alone doesn't re-blow the
					// lit frames). Iterate from Ebert's re-measure.
					// CYCLE-3 (2026-12-31): 2.0 -> 2.8. The night dome (scattering
					// x0.10) DARKENS the real-time capture, so the effective ambient
					// would fall below the r041 target; 2.8 restores the shadow floor
					// against the darker dome. Paired with sun 0.38x — ratio
					// compression, not a flat lift.
					LC->SetIntensity(2.8f);
				}
				++Fixed;
				UE_LOG(LogCommanderLevelFix, Log, TEXT("Sky light added (real-time capture)"));
			}
		}
		// ------------------------------------------------------------------
		// 6b. PRACTICAL LIGHTS — Ebert round-041 re-score fix #2.
		//
		// Ebert: "shadow-floor completion with PRACTICALS not just higher sky
		// value — r41 proved SkyLight alone under-fixes shadow-dominated
		// framings." Target: zero frames >25% crushed, shot_07 dual-clip gone.
		// These warm point lights carry localized shadow fill AND read as
		// Plymouth harbor/street atmosphere (fix #4 identity: harbor floods +
		// streetlamps). 3 streetlamps (mid-height ring) + 2 harbor floods (high,
		// +Y waterfront). Intensity/radius are a first pass — iterate from
		// Ebert's re-measure, exactly like the sun/skylight numbers.
		// ------------------------------------------------------------------
		{
			struct FPractical { FVector Loc; float Radius; float Intensity; FLinearColor Color; const TCHAR* Tag; bool IsFlood; };
			const FPractical Practicals[] = {
				// streetlamps — warm amber, mid-height, ring around the play space
				// CYCLE-3 (2026-12-31): v7 night frame 00005 vision — the dark
				// side was an information-free void with NO glowing sources.
				// Intensity ~x1.8 + radius ~x1.2 widens the pool (coverage ~x2.2,
				// peak only ~x1.2) so the shadow floor lifts WITHOUT re-blowing
				// the ground under the lamp. Ebert r041: "practicals not just
				// higher sky value" — this is that iteration, from v7 pixels.
				{ FVector( 1300.0f,   750.0f,  300.0f),  900.0f, 32.0f, FLinearColor(1.00f, 0.72f, 0.42f), TEXT("CommanderStreetlampE"), false },
				{ FVector(-1300.0f,   750.0f,  300.0f),  900.0f, 32.0f, FLinearColor(1.00f, 0.72f, 0.42f), TEXT("CommanderStreetlampW"), false },
				{ FVector(    0.0f, -1400.0f,  300.0f),  900.0f, 32.0f, FLinearColor(1.00f, 0.72f, 0.42f), TEXT("CommanderStreetlampS"), false },
				// harbor floods — high + broad, warm white, +Y (waterfront) side
				{ FVector(  900.0f,  1500.0f,  620.0f), 1400.0f, 44.0f, FLinearColor(1.00f, 0.90f, 0.72f), TEXT("CommanderHarborFloodNE"), true },
				{ FVector( -900.0f,  1500.0f,  620.0f), 1400.0f, 44.0f, FLinearColor(1.00f, 0.90f, 0.72f), TEXT("CommanderHarborFloodNW"), true },
			};
			for (const FPractical& P : Practicals)
			{
				if (FindByName(World, P.Tag)) { continue; }
				FActorSpawnParameters Params;
				Params.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
				Params.Name = FName(P.Tag);
				APointLight* PL = World.SpawnActor<APointLight>(
					APointLight::StaticClass(), P.Loc, FRotator::ZeroRotator, Params);
				if (PL)
				{
					// SetAttenuationRadius lives on ULocalLightComponent (NOT the base
					// ULightComponent that GetLightComponent() returns) — C2039. Cast to
					// ULocalLightComponent; SetIntensity/SetLightColor/SetMobility are
					// inherited, SetAttenuationRadius is local-light-specific.
					if (ULocalLightComponent* PC = Cast<ULocalLightComponent>(PL->GetLightComponent()))
					{
						PC->SetMobility(EComponentMobility::Movable);
						PC->SetAttenuationRadius(P.Radius);
						PC->SetIntensity(P.Intensity);
						PC->SetLightColor(P.Color);
					}
					++Fixed;
					UE_LOG(LogCommanderLevelFix, Log, TEXT("Practical light added: %s"), P.Tag);
				}
			}
		}
		// 6c. PRACTICAL FIXTURES — round-044 exposure leg (Dec 23).
		//
		// Ebert r043 audit (verified PIL pass, 8 shots): worst crushed 48.5%
		// (shot_01), worst blown 26.2% (shot_03); the 5 practicals above had
		// NO fixture geometry, so in 4/6 ground frames they read as nothing —
		// an invisible light pool is not a lamp. Add a pole/mast + head at
		// every practical position, material grabbed from the cover template
		// (dark hardware; the light pool sells it). NoCollision, Movable,
		// idempotent by FName like the lights. Intensities UNTOUCHED this
		// leg — geometry first, measure, then any intensity move.
		{
			// Local mirror of the FPractical table above (that scope closed at
			// the loop's brace) — Tag + Loc + IsFlood only; keep in sync.
			struct FFixture { FVector Loc; const TCHAR* Tag; bool IsFlood; };
			const FFixture Fixtures[] = {
				{ FVector( 1300.0f,   750.0f,  300.0f), TEXT("CommanderStreetlampE"), false },
				{ FVector(-1300.0f,   750.0f,  300.0f), TEXT("CommanderStreetlampW"), false },
				{ FVector(    0.0f, -1400.0f,  300.0f), TEXT("CommanderStreetlampS"), false },
				{ FVector(  900.0f,  1500.0f,  620.0f), TEXT("CommanderHarborFloodNE"), true },
				{ FVector( -900.0f,  1500.0f,  620.0f), TEXT("CommanderHarborFloodNW"), true },
			};
			UMaterialInterface* FixtureMaterial = GrabMapMaterial(World, CoverTemplateName);
			UStaticMesh* FixtureCube = CubeMesh ? CubeMesh.Get()
				: LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cube.Cube"));
			UStaticMesh* FixtureCylinder = CylinderMesh ? CylinderMesh.Get()
				: LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cylinder.Cylinder"));
			for (const FFixture& P : Fixtures)
			{
				const FString FixtureBase = FString(P.Tag) + TEXT("_Fixture");
				if (FindByName(World, *(FixtureBase + TEXT("_Pole"))))
				{
					continue;
				}
				const float PoleTopZ = P.Loc.Z;
				const float PoleScale = P.IsFlood ? 0.15f : 0.12f;
				const float PoleHalf = PoleTopZ * 0.5f;
				const FVector PoleLoc(P.Loc.X, P.Loc.Y, PoleHalf);
				const FVector HeadScale(P.IsFlood ? 0.80f : 0.45f,
					P.IsFlood ? 0.80f : 0.45f, P.IsFlood ? 0.40f : 0.30f);
				const FVector HeadLoc(P.Loc.X, P.Loc.Y, PoleTopZ + HeadScale.Z * 50.0f);
				auto SpawnPart = [&](const TCHAR* Suffix, const FVector& Loc,
					const FVector& Scale, UStaticMesh* Mesh)
				{
					FActorSpawnParameters Params;
					Params.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
					Params.Name = FName(*(FixtureBase + Suffix));
					AStaticMeshActor* Part = World.SpawnActor<AStaticMeshActor>(
						AStaticMeshActor::StaticClass(), Loc, FRotator::ZeroRotator, Params);
					if (Part)
					{
						if (UStaticMeshComponent* M = Part->GetStaticMeshComponent())
						{
							if (Mesh) { M->SetStaticMesh(Mesh); }
							M->SetRelativeScale3D(Scale);
							if (FixtureMaterial) { M->SetMaterial(0, FixtureMaterial); }
							M->SetCollisionEnabled(ECollisionEnabled::NoCollision);
							M->SetMobility(EComponentMobility::Movable);
						}
						++Fixed;
						UE_LOG(LogCommanderLevelFix, Log, TEXT("Practical fixture part added: %s%s"), P.Tag, Suffix);
					}
				};
				if (FixtureCylinder)
				{
					SpawnPart(TEXT("_Pole"), PoleLoc, FVector(PoleScale, PoleScale, PoleTopZ / 100.0f), FixtureCylinder);
				}
				if (FixtureCube)
				{
					SpawnPart(TEXT("_Head"), HeadLoc, HeadScale, FixtureCube);
				}
			}
		}
		// ------------------------------------------------------------------
		// 6d. EXPOSURE VOLUME — round-044 gate closure, night mission 2026-12-31.
		//
		// Measured baseline (v5_shots, Rec.709 luma, Tools/python/night_pixel_metrics.py):
		// 2/8 frames >25% crushed (worst 59.5%), 4/8 >15% blown (worst 44.8%).
		// Region split (night_region_analysis.py): blowouts are GROUND-dominated
		// (bottom band to 62%), crush frames are uniformly dark across ALL bands
		// including sky-adjacent geometry — the signature of FIXED exposure:
		// DefaultEngine.ini carries r.DefaultFeature.AutoExposure=False, so no
		// framing adapts. Sunlit ground clips, shadow-side wedges crush, and the
		// SAME rig produces both failures depending on where the camera faces.
		// Ebert r041 doctrine: "raise shadow floor ... paired with practical
		// lights" — the practicals + fixtures landed in 6b/6c; this is the
		// adaptive half of that prescription.
		//
		// Unbound histogram AE at engine-proven metering (Scene.cpp defaults:
		// Low 10 / High 90, Min 0.03 / Max 8.0, SpeedUp 3 / SpeedDown 1,
		// Calibration 18) — ENABLE first, tune from the next round's pixel
		// re-measure, the same iterate-from-evidence loop as the sun/skylight
		// numbers. The ini default stays False (performance-first stance,
		// editor untouched); this volume overrides at runtime only.
		// Brush collision OFF: an invisible volume must never become the next
		// pin pocket (round-045 scar). Idempotent by FName like every other
		// spawn here. Field names + override flags verified against the 5.8
		// headers on Main (Scene.h: AutoExposureMethod/LowPercent/HighPercent/
		// MinBrightness/MaxBrightness/SpeedUp/SpeedDown + bOverride_* pair).
		// ------------------------------------------------------------------
		if (!FindByName(World, TEXT("CommanderExposureVolume")))
		{
			FActorSpawnParameters Params;
			Params.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
			Params.Name = TEXT("CommanderExposureVolume");
			APostProcessVolume* PPV = World.SpawnActor<APostProcessVolume>(
				APostProcessVolume::StaticClass(), FVector::ZeroVector, FRotator::ZeroRotator, Params);
			if (PPV)
			{
				PPV->bUnbound = true;
				PPV->bEnabled = true;
				PPV->Priority = 0.0f;
				PPV->BlendWeight = 1.0f;
				if (UBrushComponent* Brush = PPV->FindComponentByClass<UBrushComponent>())
				{
					Brush->SetCollisionEnabled(ECollisionEnabled::NoCollision);
				}
				FPostProcessSettings& S = PPV->Settings;
				S.bOverride_AutoExposureMethod = true;
				S.AutoExposureMethod = AEM_Histogram;
				S.bOverride_AutoExposureLowPercent = true;
				S.AutoExposureLowPercent = 10.0f;
				S.bOverride_AutoExposureHighPercent = true;
				S.AutoExposureHighPercent = 90.0f;
				S.bOverride_AutoExposureMinBrightness = true;
				S.AutoExposureMinBrightness = 0.03f;
				S.bOverride_AutoExposureMaxBrightness = true;
				S.AutoExposureMaxBrightness = 8.0f;
				S.bOverride_AutoExposureSpeedUp = true;
				S.AutoExposureSpeedUp = 3.0f;
				S.bOverride_AutoExposureSpeedDown = true;
				// CYCLE-2 (2026-12-31): was 1.0 (engine default). v6_ae measurement:
				// shot 00006 caught mid-DESCENT — AE darkened wall-facing frames
				// 35% crushed because SpeedDown 1.0 f-stop/s cannot converge inside
				// the bot's 4s shot cadence after bright sun-facing framings.
				// Match SpeedUp so every shot lands on converged exposure.
				S.AutoExposureSpeedDown = 3.0f;
				++Fixed;
				UE_LOG(LogCommanderLevelFix, Log, TEXT("Exposure volume added (histogram AE, engine-default metering)"));
			}
		}
		if (!FindByName(World, TEXT("CommanderHeightFog")))
		{
			FActorSpawnParameters Params;
			Params.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
			Params.Name = TEXT("CommanderHeightFog");
			AExponentialHeightFog* Fog = World.SpawnActor<AExponentialHeightFog>(
				AExponentialHeightFog::StaticClass(), FVector(0.0f, 0.0f, 200.0f), FRotator::ZeroRotator, Params);
			if (Fog)
			{
				if (UExponentialHeightFogComponent* FC = Fog->FindComponentByClass<UExponentialHeightFogComponent>())
				{
					FC->SetMobility(EComponentMobility::Movable);
					// Subtle depth cue only - thin fog, cool inscattering, bounded opacity.
					// Round-008: 0.25 max opacity hazed the whole wall; 0.15 keeps the
					// depth read without the milk.
					FC->SetFogDensity(0.012f);
					FC->SetFogHeightFalloff(0.16f);
					FC->SetFogMaxOpacity(0.15f);
					FC->SetFogInscatteringColor(FLinearColor(0.45f, 0.52f, 0.62f));
				}
				++Fixed;
				UE_LOG(LogCommanderLevelFix, Log, TEXT("Exponential height fog added"));
			}
		}

		// ------------------------------------------------------------------
		// 7. Tame the frozen map's key light.
		//
		// Rounds 006-008: the white BasicShapes blow out under the map's own
		// directional light even before the new sky ambient. Scale every
		// directional light down 30% and LOG the numbers so the next round
		// re-tunes from evidence instead of guesswork. Auto-exposure rebalances
		// the midtones; what we buy back is highlight detail.
		// ------------------------------------------------------------------
		for (TActorIterator<ADirectionalLight> It(&World); It; ++It)
		{
			ADirectionalLight* Dir = *It;
			if (Dir == nullptr)
			{
				continue;
			}
			const FString DirName = Dir->GetName();
			if (DirName.EndsWith(TEXT("_CmdrDimmed")))
			{
				continue;  // already scaled in a previous ApplyFixes pass - never double-dim
			}
			if (UDirectionalLightComponent* DC = Dir->FindComponentByClass<UDirectionalLightComponent>())
			{
				const float Old = DC->Intensity;
				// ROUND-041 EBERT REBALANCE: 0.7x left the sun at 7.0 blowing 27.2%
				// of shot_07's pixels (>=200 luma). Cut to 0.5x (10->5) to pull the
				// highlight ceiling under Ebert's 15% target while the raised skylight
				// (1.2) lifts the crushed-shadow floor — balance, not flat.
				// CYCLE-3 (2026-12-31): 0.5x STILL missed — v7 night+AE measured
				// blow>15% on 5/8 frames (worst 35.8), all sunlit-face dominated.
				// The district's sunlit:shadow ratio (~4x) exceeds the 40-200
				// luma window; AE cannot fix a ratio. Compress at the source:
				// 0.38x (10 -> 3.8, -0.4 stops) paired with the practical/skylight
				// lift below (+~0.5 stops on the shadow side) — the balanced
				// move, every number traceable to the v5/v6/v7 A/B rows.
				DC->SetIntensity(Old * 0.38f);
				Dir->Rename(*FString::Printf(TEXT("%s_CmdrDimmed"), *DirName), nullptr, REN_DontCreateRedirectors);
				++Fixed;
				UE_LOG(LogCommanderLevelFix, Log,
					TEXT("Directional light %s intensity %.2f -> %.2f"),
					*DirName, Old, DC->Intensity);
			}
		}
	}

	UE_LOG(LogCommanderLevelFix, Log, TEXT("Level fixes applied: %d changes"), Fixed);
}
