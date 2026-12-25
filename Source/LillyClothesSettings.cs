using System;
using System.Collections.Generic;
using System.Linq;
using RimWorld;
using Verse;

namespace Lilly.Clothes;

public sealed class LillyClothesSettings : ModSettings
{
    public bool HideBaseBodyWhenWearingLillyClothes;
    public bool HideBaseBodyForAllApparel;

    // Remove manual recoloring support from authored-color apparel by default.
    public bool RemoveCompColorable = true;

    public bool UseCustomProductCount;
    public int CustomProductCount = 1;
    public bool UseCustomWorkAmount;
    public int CustomWorkAmount = 1000;

    // When enabled, this complete material composition replaces the original
    // material requirements from every apparel Def in the mod.
    public bool UseCustomCost;
    public List<ApparelCostSetting> CustomCostMaterials = new();
    public bool UseStuffIngredient = true;
    public int CustomCostStuffCount = 45;
    public List<string> CustomStuffCategoryDefNames = new();

    // Store only excluded apparel Defs. Newly added apparel is registered by default.
    public List<string> DisabledRecipeApparelDefNames = new();

    // Legacy settings keys are retained so older settings files continue to load.
    public bool UseCustomCostStuffCount;
    public bool UseCustomStuffCategories;

    public List<ApparelStatValueSetting> StatBaseSettings = new();
    public List<ApparelStatValueSetting> StatFactorSettings = new();
    public List<ApparelStatValueSetting> StatOffsetSettings = new();

    private bool customCostDefaultsInitialized;
    private bool stuffCategoryDefaultsInitialized;
    private bool statDefaultsInitialized;

    public override void ExposeData()
    {
        base.ExposeData();

        Scribe_Values.Look(ref HideBaseBodyWhenWearingLillyClothes,
            "hideBaseBodyWhenWearingLillyClothes", false);
        Scribe_Values.Look(ref HideBaseBodyForAllApparel,
            "hideBaseBodyForAllApparel", false);
        Scribe_Values.Look(ref RemoveCompColorable, "removeCompColorable", true);

        Scribe_Values.Look(ref UseCustomProductCount, "useCustomProductCount", false);
        Scribe_Values.Look(ref CustomProductCount, "customProductCount", 1);
        Scribe_Values.Look(ref UseCustomWorkAmount, "useCustomWorkAmount", false);
        Scribe_Values.Look(ref CustomWorkAmount, "customWorkAmount", 1000);

        Scribe_Values.Look(ref UseCustomCost, "useCustomCost", false);
        Scribe_Collections.Look(ref CustomCostMaterials, "customCostMaterials", LookMode.Deep);
        Scribe_Values.Look(ref UseStuffIngredient, "useStuffIngredient", true);
        Scribe_Values.Look(ref CustomCostStuffCount, "customCostStuffCount", 45);
        Scribe_Collections.Look(ref CustomStuffCategoryDefNames,
            "customStuffCategoryDefNames", LookMode.Value);
        Scribe_Collections.Look(ref DisabledRecipeApparelDefNames,
            "disabledRecipeApparelDefNames", LookMode.Value);

        Scribe_Values.Look(ref UseCustomCostStuffCount, "useCustomCostStuffCount", false);
        Scribe_Values.Look(ref UseCustomStuffCategories, "useCustomStuffCategories", false);

        Scribe_Collections.Look(ref StatBaseSettings, "statBaseSettings", LookMode.Deep);
        Scribe_Collections.Look(ref StatFactorSettings, "statFactorSettings", LookMode.Deep);
        Scribe_Collections.Look(ref StatOffsetSettings, "statOffsetSettings", LookMode.Deep);

        Scribe_Values.Look(ref customCostDefaultsInitialized, "customCostDefaultsInitialized", false);
        Scribe_Values.Look(ref stuffCategoryDefaultsInitialized, "stuffCategoryDefaultsInitialized", false);
        Scribe_Values.Look(ref statDefaultsInitialized, "statDefaultsInitialized", false);
    }

    public void EnsureDefaults()
    {
        CustomProductCount = Math.Max(1, CustomProductCount);
        CustomWorkAmount = Math.Max(1, CustomWorkAmount);
        CustomCostStuffCount = Math.Max(0, CustomCostStuffCount);

        CustomCostMaterials ??= new List<ApparelCostSetting>();
        CustomStuffCategoryDefNames ??= new List<string>();
        DisabledRecipeApparelDefNames ??= new List<string>();
        StatBaseSettings ??= new List<ApparelStatValueSetting>();
        StatFactorSettings ??= new List<ApparelStatValueSetting>();
        StatOffsetSettings ??= new List<ApparelStatValueSetting>();

        // The fixed-material list intentionally starts empty. Existing saved entries
        // are preserved, but no Cloth ingredient is silently seeded as an extra cost.
        customCostDefaultsInitialized = true;

        if (!stuffCategoryDefaultsInitialized
            && DefDatabase<StuffCategoryDef>.GetNamedSilentFail("Fabric") != null)
        {
            if (CustomStuffCategoryDefNames.Count == 0)
            {
                CustomStuffCategoryDefNames.Add("Fabric");
            }
            stuffCategoryDefaultsInitialized = true;
        }

        CustomCostMaterials.RemoveAll(entry => entry == null
            || string.IsNullOrWhiteSpace(entry.ThingDefName) || entry.Count <= 0);
        RemoveEmptyDuplicates(CustomStuffCategoryDefNames);
        RemoveEmptyDuplicates(DisabledRecipeApparelDefNames);

        if (!statDefaultsInitialized && DefDatabase<StatDef>.AllDefsListForReading.Count > 0)
        {
            EnsureStatEntries(StatBaseSettings, 0f);
            EnsureStatEntries(StatFactorSettings, 1f);
            EnsureStatEntries(StatOffsetSettings, 0f);
            statDefaultsInitialized = true;
        }
        else
        {
            EnsureStatEntries(StatBaseSettings, 0f);
            EnsureStatEntries(StatFactorSettings, 1f);
            EnsureStatEntries(StatOffsetSettings, 0f);
        }
    }

    private static void EnsureStatEntries(List<ApparelStatValueSetting> entries, float defaultValue)
    {
        var existing = new HashSet<string>(StringComparer.Ordinal);
        entries.RemoveAll(entry => entry == null || string.IsNullOrWhiteSpace(entry.StatDefName)
            || !existing.Add(entry.StatDefName));

        foreach (StatDef stat in DefDatabase<StatDef>.AllDefsListForReading)
        {
            if (stat != null && existing.Add(stat.defName))
            {
                entries.Add(new ApparelStatValueSetting(stat.defName, defaultValue));
            }
        }

        entries.Sort((left, right) =>
        {
            StatDef leftDef = DefDatabase<StatDef>.GetNamedSilentFail(left.StatDefName);
            StatDef rightDef = DefDatabase<StatDef>.GetNamedSilentFail(right.StatDefName);
            int labelCompare = string.Compare(
                leftDef?.label ?? left.StatDefName,
                rightDef?.label ?? right.StatDefName,
                StringComparison.OrdinalIgnoreCase);
            return labelCompare != 0
                ? labelCompare
                : string.Compare(left.StatDefName, right.StatDefName, StringComparison.Ordinal);
        });
    }

    private static void RemoveEmptyDuplicates(List<string> values)
    {
        var seen = new HashSet<string>(StringComparer.Ordinal);
        values.RemoveAll(value => string.IsNullOrWhiteSpace(value) || !seen.Add(value.Trim()));
        for (int i = 0; i < values.Count; i++)
        {
            values[i] = values[i].Trim();
        }
    }
}
