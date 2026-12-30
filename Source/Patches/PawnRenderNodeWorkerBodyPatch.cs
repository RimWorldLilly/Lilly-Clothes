using System;
using System.Collections.Generic;
using HarmonyLib;
using RimWorld;
using Verse;

namespace Lilly.Clothes.Patches;

[HarmonyPatch(typeof(PawnRenderNodeWorker_Body), nameof(PawnRenderNodeWorker_Body.CanDrawNow))]
internal static class PawnRenderNodeWorkerBodyPatch
{
    private static void Postfix(
        PawnRenderNode node,
        PawnDrawParms parms,
        ref bool __result)
    {
        // PawnRenderNodeWorker_Apparel_Body inherits PawnRenderNodeWorker_Body and
        // calls its base CanDrawNow implementation. Do not suppress apparel nodes:
        // only the pawn's base-body render node should be hidden by this feature.
        LillyClothesSettings settings = LillyClothesMod.Settings;
        if (!__result
            || node is PawnRenderNode_Apparel
            || settings == null
            || !settings.HideBaseBodyWhenWearingLillyClothes)
        {
            return;
        }

        Pawn pawn = parms.pawn;
        if (pawn?.apparel == null)
            return;

        bool applyToAllMods = settings.HideBaseBodyForAllApparel;
        List<Apparel> wornApparel = pawn.apparel.WornApparel;
        for (int i = 0; i < wornApparel.Count; i++)
        {
            ThingDef apparelDef = wornApparel[i]?.def;
            if (apparelDef?.apparel?.layers == null)
                continue;

            if (!applyToAllMods
                && (apparelDef.modContentPack == null
                    || !string.Equals(apparelDef.modContentPack.PackageId,
                        LillyClothesMod.PackageId, StringComparison.OrdinalIgnoreCase)))
            {
                continue;
            }

            List<ApparelLayerDef> layers = apparelDef.apparel.layers;
            for (int layerIndex = 0; layerIndex < layers.Count; layerIndex++)
            {
                ApparelLayerDef layer = layers[layerIndex];
                if (layer != ApparelLayerDefOf.Overhead
                    && layer != ApparelLayerDefOf.EyeCover
                    && !string.Equals(layer?.defName,
                        "LillyClothes_Layer_Overhead", StringComparison.Ordinal))
                {
                    __result = false;
                    return;
                }
            }
        }
    }
}
