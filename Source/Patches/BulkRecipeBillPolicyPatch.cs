using System.Linq;
using System.Runtime.CompilerServices;
using HarmonyLib;
using RimWorld;
using Verse;

namespace Lilly.Clothes.Patches;

internal static class PendingBulkRecipeBillPolicy
{
    private sealed class Marker { }

    private static readonly ConditionalWeakTable<Bill, Marker> Pending = new();

    public static void Mark(Bill bill)
    {
        if (bill != null)
            Pending.GetValue(bill, _ => new Marker());
    }

    public static bool Consume(Bill bill)
    {
        if (bill == null || !Pending.TryGetValue(bill, out _))
            return false;

        Pending.Remove(bill);
        return true;
    }
}

[HarmonyPatch(typeof(BillUtility), nameof(BillUtility.MakeNewBill))]
internal static class BillUtility_MakeNewBill_BulkPolicyPatch
{
    [HarmonyPostfix]
    private static void Postfix(Bill __result)
    {
        PendingBulkRecipeBillPolicy.Mark(__result);
    }
}

[HarmonyPatch(typeof(BillStack), nameof(BillStack.AddBill))]
internal static class BillStack_AddBill_BulkPolicyPatch
{
    [HarmonyPostfix]
    [HarmonyPriority(Priority.Last)]
    private static void Postfix(BillStack __instance, Bill bill)
    {
        if (!PendingBulkRecipeBillPolicy.Consume(bill)
            || bill is not Bill_Production productionBill)
        {
            return;
        }

        LillyClothesMod mod = LillyClothesMod.Instance;
        LillyClothesSettings settings = LillyClothesMod.Settings;
        Thing billGiver = __instance?.billGiver as Thing;
        ThingDef workbench = billGiver?.def;
        if (mod == null
            || settings == null
            || workbench == null
            || workbench.modContentPack != mod.ContentPack
            || workbench.defName != "LillyClothes_TailoringBench")
        {
            return;
        }

        RecipeDef recipe = productionBill.recipe;
        if (recipe == null
            || recipe.modContentPack != mod.ContentPack
            || recipe.products == null
            || !recipe.products.Any(product => product != null
                && product.thingDef != null
                && product.thingDef.apparel != null
                && product.thingDef.modContentPack == mod.ContentPack))
        {
            return;
        }

        LillyClothesApparelSettingsApplier.ApplyBulkRecipeBillPolicy(productionBill, settings);
    }
}