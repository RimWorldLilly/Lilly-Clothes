using System.Collections.Generic;
using HarmonyLib;
using RimWorld;
using UnityEngine;
using Verse;

namespace Lilly.Clothes.Patches;

[HarmonyPatch(typeof(Building), nameof(Building.GetGizmos))]
internal static class TailoringBenchRecipeRegistrationGizmoPatch
{
    [HarmonyPostfix]
    private static void Postfix(Building __instance, ref IEnumerable<Gizmo> __result)
    {
        LillyClothesMod mod = LillyClothesMod.Instance;
        if (__instance is not Building_WorkTable table
            || table.def == null
            || table.def.defName != "LillyClothes_TailoringBench"
            || mod == null
            || table.def.modContentPack != mod.ContentPack
            || table.Faction != Faction.OfPlayer)
        {
            return;
        }

        __result = AppendRegistrationGizmo(__result, table, mod);
    }

    private static IEnumerable<Gizmo> AppendRegistrationGizmo(
        IEnumerable<Gizmo> original,
        Building_WorkTable table,
        LillyClothesMod mod)
    {
        if (original != null)
        {
            foreach (Gizmo gizmo in original)
                yield return gizmo;
        }

        yield return new Command_Action
        {
            defaultLabel = "LillyClothes_RegisterRecipesAtThisBench".Translate(),
            defaultDesc = "LillyClothes_RegisterRecipesAtThisBenchTooltip".Translate(),
            icon = ContentFinder<Texture2D>.Get("Lilly_64", false),
            action = () =>
            {
                Find.WindowStack.Add(Dialog_MessageBox.CreateConfirmation(
                    "LillyClothes_ConfirmRegisterRecipesAtThisBench".Translate(),
                    () =>
                    {
                        bool success = LillyClothesApparelSettingsApplier.RegisterApparelRecipesOnWorkbench(
                            table,
                            LillyClothesMod.Settings,
                            mod.ContentPack,
                            out int recipeCount,
                            out int removedBillCount,
                            out int addedBillCount,
                            out int repeatFallbackBillCount,
                            out int skippedBillCount);

                        if (!success)
                        {
                            Messages.Message(
                                "LillyClothes_WorkbenchRecipeRegistrationUnavailable".Translate(),
                                MessageTypeDefOf.RejectInput,
                                false);
                            return;
                        }

                        Messages.Message(
                            "LillyClothes_WorkbenchRecipesReRegistered".Translate(
                                recipeCount,
                                removedBillCount,
                                addedBillCount,
                                repeatFallbackBillCount,
                                skippedBillCount),
                            MessageTypeDefOf.PositiveEvent,
                            false);
                    },
                    true));
            }
        };
    }
}
