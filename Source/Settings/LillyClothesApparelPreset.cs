using System;
using System.Collections.Generic;
using System.Linq;
using RimWorld;
using Verse;

namespace Lilly.Clothes;

public enum LillyClothesPresetRecipeUserMode
{
    KeepOriginal,
    Add,
    Replace,
    None
}

public enum LillyClothesPresetStatMode
{
    KeepOriginal,
    SetValue,
    RemoveOriginal
}

public sealed class LillyClothesApparelPreset : IExposable
{
    public string Id;
    public string Name = "새 프리셋";
    public string Description = string.Empty;
    public string CategoryId;
    public bool IsDefault;

    // Preset editor selection state for the Apply Targets tab.
    public List<string> ApplyTargetDefNames = new();
    public bool ApplyTargetSelectionInitialized;

    public bool OverrideDescription;
    public string CustomDescription = string.Empty;
    public bool AppendLabelSuffix;
    public string LabelSuffix = string.Empty;
    public bool OverrideStackLimit;
    public int StackLimit = 1;

    public bool UseCustomProductCount;
    public int CustomProductCount = 1;
    public bool UseCustomWorkAmount;
    public int CustomWorkAmount = 1000;

    public bool UseCustomCost;
    public List<ApparelCostSetting> CustomCostMaterials = new();
    public bool UseStuffIngredient = true;
    public int CustomCostStuffCount = 45;
    public List<string> CustomStuffCategoryDefNames = new();

    public bool OverrideThingCategories;
    public bool UseLillyClothesPresetCategory;
    public List<string> ThingCategoryDefNames = new();
    public bool ReplaceTradeTags;
    public List<string> TradeTags = new();
    public bool ReplaceApparelTags;
    public List<string> ApparelTags = new();
    public bool ReplaceBodyPartGroups;
    public List<string> BodyPartGroupDefNames = new();
    public bool ReplaceApparelLayers;
    public List<string> ApparelLayerDefNames = new();
    public List<LillyClothesApparelLayerDrawOrderOverride> ManualApparelLayerDrawOrderOverrides = new();

    public LillyClothesPresetRecipeUserMode RecipeUserMode =
        LillyClothesPresetRecipeUserMode.KeepOriginal;
    public List<string> RecipeUserDefNames = new();

    public bool ClearOriginalStats;
    public List<ApparelPresetStatSetting> StatBaseSettings = new();
    public List<ApparelPresetStatSetting> StatFactorSettings = new();
    public List<ApparelPresetStatSetting> StatOffsetSettings = new();

    public LillyClothesApparelPreset() { }

    public LillyClothesApparelPreset(string categoryId, string name, bool isDefault = false)
    {
        Id = Guid.NewGuid().ToString("N");
        CategoryId = categoryId;
        Name = name;
        IsDefault = isDefault;
    }

    public void EnsureDefaults()
    {
        if (string.IsNullOrWhiteSpace(Id)) Id = Guid.NewGuid().ToString("N");
        if (string.IsNullOrWhiteSpace(Name)) Name = "새 프리셋";
        Description ??= string.Empty;
        CategoryId ??= string.Empty;
        ApplyTargetDefNames = Normalize(ApplyTargetDefNames);
        CustomDescription ??= string.Empty;
        LabelSuffix ??= string.Empty;
        StackLimit = Math.Max(1, StackLimit);
        CustomProductCount = Math.Max(1, CustomProductCount);
        CustomWorkAmount = Math.Max(1, CustomWorkAmount);
        CustomCostStuffCount = Math.Max(0, CustomCostStuffCount);

        CustomCostMaterials ??= new List<ApparelCostSetting>();
        CustomCostMaterials.RemoveAll(item => item == null
            || string.IsNullOrWhiteSpace(item.ThingDefName) || item.Count <= 0);
        CustomStuffCategoryDefNames = Normalize(CustomStuffCategoryDefNames);
        ThingCategoryDefNames = Normalize(ThingCategoryDefNames);
        if (UseLillyClothesPresetCategory)
            OverrideThingCategories = false;
        TradeTags = Normalize(TradeTags);
        ApparelTags = Normalize(ApparelTags);
        BodyPartGroupDefNames = Normalize(BodyPartGroupDefNames);
        ApparelLayerDefNames = Normalize(ApparelLayerDefNames);
        RecipeUserDefNames = Normalize(RecipeUserDefNames);

        ManualApparelLayerDrawOrderOverrides ??= new List<LillyClothesApparelLayerDrawOrderOverride>();
        ManualApparelLayerDrawOrderOverrides.RemoveAll(item => item == null
            || string.IsNullOrWhiteSpace(item.ApparelLayerDefName));
        foreach (LillyClothesApparelLayerDrawOrderOverride item in ManualApparelLayerDrawOrderOverrides)
            item.EnsureDefaults();
        ManualApparelLayerDrawOrderOverrides = ManualApparelLayerDrawOrderOverrides
            .GroupBy(item => item.ApparelLayerDefName, StringComparer.Ordinal)
            .Select(group => group.Last()).ToList();

        StatBaseSettings ??= new List<ApparelPresetStatSetting>();
        StatFactorSettings ??= new List<ApparelPresetStatSetting>();
        StatOffsetSettings ??= new List<ApparelPresetStatSetting>();
        EnsureStatEntries(StatBaseSettings, 0f);
        EnsureStatEntries(StatFactorSettings, 1f);
        EnsureStatEntries(StatOffsetSettings, 0f);
    }

