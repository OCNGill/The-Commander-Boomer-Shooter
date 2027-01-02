// CommanderLevelFixLibrary.cpp — see header for the why.
//
// API notes (all verified against the 5.8 headers on Main after the first
// compile round): UStruct::FindPropertyByName(FName) is the property lookup
// (Class.h); FExpressionInput is NOT a reflected USTRUCT so no StaticStruct
// comparison — the UV member is located by name on the sample's class chain;
// UMaterialExpressionConstant2Vector::R is a plain float (MaterialExpression
// Constant2Vector.h), expanded to (R,R) by the node itself.
//
// Wiring is plain struct assignment (Expression + OutputIndex) — the same
// thing the engine's own editor code does and the headless Python binding
// refuses to do. If the member is not found the diagnostic names the
// sample's class so the driver can re-discover and retry — evidence-driven
// iteration instead of compile-time guessing.

#include "CommanderLevelFixLibrary.h"

#include "Materials/Material.h"
#include "Materials/MaterialExpression.h"
#include "Materials/MaterialExpressionTextureCoordinate.h"
#include "Materials/MaterialExpressionMultiply.h"
#include "Materials/MaterialExpressionConstant2Vector.h"
#include "Materials/MaterialExpressionWorldPosition.h"
#include "Materials/MaterialExpressionComponentMask.h"
#include "UObject/UnrealType.h"
#include "UObject/UObjectGlobals.h"  // StaticObjectId — C3861-unreachable in this module (kept for the record)
#include "UObject/UObjectIterator.h" // TObjectIterator — the proven memory-wide lookup (Psalm 139 lane)

namespace
{
    /** Registers an expression in the material's ExpressionCollection
     *  (idempotent). NewObject+outer=material serializes the node as a
     *  subobject, but it stays INVISIBLE to MaterialEditingLibrary and the
     *  graph model — and therefore to the cook's graph traversal — until it
     *  sits in the collection. This was the root cause of the world-UV lane
     *  reading 'wired' in memory (raw FExpressionInput pointers persist) while
     *  every package round cooked a degenerate graph: the fleece test, round
     *  045. FMaterialExpressionCollection::AddExpression — MaterialExpression
     *  .h:129, ENGINE_API; UMaterial::GetExpressionCollection — Material.h
     *  :1485. */
    void RegisterInCollection(UMaterial* Mat, UMaterialExpression* Node)
    {
        if (!Mat || !Node) return;
        // NOTE: the member is a plain UPROPERTY (Material.h:416) and compiles
        // for BOTH targets. GetExpressionCollection() is #if WITH_EDITOR-only
        // (Material.h:1483) and C2039s the GAME target that BuildCookRun -build
        // compiles — the round-045 clean-cook failure. Use the member.
        FMaterialExpressionCollection& Coll = Mat->ExpressionCollection;
        for (UMaterialExpression* E : Coll.Expressions)
        {
            if (E == Node) return; // already registered — idempotent
        }
        Coll.AddExpression(Node);
    }

    /** Locates the FExpressionInput member by name (class hierarchy walk). */
    FExpressionInput* FindNamedInput(UMaterialExpression* Expr, const FString& Preferred)
    {
        if (!Expr) return nullptr;
        TArray<FString> Candidates;
        if (!Preferred.IsEmpty()) Candidates.Add(Preferred);
        // Header-verified (MaterialExpressionTextureSample.h:35, UE 5.8):
        // the texture sample's UV input member is `Coordinates`, NOT `UV`/`UVs`.
        Candidates.Add(TEXT("Coordinates"));
        Candidates.Add(TEXT("UV"));
        Candidates.Add(TEXT("UVs"));
        UClass* C = Expr->GetClass();
        while (C)
        {
            for (const FString& Cand : Candidates)
            {
                FProperty* P = C->FindPropertyByName(FName(*Cand));
                if (!P) continue;
                FStructProperty* SP = CastField<FStructProperty>(P);
                if (SP)
                {
                    return SP->ContainerPtrToValuePtr<FExpressionInput>(Expr);
                }
            }
            C = C->GetSuperClass();
        }
        return nullptr;
    }

    FString DescribeOne(UMaterialExpression* Expr, const FString& UVInputName)
    {
        if (!Expr) return FString(TEXT("expr:NULL"));
        const FString Name = Expr->GetFName().ToString();
        FExpressionInput* In = FindNamedInput(Expr, UVInputName);
        if (!In)
        {
            return FString::Printf(TEXT("%s: INPUT-NOT-FOUND (class %s, tried '%s')"),
                                   *Name, *Expr->GetClass()->GetName(), *UVInputName);
        }
        if (!In->Expression)
        {
            return FString::Printf(TEXT("%s: %s UNCONNECTED"), *Name, *UVInputName);
        }
        return FString::Printf(TEXT("%s: %s <- %s.%d"),
                               *Name, *UVInputName,
                               *In->Expression->GetFName().ToString(), In->OutputIndex);
    }
}

