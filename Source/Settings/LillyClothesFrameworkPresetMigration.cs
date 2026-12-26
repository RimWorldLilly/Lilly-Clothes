using System;
using System.Collections.Generic;
using System.Linq;
using Lilly.Framework.Settings;
using Verse;

namespace Lilly.Clothes;

internal static class LillyClothesFrameworkPresetMigration
{
    public static bool MigrateIfNeeded(LillyClothesSettings settings, ModContentPack content)
    {
        if (settings == null || settings.FrameworkPresetLibraryMigrated) return false;
        settings.EnsureDefaults();
        var library = new EquipmentPresetLibrary();
        library.Categories = (settings.PresetCategories ?? new List<LillyClothesApparelPresetCategory>())
            .Where(item => item != null)
            .Select(item => new EquipmentPresetCategory(item.Name) { Id = item.Id }).ToList();
        library.Presets = (settings.ApparelPresets ?? new List<LillyClothesApparelPreset>())
            .Where(item => item != null)
            .Select(item =>
            {
                item.EnsureDefaults();
                return new EquipmentPresetDefinition(item.CategoryId, item.Name, ConvertPreset(item, settings))
                { Id = item.Id, Description = item.Description ?? string.Empty };
            }).ToList();
        if (library.Presets.Count == 0)
            library.Presets.Add(new EquipmentPresetDefinition(
                library.Categories.FirstOrDefault()?.Id, "기본 설정",
                ConvertPreset(settings.GetDefaultPreset(), settings)));

        library.DefaultPresetId = library.Presets.Any(item => item.Id == settings.DefaultPresetId)
            ? settings.DefaultPresetId : library.Presets[0].Id;
        library.ActivePresetId = library.DefaultPresetId;
        foreach (LillyClothesPresetTargetAssignment assignment in
            settings.PresetTargetAssignments ?? new List<LillyClothesPresetTargetAssignment>())
        {
            if (assignment == null || string.IsNullOrWhiteSpace(assignment.ApparelDefName)
                || !library.Presets.Any(item => item.Id == assignment.PresetId)) continue;
            string key = (content?.PackageId ?? LillyClothesMod.PackageId).ToLowerInvariant()
                + "|" + assignment.ApparelDefName;
            library.TargetAssignments.Add(new EquipmentPresetTargetAssignment(
                key, assignment.ApparelDefName, assignment.PresetId));
        }

        library.SharedTemplates.TabTemplates =
            (settings.PresetTabTemplates ?? new List<LillyClothesPresetTabTemplate>())
            .Where(item => item?.Snapshot != null && !string.IsNullOrWhiteSpace(item.TabType))
            .Select(item => new EquipmentSettingsTemplate
            {
                Id = item.Id, Name = item.Name, TabId = item.TabType,
                Snapshot = ConvertPreset(item.Snapshot, settings)
            }).ToList();
        library.SharedTemplates.ListTemplates =
            (settings.OptionListPresets ?? new List<LillyClothesOptionListPreset>())
            .Where(item => item != null)
            .Select(item => new EquipmentNamedListTemplate
            {
                Id = item.Id, Name = item.Name, ListType = item.ListType,
                Values = new List<string>(item.Values ?? new List<string>())
            }).ToList();
        library.SharedTemplates.CommonStatTemplates =
            (settings.CommonStatPresets ?? new List<LillyClothesCommonStatPreset>())
            .Where(item => item != null)
            .Select(item => new EquipmentCommonStatTemplate
            {
                Id = item.Id, Name = item.Name, ClearOriginalStats = item.ClearOriginalStats,
                StatBases = ConvertStats(item.StatBases),
                StatFactors = ConvertStats(item.StatFactors),
                StatOffsets = ConvertStats(item.StatOffsets)
            }).ToList();

        library.EnsureDefaults();
        settings.FrameworkPresetLibrary = library;
        settings.FrameworkPresetLibraryMigrated = true;
        settings.EnsureDefaults();
        return true;
    }