    private static List<string> Normalize(List<string> values)
    {
        return (values ?? new List<string>())
            .Where(value => !string.IsNullOrWhiteSpace(value))
            .Select(value => value.Trim())
            .Distinct(StringComparer.Ordinal)
            .OrderBy(value => value, StringComparer.OrdinalIgnoreCase)
            .ToList();
    }

    private static void EnsureStatEntries(List<ApparelPresetStatSetting> entries, float defaultValue)
    {
        var existing = new HashSet<string>(StringComparer.Ordinal);
        entries.RemoveAll(entry => entry == null || string.IsNullOrWhiteSpace(entry.StatDefName)
            || !existing.Add(entry.StatDefName));
        foreach (StatDef stat in DefDatabase<StatDef>.AllDefsListForReading)
        {
            if (stat != null && existing.Add(stat.defName))
                entries.Add(new ApparelPresetStatSetting(stat.defName, defaultValue));
        }
        foreach (ApparelPresetStatSetting entry in entries)
            entry.EnsureDefaults();
    }

    public void ExposeData()
    {
        Scribe_Values.Look(ref Id, "id");
        Scribe_Values.Look(ref Name, "name", "새 프리셋");
        Scribe_Values.Look(ref Description, "description", string.Empty);
        Scribe_Values.Look(ref CategoryId, "categoryId");
        Scribe_Values.Look(ref IsDefault, "isDefault", false);
        Scribe_Collections.Look(ref ApplyTargetDefNames, "applyTargetDefNames", LookMode.Value);
        Scribe_Values.Look(ref ApplyTargetSelectionInitialized, "applyTargetSelectionInitialized", false);
        Scribe_Values.Look(ref OverrideDescription, "overrideDescription", false);
        Scribe_Values.Look(ref CustomDescription, "customDescription", string.Empty);
        Scribe_Values.Look(ref AppendLabelSuffix, "appendLabelSuffix", false);
        Scribe_Values.Look(ref LabelSuffix, "labelSuffix", string.Empty);
        Scribe_Values.Look(ref OverrideStackLimit, "overrideStackLimit", false);
        Scribe_Values.Look(ref StackLimit, "stackLimit", 1);
        Scribe_Values.Look(ref UseCustomProductCount, "useCustomProductCount", false);
        Scribe_Values.Look(ref CustomProductCount, "customProductCount", 1);
        Scribe_Values.Look(ref UseCustomWorkAmount, "useCustomWorkAmount", false);
        Scribe_Values.Look(ref CustomWorkAmount, "customWorkAmount", 1000);
        Scribe_Values.Look(ref UseCustomCost, "useCustomCost", false);
        Scribe_Collections.Look(ref CustomCostMaterials, "customCostMaterials", LookMode.Deep);
        Scribe_Values.Look(ref UseStuffIngredient, "useStuffIngredient", true);
        Scribe_Values.Look(ref CustomCostStuffCount, "customCostStuffCount", 45);
        Scribe_Collections.Look(ref CustomStuffCategoryDefNames, "customStuffCategoryDefNames", LookMode.Value);
        Scribe_Values.Look(ref OverrideThingCategories, "overrideThingCategories", false);
        Scribe_Values.Look(ref UseLillyClothesPresetCategory, "useLillyClothesPresetCategory", false);
        Scribe_Collections.Look(ref ThingCategoryDefNames, "thingCategoryDefNames", LookMode.Value);
        Scribe_Values.Look(ref ReplaceTradeTags, "replaceTradeTags", false);
        Scribe_Collections.Look(ref TradeTags, "tradeTags", LookMode.Value);
        Scribe_Values.Look(ref ReplaceApparelTags, "replaceApparelTags", false);
        Scribe_Collections.Look(ref ApparelTags, "apparelTags", LookMode.Value);
        Scribe_Values.Look(ref ReplaceBodyPartGroups, "replaceBodyPartGroups", false);
        Scribe_Collections.Look(ref BodyPartGroupDefNames, "bodyPartGroupDefNames", LookMode.Value);
        Scribe_Values.Look(ref ReplaceApparelLayers, "replaceApparelLayers", false);
        Scribe_Collections.Look(ref ApparelLayerDefNames, "apparelLayerDefNames", LookMode.Value);
        Scribe_Collections.Look(ref ManualApparelLayerDrawOrderOverrides,
            "manualApparelLayerDrawOrderOverrides", LookMode.Deep);
        Scribe_Values.Look(ref RecipeUserMode, "recipeUserMode",
            LillyClothesPresetRecipeUserMode.KeepOriginal);
        Scribe_Collections.Look(ref RecipeUserDefNames, "recipeUserDefNames", LookMode.Value);
        Scribe_Values.Look(ref ClearOriginalStats, "clearOriginalStats", false);
        Scribe_Collections.Look(ref StatBaseSettings, "statBaseSettings", LookMode.Deep);
        Scribe_Collections.Look(ref StatFactorSettings, "statFactorSettings", LookMode.Deep);
        Scribe_Collections.Look(ref StatOffsetSettings, "statOffsetSettings", LookMode.Deep);
        if (Scribe.mode == LoadSaveMode.PostLoadInit)
            EnsureDefaults();
    }
}

