using System;
using System.Collections.Generic;
using System.Linq;
using RimWorld;
using Verse;
using Lilly.Framework.Settings;

namespace Lilly.Clothes;

public enum LillyClothesBulkRecipeBillMode
{
    Forever,
    RepeatCount,
    TargetCount
}

public sealed class LillyClothesSettings : ModSettings
{
    public bool HideBaseBodyWhenWearingLillyClothes;
    public bool HideBaseBodyForAllApparel;

    // Legacy global setting retained only to migrate older saves.
    public bool RemoveCompColorable = true;
    // Only apparel Defs in this allow-list retain CompColorable.
    public List<string> ColorableApparelDefNames = new();
    public bool ColorableApparelSettingsInitialized;

    // Default policy for new Bills created by the bulk recipe registration action.
    public LillyClothesBulkRecipeBillMode BulkRecipeBillMode = LillyClothesBulkRecipeBillMode.TargetCount;
    public int BulkRecipeBillCount = 10;
    public bool BulkRecipeBillIncludeEquipped;

    // Source apparel Defs whose appearance can be rolled by the random-texture apparel.
    public List<string> RandomTextureSourceDefNames = new();
    public bool RandomTextureSourceDefsInitialized;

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

    public List<LillyClothesApparelPresetCategory> PresetCategories = new();
    public List<LillyClothesApparelPreset> ApparelPresets = new();
    public List<LillyClothesPresetTargetAssignment> PresetTargetAssignments = new();
    public List<LillyClothesOptionListPreset> OptionListPresets = new();
    public List<LillyClothesPresetTabTemplate> PresetTabTemplates = new();
    public List<LillyClothesCommonStatPreset> CommonStatPresets = new();
    public List<LillyClothesCustomApparelLayerDefinition> CustomApparelLayers = new();
    public string DefaultPresetId;
    public bool PresetSystemInitialized;
    public bool EnableGeneralLogs;

    public EquipmentPresetLibrary FrameworkPresetLibrary = new();
    public bool FrameworkPresetLibraryMigrated;

    public override void ExposeData()
    {
        base.ExposeData();

        Scribe_Values.Look(ref HideBaseBodyWhenWearingLillyClothes,
            "hideBaseBodyWhenWearingLillyClothes", false);
        Scribe_Values.Look(ref HideBaseBodyForAllApparel,
            "hideBaseBodyForAllApparel", false);
        Scribe_Values.Look(ref RemoveCompColorable, "removeCompColorable", true);
        Scribe_Collections.Look(ref ColorableApparelDefNames,
            "colorableApparelDefNames", LookMode.Value);
        Scribe_Values.Look(ref ColorableApparelSettingsInitialized,
            "colorableApparelSettingsInitialized", false);
        Scribe_Values.Look(ref BulkRecipeBillMode, "bulkRecipeBillMode",
            LillyClothesBulkRecipeBillMode.TargetCount);
        Scribe_Values.Look(ref BulkRecipeBillCount, "bulkRecipeBillCount", 10);
        Scribe_Values.Look(ref BulkRecipeBillIncludeEquipped,
            "bulkRecipeBillIncludeEquipped", false);
        Scribe_Collections.Look(ref RandomTextureSourceDefNames,
            "randomTextureSourceDefNames", LookMode.Value);
        Scribe_Values.Look(ref RandomTextureSourceDefsInitialized,
            "randomTextureSourceDefsInitialized", false);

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

        Scribe_Collections.Look(ref PresetCategories, "presetCategories", LookMode.Deep);
        Scribe_Collections.Look(ref ApparelPresets, "apparelPresets", LookMode.Deep);
        Scribe_Collections.Look(ref PresetTargetAssignments, "presetTargetAssignments", LookMode.Deep);
        Scribe_Collections.Look(ref OptionListPresets, "optionListPresets", LookMode.Deep);
        Scribe_Collections.Look(ref PresetTabTemplates, "presetTabTemplates", LookMode.Deep);
        Scribe_Collections.Look(ref CommonStatPresets, "commonStatPresets", LookMode.Deep);
        Scribe_Collections.Look(ref CustomApparelLayers, "customApparelLayers", LookMode.Deep);
        Scribe_Values.Look(ref DefaultPresetId, "defaultPresetId");
        Scribe_Values.Look(ref PresetSystemInitialized, "presetSystemInitialized", false);
        Scribe_Values.Look(ref EnableGeneralLogs, "enableGeneralLogs", false);
        Scribe_Deep.Look(ref FrameworkPresetLibrary, "frameworkPresetLibrary");
        Scribe_Values.Look(ref FrameworkPresetLibraryMigrated, "frameworkPresetLibraryMigrated", false);
    }

