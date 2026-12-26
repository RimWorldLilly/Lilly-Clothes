using System;
using System.Collections.Generic;
using System.Linq;
using HarmonyLib;
using RimWorld;
using Verse;

namespace Lilly.Clothes.Patches;

[HarmonyPatch(typeof(Pawn_ApparelTracker), "SortWornApparelIntoDrawOrder")]
internal static class PawnApparelTrackerDrawOrderPatch
{
    [HarmonyPostfix]
    private static void Postfix(Pawn_ApparelTracker __instance)
    {
        List<Apparel> wornApparel = __instance?.WornApparel;
        if (wornApparel == null || wornApparel.Count < 2)
            return;

        List<Apparel> sorted = wornApparel.OrderBy(GetEffectiveDrawOrder).ToList();
        if (wornApparel.SequenceEqual(sorted))
            return;

        wornApparel.Clear();
        wornApparel.AddRange(sorted);
    }

    private static int GetEffectiveDrawOrder(Apparel apparel)
    {
        ApparelLayerDef lastLayer = apparel?.def?.apparel?.LastLayer;
        if (lastLayer == null)
            return 0;

        LillyClothesApparelLayerDrawOrderExtension extension =
            apparel.def.GetModExtension<LillyClothesApparelLayerDrawOrderExtension>();
        if (extension != null
            && string.Equals(extension.ApparelLayerDefName, lastLayer.defName,
                StringComparison.Ordinal))
        {
            return extension.DrawOrder;
        }

        return lastLayer.drawOrder;
    }
}
