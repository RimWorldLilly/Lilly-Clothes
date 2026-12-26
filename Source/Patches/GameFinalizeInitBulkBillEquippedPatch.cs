using HarmonyLib;
using Verse;

namespace Lilly.Clothes.Patches;

[HarmonyPatch(typeof(Game), nameof(Game.FinalizeInit))]
internal static class GameFinalizeInitBulkBillEquippedPatch
{
    [HarmonyPostfix]
    private static void Postfix()
    {
        LillyClothesMod mod = LillyClothesMod.Instance;
        LillyClothesSettings settings = LillyClothesMod.Settings;
        if (mod == null || settings == null)
            return;

        int updatedBillCount =
            LillyClothesApparelSettingsApplier.ApplyBulkRecipeBillIncludeEquippedToExistingBills(
                settings, mod.ContentPack);

        if (updatedBillCount > 0 && settings.EnableGeneralLogs)
        {
            Log.Message("[Lilly-Clothes] Synchronized equipped-item counting on "
                + updatedBillCount + " existing Bills after game initialization.");
        }
    }
}