    public void EnsureDefaults()
    {
        if (!Enum.IsDefined(typeof(LillyClothesBulkRecipeBillMode), BulkRecipeBillMode))
            BulkRecipeBillMode = LillyClothesBulkRecipeBillMode.TargetCount;
        BulkRecipeBillCount = Math.Max(1, Math.Min(999999, BulkRecipeBillCount));

        CustomProductCount = Math.Max(1, CustomProductCount);
        CustomWorkAmount = Math.Max(1, CustomWorkAmount);
        CustomCostStuffCount = Math.Max(0, CustomCostStuffCount);

        CustomCostMaterials ??= new List<ApparelCostSetting>();
        CustomStuffCategoryDefNames ??= new List<string>();
        DisabledRecipeApparelDefNames ??= new List<string>();
        RandomTextureSourceDefNames ??= new List<string>();
        ColorableApparelDefNames = (ColorableApparelDefNames ?? new List<string>())
            .Where(name => !string.IsNullOrWhiteSpace(name))
            .Select(name => name.Trim())
            .Distinct(StringComparer.Ordinal)
            .ToList();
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
        RemoveEmptyDuplicates(RandomTextureSourceDefNames);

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

        FrameworkPresetLibrary ??= new EquipmentPresetLibrary();
        FrameworkPresetLibrary.EnsureDefaults();
        EnsurePresetDefaults();
    }

