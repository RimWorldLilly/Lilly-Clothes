using System;
using System.Collections.Generic;
using HarmonyLib;
using RimWorld;
using UnityEngine;
using Verse;

namespace Lilly.Clothes.Patches;

// Vanilla hides the Add Bill button once a BillStack reaches 15 entries.
// Bulk registration can legitimately create more than 15 apparel Bills, so keep
// that button available on Lilly-Clothes benches only.
[HarmonyPatch(typeof(BillStack), nameof(BillStack.DoListing))]
internal static class BillStack_AddBillLimitPatch
{
    [HarmonyPostfix]
    private static void Postfix(
        BillStack __instance,
        Rect rect,
        Func<List<FloatMenuOption>> recipeOptionsMaker)
    {
        if (__instance?.billGiver is not Thing billGiver
            || billGiver.def?.defName != "LillyClothes_TailoringBench"
            || __instance.Count < BillStack.MaxCount
            || recipeOptionsMaker == null)
        {
            return;
        }

        Rect buttonRect = new(rect.x, rect.y, 150f, 29f);
        if (Widgets.ButtonText(buttonRect, "AddBill".Translate(), true, true, true, null))
            Find.WindowStack.Add(new FloatMenu(recipeOptionsMaker()));

        UIHighlighter.HighlightOpportunity(buttonRect, "AddBill");
    }
}