public sealed class ApparelPresetStatSetting : IExposable
{
    public string StatDefName;
    public LillyClothesPresetStatMode Mode = LillyClothesPresetStatMode.KeepOriginal;
    public float Value;

    public ApparelPresetStatSetting() { }

    public ApparelPresetStatSetting(string statDefName, float value)
    {
        StatDefName = statDefName;
        Value = value;
    }

    public void EnsureDefaults()
    {
        StatDefName ??= string.Empty;
    }

    public void ExposeData()
    {
        Scribe_Values.Look(ref StatDefName, "statDefName");
        Scribe_Values.Look(ref Mode, "mode", LillyClothesPresetStatMode.KeepOriginal);
        Scribe_Values.Look(ref Value, "value", 0f);
        if (Scribe.mode == LoadSaveMode.PostLoadInit) EnsureDefaults();
    }
}

public sealed class LillyClothesApparelPresetCategory : IExposable
{
    public string Id;
    public string Name = "새 분류";

    public LillyClothesApparelPresetCategory() { }
    public LillyClothesApparelPresetCategory(string name)
    {
        Id = Guid.NewGuid().ToString("N");
        Name = name;
    }

    public void EnsureDefaults()
    {
        if (string.IsNullOrWhiteSpace(Id)) Id = Guid.NewGuid().ToString("N");
        if (string.IsNullOrWhiteSpace(Name)) Name = "새 분류";
    }

    public void ExposeData()
    {
        Scribe_Values.Look(ref Id, "id");
        Scribe_Values.Look(ref Name, "name", "새 분류");
        if (Scribe.mode == LoadSaveMode.PostLoadInit) EnsureDefaults();
    }
}

public sealed class LillyClothesPresetTargetAssignment : IExposable
{
    public string ApparelDefName;
    public string PresetId;

    public LillyClothesPresetTargetAssignment() { }
    public LillyClothesPresetTargetAssignment(string apparelDefName, string presetId)
    {
        ApparelDefName = apparelDefName;
        PresetId = presetId;
    }

    public void ExposeData()
    {
        Scribe_Values.Look(ref ApparelDefName, "apparelDefName");
        Scribe_Values.Look(ref PresetId, "presetId");
    }
}

public sealed class LillyClothesApparelLayerDrawOrderOverride : IExposable
{
    public string ApparelLayerDefName;
    public int DrawOrder;

    public LillyClothesApparelLayerDrawOrderOverride() { }
    public LillyClothesApparelLayerDrawOrderOverride(string defName, int drawOrder)
    {
        ApparelLayerDefName = defName;
        DrawOrder = drawOrder;
    }

    public void EnsureDefaults() => ApparelLayerDefName ??= string.Empty;

