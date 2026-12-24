using System;
using HarmonyLib;
using RimWorld;
using Verse;

namespace Lilly.Clothes.Patches;

[HarmonyPatch(typeof(PawnRenderNodeWorker_Body), nameof(PawnRenderNodeWorker_Body.CanDrawNow))]
internal static class PawnRenderNodeWorkerBodyPatch
{
    private static void Postfix(PawnDrawParms parms, ref bool __result)
    {
        if (!__result || LillyClothesMod.Settings == null ||
            !LillyClothesMod.Settings.HideBaseBodyWhenWearingLillyClothes)
        {
            return;
        }

        Pawn pawn = parms.pawn;
        if (pawn?.apparel == null)
        {
            return;
        }

        var wornApparel = pawn.apparel.WornApparel;
        for (int i = 0; i < wornApparel.Count; i++)
        {
            ThingDef apparelDef = wornApparel[i]?.def;
            if (apparelDef?.modContentPack == null ||
                !string.Equals(apparelDef.modContentPack.PackageId, LillyClothesMod.PackageId, StringComparison.OrdinalIgnoreCase))
            {
                continue;
            }

            var layers = apparelDef.apparel?.layers;
            if (layers == null)
            {
                continue;
            }

            for (int layerIndex = 0; layerIndex < layers.Count; layerIndex++)
            {
                if (layers[layerIndex] != ApparelLayerDefOf.Overhead)
                {
                    __result = false;
                    return;
                }
            }
        }
    }
}