    private void EnsurePresetDefaults()
    {
        PresetCategories ??= new List<LillyClothesApparelPresetCategory>();
        ApparelPresets ??= new List<LillyClothesApparelPreset>();
        PresetTargetAssignments ??= new List<LillyClothesPresetTargetAssignment>();
        OptionListPresets ??= new List<LillyClothesOptionListPreset>();
        PresetTabTemplates ??= new List<LillyClothesPresetTabTemplate>();
        CommonStatPresets ??= new List<LillyClothesCommonStatPreset>();
        CustomApparelLayers ??= new List<LillyClothesCustomApparelLayerDefinition>();

        PresetCategories.RemoveAll(item => item == null);
        foreach (LillyClothesApparelPresetCategory category in PresetCategories)
            category.EnsureDefaults();
        if (PresetCategories.Count == 0)
            PresetCategories.Add(new LillyClothesApparelPresetCategory("기본"));

        bool createdDefault = false;
        LillyClothesApparelPreset defaultPreset =
            ApparelPresets.FirstOrDefault(item => item != null && item.IsDefault);
        if (defaultPreset == null && !string.IsNullOrWhiteSpace(DefaultPresetId))
            defaultPreset = ApparelPresets.FirstOrDefault(item => item != null && item.Id == DefaultPresetId);

        if (defaultPreset == null)
        {
            defaultPreset = new LillyClothesApparelPreset(
                PresetCategories[0].Id, "기본 프리셋", true);
            ApparelPresets.Insert(0, defaultPreset);
            createdDefault = true;
        }

        DefaultPresetId = defaultPreset.Id;
        defaultPreset.IsDefault = true;
        defaultPreset.CategoryId = PresetCategories.Any(item => item.Id == defaultPreset.CategoryId)
            ? defaultPreset.CategoryId
            : PresetCategories[0].Id;

        if (!PresetSystemInitialized
            && DefDatabase<StatDef>.AllDefsListForReading.Count > 0)
        {
            // Wait until StatDefs are loaded before migrating the old shared settings.
            // The mod constructor can run before DefDatabase initialization.
            // Preserve the existing shared settings as the initial default preset.
            defaultPreset.UseCustomProductCount = UseCustomProductCount;
            defaultPreset.CustomProductCount = CustomProductCount;
            defaultPreset.UseCustomWorkAmount = UseCustomWorkAmount;
            defaultPreset.CustomWorkAmount = CustomWorkAmount;
            defaultPreset.UseCustomCost = UseCustomCost;
            defaultPreset.CustomCostMaterials = CustomCostMaterials
                .Select(item => item == null ? null : new ApparelCostSetting(item.ThingDefName, item.Count))
                .Where(item => item != null).ToList();
            defaultPreset.UseStuffIngredient = UseStuffIngredient;
            defaultPreset.CustomCostStuffCount = CustomCostStuffCount;
            defaultPreset.CustomStuffCategoryDefNames = new List<string>(CustomStuffCategoryDefNames);
            defaultPreset.StatBaseSettings = ConvertLegacyStats(StatBaseSettings);
            defaultPreset.StatFactorSettings = ConvertLegacyStats(StatFactorSettings);
            defaultPreset.StatOffsetSettings = ConvertLegacyStats(StatOffsetSettings);
            PresetSystemInitialized = true;
        }

        ApparelPresets.RemoveAll(item => item == null);
        foreach (LillyClothesApparelPreset preset in ApparelPresets)
        {
            preset.EnsureDefaults();
            if (!PresetCategories.Any(category => category.Id == preset.CategoryId))
                preset.CategoryId = PresetCategories[0].Id;
            if (!ReferenceEquals(preset, defaultPreset))
                preset.IsDefault = false;
        }
        if (createdDefault && !ApparelPresets.Contains(defaultPreset))
            ApparelPresets.Insert(0, defaultPreset);

        PresetTargetAssignments.RemoveAll(item => item == null
            || string.IsNullOrWhiteSpace(item.ApparelDefName)
            || string.IsNullOrWhiteSpace(item.PresetId)
            || !ApparelPresets.Any(preset => preset.Id == item.PresetId));
        PresetTargetAssignments = PresetTargetAssignments
            .GroupBy(item => item.ApparelDefName, StringComparer.Ordinal)
            .Select(group => group.Last()).ToList();

        OptionListPresets.RemoveAll(item => item == null || string.IsNullOrWhiteSpace(item.ListType));
        foreach (LillyClothesOptionListPreset item in OptionListPresets) item.EnsureDefaults();
        PresetTabTemplates.RemoveAll(item => item == null || item.Snapshot == null
            || string.IsNullOrWhiteSpace(item.TabType));
        foreach (LillyClothesPresetTabTemplate item in PresetTabTemplates) item.EnsureDefaults();
        CommonStatPresets.RemoveAll(item => item == null);
        foreach (LillyClothesCommonStatPreset item in CommonStatPresets) item.EnsureDefaults();
        CustomApparelLayers.RemoveAll(item => item == null);
        foreach (LillyClothesCustomApparelLayerDefinition item in CustomApparelLayers)
            item.EnsureDefaults();
        CustomApparelLayers = CustomApparelLayers
            .Where(item => !string.IsNullOrWhiteSpace(item.DefName))
            .GroupBy(item => item.DefName, StringComparer.Ordinal)
            .Select(group => group.First()).ToList();
    }

    private static List<ApparelPresetStatSetting> ConvertLegacyStats(
        IEnumerable<ApparelStatValueSetting> source)
    {
        return (source ?? Enumerable.Empty<ApparelStatValueSetting>())
            .Where(item => item != null && !string.IsNullOrWhiteSpace(item.StatDefName))
            .Select(item => new ApparelPresetStatSetting(item.StatDefName, item.Value)
            {
                Mode = item.Enabled
                    ? LillyClothesPresetStatMode.SetValue
                    : LillyClothesPresetStatMode.KeepOriginal
            }).ToList();
    }

    public LillyClothesApparelPreset GetDefaultPreset()
    {
        return ApparelPresets?.FirstOrDefault(item => item != null && item.Id == DefaultPresetId)
            ?? ApparelPresets?.FirstOrDefault(item => item != null);
    }

    public LillyClothesApparelPreset GetPresetFor(ThingDef apparelDef)
    {
        if (apparelDef == null) return GetDefaultPreset();
        LillyClothesPresetTargetAssignment assignment = PresetTargetAssignments
            .LastOrDefault(item => item.ApparelDefName == apparelDef.defName);
        return ApparelPresets.FirstOrDefault(item => assignment != null && item.Id == assignment.PresetId)
            ?? GetDefaultPreset();
    }

