using HarmonyLib;
using RimWorld;
using Verse;

namespace Lilly.Clothes.Patches;

[HarmonyPatch(typeof(StatWorker), nameof(StatWorker.GetValueUnfinalized))]
internal static class StatWorker_ApparelFactorsPatch
{
    private static void Postfix(StatRequest req, StatDef ___stat, ref float __result)
    {
        Pawn pawn = req.Pawn;
        if (pawn?.apparel == null || ___stat == null || pawn.apparel.WornApparel == null)
        {
            return;
        }

        if (__result < 0f && !___stat.applyFactorsIfNegative)
        {
            return;
        }

        foreach (Apparel apparel in pawn.apparel.WornApparel)
        {
            if (apparel?.def == null)
            {
                continue;
            }

            LillyClothesApparelStatFactorsExtension extension =
                apparel.def.GetModExtension<LillyClothesApparelStatFactorsExtension>();
            if (extension?.statFactors == null)
            {
                continue;
            }

            foreach (StatModifier modifier in extension.statFactors)
            {
                if (modifier != null && modifier.stat == ___stat)
                {
                    __result *= modifier.value;
                }
            }
        }
    }
}