FString UCommanderLevelFixLibrary::DescribeUVsOfExpressions(
    const TArray<UMaterialExpression*>& Expressions, const FString& UVInputName)
{
    FString Out;
    for (UMaterialExpression* E : Expressions)
    {
        Out += DescribeOne(E, UVInputName);
        Out += TEXT("\n");
    }
    return Out;
}

FString UCommanderLevelFixLibrary::WireUVsIntoExpressions(
    const TArray<UMaterialExpression*>& Expressions,
    const FString& UVInputName,
    float TileScale,
    UMaterialExpressionTextureCoordinate* TexCoord,
    UMaterialExpressionMultiply* Multiply,
    UMaterialExpressionConstant2Vector* Constant)
{
    FString Diag;
    if (Expressions.Num() == 0)
    {
        return TEXT("ERROR: empty expression list");
    }
    UObject* Outer = Expressions[0]->GetOuter();
    if (!Outer)
    {
        return TEXT("ERROR: expressions have no outer — new nodes would not serialize");
    }

    // Reuse-or-create the shared chain, outer'd with the samples.
    if (!TexCoord)
    {
        TexCoord = NewObject<UMaterialExpressionTextureCoordinate>(Outer);
        if (TexCoord) TexCoord->Rename(TEXT("UVFix_TexCoord"), Outer);
    }
    if (!Constant)
    {
        Constant = NewObject<UMaterialExpressionConstant2Vector>(Outer);
        if (Constant) Constant->Rename(TEXT("UVFix_Const"), Outer);
    }
    if (!Multiply)
    {
        Multiply = NewObject<UMaterialExpressionMultiply>(Outer);
        if (Multiply) Multiply->Rename(TEXT("UVFix_Multiply"), Outer);
    }
    if (!TexCoord || !Constant || !Multiply)
    {
        return TEXT("ERROR: chain node creation failed");
    }

    // Register the chain in the material's expression collection so the graph
    // model AND the cook see it (round-045 root cause: unregistered nodes cook
    // to nothing no matter what the raw pointers say).
    UMaterial* Mat = Cast<UMaterial>(Outer);
    RegisterInCollection(Mat, TexCoord);
    RegisterInCollection(Mat, Constant);
    RegisterInCollection(Mat, Multiply);
    Diag += FString::Printf(TEXT("collection: registered chain in %s (%d nodes)\n"),
                            *Mat->GetName(), Mat->ExpressionCollection.Expressions.Num());

    Constant->R = TileScale;   // plain float (header-verified): expands to (R,R)
    Multiply->A.Expression = TexCoord;
    Multiply->A.OutputIndex = 0;
    Multiply->B.Expression = Constant;
    Multiply->B.OutputIndex = 0;

    Diag += FString::Printf(
        TEXT("chain: %s.0 -> %s.A | %s.R(%.1f) -> %s.B | %s.0 -> samples.%s\n"),
        *TexCoord->GetFName().ToString(), *Multiply->GetFName().ToString(),
        *Constant->GetFName().ToString(), TileScale,
        *Multiply->GetFName().ToString(), *Multiply->GetFName().ToString(),
        *UVInputName);

    for (UMaterialExpression* E : Expressions)
    {
        const FString Before = DescribeOne(E, UVInputName);
        if (E)
        {
            FExpressionInput* In = FindNamedInput(E, UVInputName);
            if (In)
            {
                In->Expression = Multiply;
                In->OutputIndex = 0;
                Diag += FString::Printf(TEXT("%s: WIRED -> %s.0 (was: %s)\n"),
                                        *E->GetFName().ToString(),
                                        *Multiply->GetFName().ToString(), *Before);
                continue;
            }
        }
        Diag += Before + TEXT("\n");
    }
    return Diag;
}

