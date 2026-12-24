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
        LillyClothesSettings settings = LillyClothesMod.Settings;
        if (!__result || settings == null || !settings.HideBaseBodyWhenWearingLillyClothes)
        {
            return;
        }

        Pawn pawn = parms.pawn;
        if (pawn?.apparel == null)
        {
            return;
        }

        bool applyToAllMods = settings.HideBaseBodyForAllApparel;
        var wornApparel = pawn.apparel.WornApparel;
        for (int i = 0; i < wornApparel.Count; i++)
        {
            ThingDef apparelDef = wornApparel[i]?.def;
            if (apparelDef?.apparel?.layers == null)
            {
                continue;
            }

            if (!applyToAllMods &&
                (apparelDef.modContentPack == null ||
                 !string.Equals(apparelDef.modContentPack.PackageId, LillyClothesMod.PackageId, StringComparison.OrdinalIgnoreCase)))
            {
                continue;
            }

            var layers = apparelDef.apparel.layers;
            for (int layerIndex = 0; layerIndex < layers.Count; layerIndex++)
            {
                ApparelLayerDef layer = layers[layerIndex];
                if (layer != ApparelLayerDefOf.Overhead && layer != ApparelLayerDefOf.EyeCover)
                {
                    __result = false;
                    return;
                }
            }
        }
    }
}
