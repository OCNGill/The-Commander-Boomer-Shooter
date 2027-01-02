// CommanderLevelFixLibrary.h — editor-time asset repair via C++.
//
// WHY THIS EXISTS: UE 5.8 headless Python cannot connect expression-to-
// expression (connect_material_expressions returns False for every name
// combo — proven in stage2_fixup2.log / DISTRICT_FIX_SPEC_GUI_LANE.md).
// The district ground reads flat because the UV inputs of the
// BaseColor-feeding TextureSamples are unconnected/degenerate. This library
// does the wiring in C++ where FExpressionInput members are directly
// assignable — no validation layer, no headless refusal.
//
// DESIGN: the Python driver supplies everything Python CAN do headless
// (proven mel calls): it enumerates the material's expressions, finds the
// target samples, discovers the samples' UV input NAME, and passes the
// objects here. C++ only wires. Chain nodes (UVFix_*) are created here when
// the driver passes null, outer'd on the first sample's outer so they
// serialize with the graph.
//
// RUNTIME-MODULE DOCTRINE PRESERVED: compiles for runtime targets; only
// invoked from editor commandlets (-run=pythonscript); dead weight in a
// packaged build.

#pragma once

#include "CoreMinimal.h"
#include "Kismet/BlueprintFunctionLibrary.h"
#include "CommanderLevelFixLibrary.generated.h"

class UMaterialExpression;
class UMaterialExpressionTextureCoordinate;
class UMaterialExpressionMultiply;
class UMaterialExpressionConstant2Vector;
class UMaterialExpressionWorldPosition;
class UMaterialExpressionComponentMask;

UCLASS()
class UCommanderLevelFixLibrary : public UBlueprintFunctionLibrary
{
    GENERATED_BODY()

public:
    /**
     * Wires TextureCoordinate -> Constant2Vector(TileScale) -> Multiply ->
     * the named UV input of each passed texture-sample expression.
     *
     * Expressions: the sample objects (from mel.get_material_expressions).
     * UVInputName: the samples' UV input property name, discovered Python-
     * side via mel.get_inputs_for_material_expression (falls back to trying
     * "UV" then "UVs" if empty).
     * TexCoord/Multiply/Constant: existing chain nodes to reuse, or null to
     * create (named UVFix_TexCoord / UVFix_Multiply / UVFix_Const, outer'd
     * on the first expression's outer).
     *
     * Returns a diagnostic string (evidence), not a bool — the driver
     * records exactly what happened per sample.
     */
    UFUNCTION(BlueprintCallable, Category = "Commander|LevelFix")
    static FString WireUVsIntoExpressions(const TArray<UMaterialExpression*>& Expressions,
                                          const FString& UVInputName,
                                          float TileScale,
                                          UMaterialExpressionTextureCoordinate* TexCoord = nullptr,
                                          UMaterialExpressionMultiply* Multiply = nullptr,
                                          UMaterialExpressionConstant2Vector* Constant = nullptr);

    /**
     * World-position-aligned UV tiling — bypasses mesh UV channels entirely.
     * Chain: WorldPosition -> ComponentMask(R,G) -> Multiply(Const2Vector(Scale))
     * -> wired into each passed expression's UV input (same member discovery
     * as WireUVsIntoExpressions). Use when the mesh UV0 is missing or
     * degenerate (district-floor flat-read lane: Cube_PlyFloor on M_MAT_road).
     * Scale = UV units per uu (e.g. 0.016 = 64 tiles per 4000uu span).
     */
    UFUNCTION(BlueprintCallable, Category = "Commander|LevelFix")
    static FString WireWorldAlignedUVs(const TArray<UMaterialExpression*>& Expressions,
                                       const FString& UVInputName,
                                       float Scale,
                                       UMaterialExpressionWorldPosition* WorldPosition = nullptr,
                                       UMaterialExpressionComponentMask* Mask = nullptr,
                                       UMaterialExpressionMultiply* Multiply = nullptr,
                                       UMaterialExpressionConstant2Vector* Constant = nullptr);

    /** Read-only evidence: current wiring state of each expression's UV input. */
    UFUNCTION(BlueprintCallable, Category = "Commander|LevelFix")
    static FString DescribeUVsOfExpressions(const TArray<UMaterialExpression*>& Expressions,
                                            const FString& UVInputName);
};