    public string GetAssignedPresetId(string apparelDefName)
    {
        LillyClothesPresetTargetAssignment assignment = PresetTargetAssignments
            .LastOrDefault(item => item.ApparelDefName == apparelDefName);
        return assignment?.PresetId ?? DefaultPresetId;
    }

    public void AssignTarget(string apparelDefName, string presetId)
    {
        if (string.IsNullOrWhiteSpace(apparelDefName)
            || !ApparelPresets.Any(item => item.Id == presetId))
            return;
        PresetTargetAssignments.RemoveAll(item => item.ApparelDefName == apparelDefName);
        // The default preset is the implicit fallback; only non-default choices need explicit bindings.
        if (presetId != DefaultPresetId)
            PresetTargetAssignments.Add(new LillyClothesPresetTargetAssignment(apparelDefName, presetId));
    }

    public void EnsureTargetAssignments(ModContentPack content)
    {
        if (content == null) return;
        LillyClothesApparelPreset defaultPreset = GetDefaultPreset();
        if (defaultPreset == null) return;

        var validOwnDefNames = new HashSet<string>(
            DefDatabase<ThingDef>.AllDefsListForReading
                .Where(def => def != null && def.apparel != null && def.modContentPack == content)
                .Select(def => def.defName),
            StringComparer.Ordinal);

        // Keep only explicit non-default assignments to current Lilly-Clothes apparel.
        // Unassigned apparel always resolves through GetPresetFor() to the current default.
        PresetTargetAssignments.RemoveAll(item =>
            !validOwnDefNames.Contains(item.ApparelDefName)
            || item.PresetId == defaultPreset.Id);
    }

    /// <summary>
    /// Seeds the initial sample apparel only after all Defs are available.
    /// An empty pool is a valid user configuration after initialization.
    /// </summary>
    public bool EnsureRandomTextureSourceDefaults(ModContentPack content)
    {
        if (RandomTextureSourceDefsInitialized || content == null
            || DefDatabase<ThingDef>.AllDefsListForReading.Count == 0)
            return false;

        RandomTextureSourceDefNames ??= new List<string>();
        foreach (string defName in new[]
        {
            "Lilly_Lilly_Dress",
            "Lilly_Lilly_BlueDress",
            "Lilly_Lilly_RedDress",
            "Lilly_Lilly_GreenDress"
        })
        {
            ThingDef def = DefDatabase<ThingDef>.GetNamedSilentFail(defName);
            if (def?.apparel != null && def.modContentPack == content
                && !RandomTextureSourceDefNames.Contains(defName))
                RandomTextureSourceDefNames.Add(defName);
        }

        RandomTextureSourceDefsInitialized = true;
        return true;
    }

    /// <summary>
    /// Migrates the legacy global CompColorable option after all Defs are loaded.
    /// A legacy save with dyeing enabled keeps all currently available apparel dyeable.
    /// </summary>
    public bool EnsureColorableApparelDefaults(ModContentPack content)
    {
        if (ColorableApparelSettingsInitialized || content == null)
            return false;

        List<string> currentApparel = DefDatabase<ThingDef>.AllDefsListForReading
            .Where(def => def != null && def.apparel != null && def.modContentPack == content)
            .Select(def => def.defName)
            .Where(name => !string.IsNullOrWhiteSpace(name))
            .Distinct(StringComparer.Ordinal)
            .ToList();

        if (currentApparel.Count == 0)
            return false;

        // Before this feature, RemoveCompColorable=false meant every apparel retained dye support.
        if (!RemoveCompColorable)
        {
            foreach (string defName in currentApparel)
            {
                if (!ColorableApparelDefNames.Contains(defName))
                    ColorableApparelDefNames.Add(defName);
            }
        }

        RemoveCompColorable = true;
        ColorableApparelSettingsInitialized = true;
        return true;
    }

    public bool IsApparelColorable(string defName)
    {
        return !string.IsNullOrWhiteSpace(defName)
            && ColorableApparelDefNames != null
            && ColorableApparelDefNames.Contains(defName);
    }

    public void SetApparelColorable(string defName, bool enabled)
    {
        if (string.IsNullOrWhiteSpace(defName))
            return;

        ColorableApparelDefNames ??= new List<string>();
        bool exists = ColorableApparelDefNames.Contains(defName);
        if (enabled && !exists)
            ColorableApparelDefNames.Add(defName);
        else if (!enabled && exists)
            ColorableApparelDefNames.RemoveAll(name => name == defName);
    }