FString UCommanderLevelFixLibrary::WireWorldAlignedUVs(
    const TArray<UMaterialExpression*>& Expressions,
    const FString& UVInputName,
    float Scale,
    UMaterialExpressionWorldPosition* WorldPosition,
    UMaterialExpressionComponentMask* Mask,
    UMaterialExpressionMultiply* Multiply,
    UMaterialExpressionConstant2Vector* Constant)
{
    FString Diag;
    if (Expressions.Num() == 0)
    {
        return TEXT("ERROR: empty expression list");
    }
    UObject* Outer = Expressions[0]->GetOuter();
    if (!Outer)
    {
        return TEXT("ERROR: expressions have no outer — new nodes would not serialize");
    }

    // Reuse-or-create the shared chain. Lookup order: driver-passed node ->
    // memory-wide TObjectIterator scan by outer+name -> create+rename. The
    // iterator makes the rename-on-top-of-existing FATAL appError (Obj.cpp:383)
    // structurally impossible: a prior-run node is ALWAYS found before we try
    // to create one under its name. (StaticObjectId: C3861-unreachable in this
    // module despite the header-verified include; Python load_asset: package-
    // scoped, does not resolve the engine's internal ':SubObject' form.)
    FName TargetPosName(TEXT("UVWorldFix_Pos"));
    FName TargetMaskName(TEXT("UVWorldFix_Mask"));
    FName TargetMulName(TEXT("UVWorldFix_Mul"));
    FName TargetConstName(TEXT("UVWorldFix_Const"));
    if (!WorldPosition)
    {
        for (TObjectIterator<UMaterialExpressionWorldPosition> It; It; ++It)
        {
            if (It->GetOuter() == Outer && It->GetFName() == TargetPosName) { WorldPosition = *It; break; }
        }
    }
    if (!WorldPosition)
    {
        WorldPosition = NewObject<UMaterialExpressionWorldPosition>(Outer);
        if (WorldPosition) WorldPosition->Rename(TEXT("UVWorldFix_Pos"), Outer);
    }
    if (!Mask)
    {
        for (TObjectIterator<UMaterialExpressionComponentMask> It; It; ++It)
        {
            if (It->GetOuter() == Outer && It->GetFName() == TargetMaskName) { Mask = *It; break; }
        }
    }
    if (!Mask)
    {
        Mask = NewObject<UMaterialExpressionComponentMask>(Outer);
        if (Mask) Mask->Rename(TEXT("UVWorldFix_Mask"), Outer);
    }
    if (!Multiply)
    {
        for (TObjectIterator<UMaterialExpressionMultiply> It; It; ++It)
        {
            if (It->GetOuter() == Outer && It->GetFName() == TargetMulName) { Multiply = *It; break; }
        }
    }
    if (!Multiply)
    {
        Multiply = NewObject<UMaterialExpressionMultiply>(Outer);
        if (Multiply) Multiply->Rename(TEXT("UVWorldFix_Mul"), Outer);
    }
    if (!Constant)
    {
        for (TObjectIterator<UMaterialExpressionConstant2Vector> It; It; ++It)
        {
            if (It->GetOuter() == Outer && It->GetFName() == TargetConstName) { Constant = *It; break; }
        }
    }
    if (!Constant)
    {
        Constant = NewObject<UMaterialExpressionConstant2Vector>(Outer);
        if (Constant) Constant->Rename(TEXT("UVWorldFix_Const"), Outer);
    }
    if (!WorldPosition || !Mask || !Multiply || !Constant)
    {
        return TEXT("ERROR: world-aligned chain node creation failed");
    }

    // Register the world chain in the material's expression collection so the
    // graph model AND the cook see it (round-045 root cause: unregistered
    // nodes cook to nothing — raw pointers persist, the collection never knew
    // them, and every package round rendered the degenerate graph).
    UMaterial* Mat = Cast<UMaterial>(Outer);
    RegisterInCollection(Mat, WorldPosition);
    RegisterInCollection(Mat, Mask);
    RegisterInCollection(Mat, Multiply);
    RegisterInCollection(Mat, Constant);
    Diag += FString::Printf(TEXT("collection: registered world chain in %s (%d nodes)\n"),
                            *Mat->GetName(), Mat->ExpressionCollection.Expressions.Num());

    // Mask keeps X+Y only (2D UV output). Bitfields are uint32 R:1/G:1/B:1/A:1
    // (header-verified: MaterialExpressionComponentMask.h lines 23-32).
    Mask->R = 1;
    Mask->G = 1;
    Mask->B = 0;
    Mask->A = 0;
    Mask->Input.Expression = WorldPosition;
    Mask->Input.OutputIndex = 0;

    Constant->R = Scale;   // plain float, expands to (Scale,Scale)

    Multiply->A.Expression = Mask;
    Multiply->A.OutputIndex = 0;
    Multiply->B.Expression = Constant;
    Multiply->B.OutputIndex = 0;

    Diag += FString::Printf(
        TEXT("chain: %s.0 -> %s(R,G).0 -> %s.A | %s.R(%.4f) -> %s.B | %s.0 -> samples.%s\n"),
        *WorldPosition->GetFName().ToString(), *Mask->GetFName().ToString(),
        *Multiply->GetFName().ToString(), *Constant->GetFName().ToString(), Scale,
        *Multiply->GetFName().ToString(), *Multiply->GetFName().ToString(), *UVInputName);

    for (UMaterialExpression* E : Expressions)
    {
        const FString Before = DescribeOne(E, UVInputName);
        if (E)
        {
            FExpressionInput* In = FindNamedInput(E, UVInputName);
            if (In)
            {
                In->Expression = Multiply;
                In->OutputIndex = 0;
                Diag += FString::Printf(TEXT("%s: WIRED -> %s.0 (was: %s)\n"),
                                        *E->GetFName().ToString(),
                                        *Multiply->GetFName().ToString(), *Before);
                continue;
            }
        }
        Diag += Before + TEXT("\n");
    }
    return Diag;
}
