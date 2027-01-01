using System;
using System.Collections.Generic;
using System.Reflection;
using System.Reflection.Emit;
using HarmonyLib;
using RimWorld;
using Verse;

namespace Lilly.Clothes.Patches;

[HarmonyPatch]
internal static class DynamicPawnRenderNodeSetupApparelOverheadPatch
{
    private static readonly FieldInfo OverheadField =
        AccessTools.Field(typeof(ApparelLayerDefOf), nameof(ApparelLayerDefOf.Overhead));

    private static readonly FieldInfo EyeCoverField =
        AccessTools.Field(typeof(ApparelLayerDefOf), nameof(ApparelLayerDefOf.EyeCover));

    private static readonly MethodInfo IsHeadLayerMethod =
        AccessTools.Method(typeof(DynamicPawnRenderNodeSetupApparelOverheadPatch), nameof(IsHeadLayer));

    private static MethodBase TargetMethod()
    {
        MethodInfo processApparel = AccessTools.Method(
            typeof(DynamicPawnRenderNodeSetup_Apparel),
            "ProcessApparel");
        return processApparel != null
            ? AccessTools.EnumeratorMoveNext(processApparel)
            : null;
    }

    internal static bool IsHeadLayer(ApparelLayerDef layer)
    {
        if (layer == null)
            return false;

        return layer == ApparelLayerDefOf.Overhead
            || layer == ApparelLayerDefOf.EyeCover
            || IsCustomHeadLayerName(layer.defName);
    }

    // Custom layers whose defName ends with Overhead/EyeCover (e.g. LillyClothes_Layer_Overhead)
    // must be treated exactly like the vanilla Overhead/EyeCover layers: the game attaches
    // those apparel render nodes to the head node instead of the body node. The vanilla
    // check is a hard-coded reference comparison against ApparelLayerDefOf.Overhead/EyeCover,
    // so it never matches a custom layer; the transpiler below widens that check.
    internal static bool IsCustomHeadLayerName(string defName)
    {
        return !string.IsNullOrEmpty(defName)
            && (defName.EndsWith("Overhead", StringComparison.Ordinal)
                || defName.EndsWith("EyeCover", StringComparison.Ordinal));
    }

    private static IEnumerable<CodeInstruction> Transpiler(IEnumerable<CodeInstruction> instructions)
    {
        var codes = new List<CodeInstruction>(instructions);
        bool patched = false;

        // Vanilla pattern (RimWorld 1.7, DynamicPawnRenderNodeSetup_Apparel.ProcessApparel):
        //   bool isHead = lastLayer == ApparelLayerDefOf.Overhead
        //              || lastLayer == ApparelLayerDefOf.EyeCover;
        // IL shape:
        //   ldloc(.s)  lastLayer
        //   ldsfld     ApparelLayerDefOf.Overhead
        //   beq(.s)    <labelTrue>
        //   ldloc(.s)  lastLayer
        //   ldsfld     ApparelLayerDefOf.EyeCover
        //   ceq
        //   br(.s)     <labelStore>
        //   ldc.i4.1            (<labelTrue>)
        //   stloc(.s)  isHead   (<labelStore>)
        // Some builds emit the equivalent without the beq shortcut:
        //   ldloc lastLayer / ldsfld Overhead / ceq / brtrue.s <labelTrue>
        //   ldloc lastLayer / ldsfld EyeCover / ceq / br.s <labelStore>
        //   ldc.i4.1 (<labelTrue>) / stloc.s isHead (<labelStore>)
        // Both shapes are handled by replacing the whole comparison block with a
        // single call to IsHeadLayer(lastLayer) and keeping the stloc untouched.
        // Branch targets inside the removed block are dead once replaced; labels
        // attached to instructions outside the block are preserved because we only
        // splice instructions in place.
        for (int i = 0; i + 8 < codes.Count; i++)
        {
            if (!IsLdloc(codes[i].opcode) || !codes[i + 1].LoadsField(OverheadField))
                continue;

            if (IsBeq(codes[i + 2].opcode)
                && IsLdloc(codes[i + 3].opcode)
                && codes[i + 4].LoadsField(EyeCoverField)
                && codes[i + 5].opcode == OpCodes.Ceq
                && IsBr(codes[i + 6].opcode)
                && codes[i + 7].opcode == OpCodes.Ldc_I4_1
                && IsStloc(codes[i + 8].opcode))
            {
                codes.RemoveRange(i + 1, 7);
                codes.Insert(i + 1, new CodeInstruction(OpCodes.Call, IsHeadLayerMethod));
                patched = true;
                break;
            }

            if (codes[i + 2].opcode == OpCodes.Ceq
                && IsBrTrue(codes[i + 3].opcode)
                && IsLdloc(codes[i + 4].opcode)
                && codes[i + 5].LoadsField(EyeCoverField)
                && codes[i + 6].opcode == OpCodes.Ceq
                && IsBr(codes[i + 7].opcode)
                && codes[i + 8].opcode == OpCodes.Ldc_I4_1
                && i + 9 < codes.Count
                && IsStloc(codes[i + 9].opcode))
            {
                codes.RemoveRange(i + 1, 8);
                codes.Insert(i + 1, new CodeInstruction(OpCodes.Call, IsHeadLayerMethod));
                patched = true;
                break;
            }
        }

        if (!patched)
        {
            // Last resort: widen each vanilla comparison in place instead of replacing
            // the block. lastLayer == Overhead  ->  IsHeadLayer(lastLayer) style calls
            // would change stack shape, so this fallback only rewrites the field loads
            // to a null-safe no-op is NOT safe. Instead, log loudly so the failure is
            // visible in Player.log instead of silently drawing on the torso.
            Log.Warning("[Lilly-Clothes] DynamicPawnRenderNodeSetup_Apparel.ProcessApparel 헤드 레이어 패치 패턴을 찾지 못했습니다. 커스텀 Overhead 레이어가 몸통에 그려질 수 있습니다. 게임 버전을 확인하세요.");
        }

        return codes;
    }

    private static bool IsLdloc(OpCode op) =>
        op == OpCodes.Ldloc || op == OpCodes.Ldloc_S
        || op == OpCodes.Ldloc_0 || op == OpCodes.Ldloc_1
        || op == OpCodes.Ldloc_2 || op == OpCodes.Ldloc_3;

    private static bool IsStloc(OpCode op) =>
        op == OpCodes.Stloc || op == OpCodes.Stloc_S
        || op == OpCodes.Stloc_0 || op == OpCodes.Stloc_1
        || op == OpCodes.Stloc_2 || op == OpCodes.Stloc_3;

    private static bool IsBeq(OpCode op) =>
        op == OpCodes.Beq || op == OpCodes.Beq_S;

    private static bool IsBr(OpCode op) =>
        op == OpCodes.Br || op == OpCodes.Br_S;

    private static bool IsBrTrue(OpCode op) =>
        op == OpCodes.Brtrue || op == OpCodes.Brtrue_S;
}