    private static EquipmentSettingsProfile ConvertPreset(LillyClothesApparelPreset old, LillyClothesSettings settings)
    {
        var profile = new EquipmentSettingsProfile { Name = old?.Name ?? "기본 설정" };
        if (old != null)
        {
            profile.OverrideDescription = old.OverrideDescription;
            profile.Description = old.CustomDescription ?? string.Empty;
            profile.AppendLabelSuffix = old.AppendLabelSuffix;
            profile.LabelSuffix = old.LabelSuffix ?? string.Empty;
            profile.OverrideStackLimit = old.OverrideStackLimit;
            profile.StackLimit = old.StackLimit;
            profile.ClearOriginalStats = old.ClearOriginalStats;
            profile.StatBases = ConvertStats(old.StatBaseSettings);
            profile.StatFactors = ConvertStats(old.StatFactorSettings);
            profile.StatOffsets = ConvertStats(old.StatOffsetSettings);
            if (old.UseLillyClothesPresetCategory || old.OverrideThingCategories)
            {
                profile.ThingCategoryMode = EquipmentListMode.Replace;
                profile.ThingCategoryDefNames = old.UseLillyClothesPresetCategory
                    ? new List<string> { "LillyClothes_PresetCategory" }
                    : new List<string>(old.ThingCategoryDefNames ?? new List<string>());
            }
            profile.TradeTagMode = old.ReplaceTradeTags ? EquipmentListMode.Replace : EquipmentListMode.Add;
            profile.TradeTags = new List<string>(old.TradeTags ?? new List<string>());
            profile.OverrideCraftingCosts = old.UseCustomCost;
            profile.CraftingCosts = (old.CustomCostMaterials ?? new List<ApparelCostSetting>())
                .Where(item => item != null && !string.IsNullOrWhiteSpace(item.ThingDefName))
                .Select(item => new EquipmentCraftingCost(item.ThingDefName, item.Count)).ToList();
            profile.OverrideRecipeProductCount = old.UseCustomProductCount;
            profile.RecipeProductCount = old.CustomProductCount;
            profile.OverrideRecipeWorkAmount = old.UseCustomWorkAmount;
            profile.RecipeWorkAmount = old.CustomWorkAmount;
            profile.OverrideCostStuffCount = true;
            profile.CostStuffCount = old.UseStuffIngredient ? old.CustomCostStuffCount : 0;
            profile.OverrideStuffCategories = true;
            profile.StuffCategoryDefNames = old.UseStuffIngredient
                ? new List<string>(old.CustomStuffCategoryDefNames ?? new List<string>()) : new List<string>();
            profile.RecipeUserMode = old.RecipeUserMode switch
            {
                LillyClothesPresetRecipeUserMode.Add => EquipmentRecipeUserMode.Add,
                LillyClothesPresetRecipeUserMode.Replace => EquipmentRecipeUserMode.Replace,
                LillyClothesPresetRecipeUserMode.None => EquipmentRecipeUserMode.Replace,
                _ => EquipmentRecipeUserMode.KeepOriginal
            };
            profile.RecipeUserDefNames = old.RecipeUserMode == LillyClothesPresetRecipeUserMode.None
                ? new List<string>() : new List<string>(old.RecipeUserDefNames ?? new List<string>());
            profile.ApparelTagMode = old.ReplaceApparelTags ? EquipmentListMode.Replace : EquipmentListMode.Add;
            profile.ApparelTags = new List<string>(old.ApparelTags ?? new List<string>());
            profile.BodyPartGroupMode = old.ReplaceBodyPartGroups
                ? EquipmentListMode.Replace : EquipmentListMode.KeepOriginal;
            profile.BodyPartGroupDefNames = new List<string>(old.BodyPartGroupDefNames ?? new List<string>());
            profile.ApparelLayerMode = old.ReplaceApparelLayers
                ? EquipmentListMode.Replace : EquipmentListMode.KeepOriginal;
            profile.ApparelLayerDefNames = new List<string>(old.ApparelLayerDefNames ?? new List<string>());
            profile.LayerDrawOrders =
                (old.ManualApparelLayerDrawOrderOverrides ?? new List<LillyClothesApparelLayerDrawOrderOverride>())
                .Where(item => item != null)
                .Select(item => new EquipmentLayerDrawOrderSetting(item.ApparelLayerDefName, item.DrawOrder))
                .ToList();
        }
        profile.RemoveCompColorable = settings?.RemoveCompColorable ?? true;
        profile.HideBaseBodyWhenWorn = settings?.HideBaseBodyWhenWearingLillyClothes ?? false;
        profile.OverrideUseIngredientsForColor = true;
        profile.UseIngredientsForColor = false;
        profile.CustomApparelLayers =
            (settings?.CustomApparelLayers ?? new List<LillyClothesCustomApparelLayerDefinition>())
            .Where(item => item != null)
            .Select(item => new EquipmentCustomApparelLayer
            { DefName = item.DefName, Label = item.Label, DrawOrder = item.DrawOrder }).ToList();
        profile.EnsureDefaults();
        return profile;
    }

    private static List<EquipmentStatValue> ConvertStats(IEnumerable<ApparelPresetStatSetting> entries)
    {
        return (entries ?? Enumerable.Empty<ApparelPresetStatSetting>())
            .Where(item => item != null && !string.IsNullOrWhiteSpace(item.StatDefName))
            .Select(item => new EquipmentStatValue(item.StatDefName)
            {
                Mode = item.Mode switch
                {
                    LillyClothesPresetStatMode.SetValue => EquipmentStatMode.SetValue,
                    LillyClothesPresetStatMode.RemoveOriginal => EquipmentStatMode.RemoveOriginal,
                    _ => EquipmentStatMode.KeepOriginal
                },
                Value = item.Value
            }).ToList();
    }
}