    public void CopyFrom(LillyClothesSettings source)
    {
        if (source == null) throw new ArgumentNullException(nameof(source));
        HideBaseBodyWhenWearingLillyClothes = source.HideBaseBodyWhenWearingLillyClothes;
        HideBaseBodyForAllApparel = source.HideBaseBodyForAllApparel;
        RemoveCompColorable = source.RemoveCompColorable;
        ColorableApparelDefNames = new List<string>(
            source.ColorableApparelDefNames ?? new List<string>());
        ColorableApparelSettingsInitialized = source.ColorableApparelSettingsInitialized;
        BulkRecipeBillIncludeEquipped = source.BulkRecipeBillIncludeEquipped;
        RandomTextureSourceDefNames = new List<string>(source.RandomTextureSourceDefNames ?? new List<string>());
        RandomTextureSourceDefsInitialized = source.RandomTextureSourceDefsInitialized;
        UseCustomProductCount = source.UseCustomProductCount;
        CustomProductCount = source.CustomProductCount;
        UseCustomWorkAmount = source.UseCustomWorkAmount;
        CustomWorkAmount = source.CustomWorkAmount;
        UseCustomCost = source.UseCustomCost;
        CustomCostMaterials = (source.CustomCostMaterials ?? new List<ApparelCostSetting>())
            .Where(item => item != null)
            .Select(item => new ApparelCostSetting(item.ThingDefName, item.Count)).ToList();
        UseStuffIngredient = source.UseStuffIngredient;
        CustomCostStuffCount = source.CustomCostStuffCount;
        CustomStuffCategoryDefNames = new List<string>(source.CustomStuffCategoryDefNames ?? new List<string>());
        DisabledRecipeApparelDefNames = new List<string>(source.DisabledRecipeApparelDefNames ?? new List<string>());
        UseCustomCostStuffCount = source.UseCustomCostStuffCount;
        UseCustomStuffCategories = source.UseCustomStuffCategories;
        StatBaseSettings = CloneLegacyStats(source.StatBaseSettings);
        StatFactorSettings = CloneLegacyStats(source.StatFactorSettings);
        StatOffsetSettings = CloneLegacyStats(source.StatOffsetSettings);
        PresetCategories = source.PresetCategories.Select(item => new LillyClothesApparelPresetCategory
        {
            Id = item.Id, Name = item.Name
        }).ToList();
        ApparelPresets = source.ApparelPresets.Select(ClonePresetData).ToList();
        PresetTargetAssignments = source.PresetTargetAssignments.Select(item =>
            new LillyClothesPresetTargetAssignment(item.ApparelDefName, item.PresetId)).ToList();
        OptionListPresets = source.OptionListPresets.Select(item => new LillyClothesOptionListPreset
        {
            Id = item.Id, ListType = item.ListType, Name = item.Name,
            Values = new List<string>(item.Values ?? new List<string>())
        }).ToList();
        PresetTabTemplates = source.PresetTabTemplates.Select(item => new LillyClothesPresetTabTemplate
        {
            Id = item.Id, TabType = item.TabType, Name = item.Name,
            Snapshot = ClonePresetData(item.Snapshot)
        }).ToList();
        CommonStatPresets = source.CommonStatPresets.Select(item => new LillyClothesCommonStatPreset
        {
            Id = item.Id, Name = item.Name, ClearOriginalStats = item.ClearOriginalStats,
            StatBases = ClonePresetStats(item.StatBases),
            StatFactors = ClonePresetStats(item.StatFactors),
            StatOffsets = ClonePresetStats(item.StatOffsets)
        }).ToList();
        CustomApparelLayers = source.CustomApparelLayers.Select(item =>
            new LillyClothesCustomApparelLayerDefinition
            {
                DefName = item.DefName, Label = item.Label, DrawOrder = item.DrawOrder
            }).ToList();
        DefaultPresetId = source.DefaultPresetId;
        PresetSystemInitialized = source.PresetSystemInitialized;
        EnableGeneralLogs = source.EnableGeneralLogs;
        FrameworkPresetLibrary = source.FrameworkPresetLibrary ?? new EquipmentPresetLibrary();
        FrameworkPresetLibraryMigrated = source.FrameworkPresetLibraryMigrated;
        EnsureDefaults();
    }