    public void ExposeData()
    {
        Scribe_Values.Look(ref ApparelLayerDefName, "apparelLayerDefName");
        Scribe_Values.Look(ref DrawOrder, "drawOrder", 0);
        if (Scribe.mode == LoadSaveMode.PostLoadInit) EnsureDefaults();
    }
}

public sealed class LillyClothesCustomApparelLayerDefinition : IExposable
{
    public string DefName;
    public string Label;
    public int DrawOrder;

    public void EnsureDefaults()
    {
        DefName ??= string.Empty;
        Label ??= DefName;
    }

    public void ExposeData()
    {
        Scribe_Values.Look(ref DefName, "defName", string.Empty);
        Scribe_Values.Look(ref Label, "label", string.Empty);
        Scribe_Values.Look(ref DrawOrder, "drawOrder", 0);
        if (Scribe.mode == LoadSaveMode.PostLoadInit) EnsureDefaults();
    }
}

public sealed class LillyClothesOptionListPreset : IExposable
{
    public string Id;
    public string ListType;
    public string Name = "새 목록";
    public List<string> Values = new();

    public LillyClothesOptionListPreset() { }
    public void EnsureDefaults()
    {
        if (string.IsNullOrWhiteSpace(Id)) Id = Guid.NewGuid().ToString("N");
        if (string.IsNullOrWhiteSpace(Name)) Name = "새 목록";
        ListType ??= string.Empty;
        Values ??= new List<string>();
        Values = Values.Where(value => !string.IsNullOrWhiteSpace(value))
            .Select(value => value.Trim()).Distinct(StringComparer.Ordinal)
            .OrderBy(value => value, StringComparer.OrdinalIgnoreCase).ToList();
    }

    public void ExposeData()
    {
        Scribe_Values.Look(ref Id, "id");
        Scribe_Values.Look(ref ListType, "listType");
        Scribe_Values.Look(ref Name, "name", "새 목록");
        Scribe_Collections.Look(ref Values, "values", LookMode.Value);
        if (Scribe.mode == LoadSaveMode.PostLoadInit) EnsureDefaults();
    }
}

public sealed class LillyClothesPresetTabTemplate : IExposable
{
    public string Id;
    public string TabType;
    public string Name = "새 탭 설정";
    public LillyClothesApparelPreset Snapshot;

    public LillyClothesPresetTabTemplate() { }
    public void EnsureDefaults()
    {
        if (string.IsNullOrWhiteSpace(Id)) Id = Guid.NewGuid().ToString("N");
        TabType ??= string.Empty;
        if (string.IsNullOrWhiteSpace(Name)) Name = "새 탭 설정";
        Snapshot?.EnsureDefaults();
    }

    public void ExposeData()
    {
        Scribe_Values.Look(ref Id, "id");
        Scribe_Values.Look(ref TabType, "tabType");
        Scribe_Values.Look(ref Name, "name", "새 탭 설정");
        Scribe_Deep.Look(ref Snapshot, "snapshot");
        if (Scribe.mode == LoadSaveMode.PostLoadInit) EnsureDefaults();
    }
}

public sealed class LillyClothesCommonStatPreset : IExposable
{
    public string Id;
    public string Name = "새 공통 스탯";
    public bool ClearOriginalStats;
    public List<ApparelPresetStatSetting> StatBases = new();
    public List<ApparelPresetStatSetting> StatFactors = new();
    public List<ApparelPresetStatSetting> StatOffsets = new();

    public LillyClothesCommonStatPreset() { }
    public void EnsureDefaults()
    {
        if (string.IsNullOrWhiteSpace(Id)) Id = Guid.NewGuid().ToString("N");
        if (string.IsNullOrWhiteSpace(Name)) Name = "새 공통 스탯";
        StatBases ??= new List<ApparelPresetStatSetting>();
        StatFactors ??= new List<ApparelPresetStatSetting>();
        StatOffsets ??= new List<ApparelPresetStatSetting>();
    }
    public void ExposeData()
    {
        Scribe_Values.Look(ref Id, "id");
        Scribe_Values.Look(ref Name, "name", "새 공통 스탯");
        Scribe_Values.Look(ref ClearOriginalStats, "clearOriginalStats", false);
        Scribe_Collections.Look(ref StatBases, "statBases", LookMode.Deep);
        Scribe_Collections.Look(ref StatFactors, "statFactors", LookMode.Deep);
        Scribe_Collections.Look(ref StatOffsets, "statOffsets", LookMode.Deep);
        if (Scribe.mode == LoadSaveMode.PostLoadInit) EnsureDefaults();
    }
}