    private static List<ApparelStatValueSetting> CloneLegacyStats(
        IEnumerable<ApparelStatValueSetting> source)
    {
        return (source ?? Enumerable.Empty<ApparelStatValueSetting>())
            .Where(item => item != null)
            .Select(item => new ApparelStatValueSetting(item.StatDefName, item.Value)
            {
                Enabled = item.Enabled
            }).ToList();
    }

    private static List<ApparelPresetStatSetting> ClonePresetStats(
        IEnumerable<ApparelPresetStatSetting> source)
    {
        return (source ?? Enumerable.Empty<ApparelPresetStatSetting>())
            .Where(item => item != null)
            .Select(item => new ApparelPresetStatSetting(item.StatDefName, item.Value)
            {
                Mode = item.Mode
            }).ToList();
    }

    private static LillyClothesApparelPreset ClonePresetData(LillyClothesApparelPreset item)
    {
        if (item == null) return null;
        return new LillyClothesApparelPreset(item.CategoryId, item.Name, item.IsDefault)
        {
            Id = item.Id,
            Description = item.Description,
            ApplyTargetDefNames = new List<string>(item.ApplyTargetDefNames ?? new List<string>()),
            ApplyTargetSelectionInitialized = item.ApplyTargetSelectionInitialized,
            OverrideDescription = item.OverrideDescription,
            CustomDescription = item.CustomDescription,
            AppendLabelSuffix = item.AppendLabelSuffix,
            LabelSuffix = item.LabelSuffix,
            OverrideStackLimit = item.OverrideStackLimit,
            StackLimit = item.StackLimit,
            UseCustomProductCount = item.UseCustomProductCount,
            CustomProductCount = item.CustomProductCount,
            UseCustomWorkAmount = item.UseCustomWorkAmount,
            CustomWorkAmount = item.CustomWorkAmount,
            UseCustomCost = item.UseCustomCost,
            CustomCostMaterials = (item.CustomCostMaterials ?? new List<ApparelCostSetting>())
                .Where(entry => entry != null)
                .Select(entry => new ApparelCostSetting(entry.ThingDefName, entry.Count)).ToList(),
            UseStuffIngredient = item.UseStuffIngredient,
            CustomCostStuffCount = item.CustomCostStuffCount,
            CustomStuffCategoryDefNames = new List<string>(item.CustomStuffCategoryDefNames ?? new List<string>()),
            OverrideThingCategories = item.OverrideThingCategories,
            UseLillyClothesPresetCategory = item.UseLillyClothesPresetCategory,
            ThingCategoryDefNames = new List<string>(item.ThingCategoryDefNames ?? new List<string>()),
            ReplaceTradeTags = item.ReplaceTradeTags,
            TradeTags = new List<string>(item.TradeTags ?? new List<string>()),
            ReplaceApparelTags = item.ReplaceApparelTags,
            ApparelTags = new List<string>(item.ApparelTags ?? new List<string>()),
            ReplaceBodyPartGroups = item.ReplaceBodyPartGroups,
            BodyPartGroupDefNames = new List<string>(item.BodyPartGroupDefNames ?? new List<string>()),
            ReplaceApparelLayers = item.ReplaceApparelLayers,
            ApparelLayerDefNames = new List<string>(item.ApparelLayerDefNames ?? new List<string>()),
            ManualApparelLayerDrawOrderOverrides = (item.ManualApparelLayerDrawOrderOverrides
                ?? new List<LillyClothesApparelLayerDrawOrderOverride>())
                .Where(entry => entry != null)
                .Select(entry => new LillyClothesApparelLayerDrawOrderOverride(
                    entry.ApparelLayerDefName, entry.DrawOrder)).ToList(),
            RecipeUserMode = item.RecipeUserMode,
            RecipeUserDefNames = new List<string>(item.RecipeUserDefNames ?? new List<string>()),
            ClearOriginalStats = item.ClearOriginalStats,
            StatBaseSettings = ClonePresetStats(item.StatBaseSettings),
            StatFactorSettings = ClonePresetStats(item.StatFactorSettings),
            StatOffsetSettings = ClonePresetStats(item.StatOffsetSettings)
        };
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
