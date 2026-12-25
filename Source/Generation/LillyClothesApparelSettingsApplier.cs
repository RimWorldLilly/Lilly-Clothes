using System;
using System.Collections.Generic;
using System.Linq;
using System.Reflection;
using RimWorld;
using Verse;

namespace Lilly.Clothes;

internal static class LillyClothesApparelSettingsApplier
{
    private static readonly Dictionary<ThingDef, ApparelDefSnapshot> OriginalDefs = new();
    private static readonly MethodInfo MemberwiseCloneMethod =
        typeof(object).GetMethod("MemberwiseClone", BindingFlags.Instance | BindingFlags.NonPublic);
    private static readonly FieldInfo ThingDefAllRecipesCache =
        typeof(ThingDef).GetField("allRecipesCached", BindingFlags.Instance | BindingFlags.NonPublic);
    private static readonly FieldInfo RecipePremultipliedSmallIngredients =
        typeof(RecipeDef).GetField("premultipliedSmallIngredients", BindingFlags.Instance | BindingFlags.NonPublic);

    public static int Apply(LillyClothesSettings settings, ModContentPack content, out int updatedRecipeCount)
    {
        updatedRecipeCount = 0;
        if (settings == null || content == null)
        {
            return 0;
        }

        settings.EnsureDefaults();
        LillyClothesCustomApparelLayerManager.RegisterAll(settings.CustomApparelLayers, content);
        settings.EnsureTargetAssignments(content);

        List<ThingDef> apparelDefs = DefDatabase<ThingDef>.AllDefsListForReading
            .Where(def => def != null && def.apparel != null && def.modContentPack == content)
            .ToList();

        int updatedApparelCount = 0;
        foreach (ThingDef def in apparelDefs)
        {
            try
            {
                if (!OriginalDefs.TryGetValue(def, out ApparelDefSnapshot snapshot))
                {
                    snapshot = new ApparelDefSnapshot(def);
                    OriginalDefs.Add(def, snapshot);
                }

                snapshot.Restore(def);
                LillyClothesApparelPreset preset = settings.GetPresetFor(def);
                ApplyColorComponentSettings(def, settings);
                ApplyPresetSettings(def, snapshot, preset);
                updatedApparelCount++;
            }
            catch (Exception exception)
            {
                Log.Error("[Lilly-Clothes] 의류 프리셋 적용 실패: " + def.defName + "\n" + exception);
            }
        }

        updatedRecipeCount = UpdateImpliedRecipes(apparelDefs, settings);
        if (updatedApparelCount > 0)
        {
            RefreshWorkTableRecipeCaches();
            if (settings.EnableGeneralLogs)
                Log.Message("[Lilly-Clothes] 프리셋 적용 완료: 의류 " + updatedApparelCount
                    + "개, 자동 제작 레시피 " + updatedRecipeCount + "개");
        }

        return updatedApparelCount;
    }

    public static int RegisterAllApparelRecipes(
        LillyClothesSettings settings,
        ModContentPack content)
    {
        if (settings == null || content == null)
        {
            return 0;
        }

        settings.EnsureDefaults();

        ThingDef workbench = DefDatabase<ThingDef>.GetNamedSilentFail(
            "LillyClothes_TailoringBench");
        if (workbench == null || workbench.modContentPack != content)
        {
            Log.Error("[Lilly-Clothes] 현재 모드의 전용 재봉 작업대를 찾지 못해 전체 레시피 등록을 취소했습니다.");
            return 0;
        }

        List<ThingDef> apparelDefs = DefDatabase<ThingDef>.AllDefsListForReading
            .Where(def => def != null
                && def.apparel != null
                && def.recipeMaker != null
                && def.modContentPack == content)
            .ToList();
        if (apparelDefs.Count == 0)
        {
            return 0;
        }

        HashSet<string> currentApparelDefNames = new(
            apparelDefs.Select(def => def.defName),
            StringComparer.Ordinal);
        settings.DisabledRecipeApparelDefNames.RemoveAll(
            defName => currentApparelDefNames.Contains(defName));

        foreach (ThingDef apparelDef in apparelDefs)
        {
            List<ThingDef> recipeUsers = apparelDef.recipeMaker.recipeUsers == null
                ? new List<ThingDef>()
                : new List<ThingDef>(apparelDef.recipeMaker.recipeUsers);
            if (!recipeUsers.Contains(workbench))
            {
                recipeUsers.Add(workbench);
                apparelDef.recipeMaker.recipeUsers = recipeUsers;
            }
        }

        int updatedRecipeCount = UpdateImpliedRecipes(apparelDefs, settings);
        if (updatedRecipeCount > 0)
        {
            RefreshWorkTableRecipeCaches();
            Log.Message("[Lilly-Clothes] 현재 게임의 전용 재봉 작업대에 전체 의상 레시피를 등록했습니다: "
                + updatedRecipeCount + "개");
        }

        return updatedRecipeCount;
    }

    private static void ApplyPresetSettings(
        ThingDef def,
        ApparelDefSnapshot original,
        LillyClothesApparelPreset preset)
    {
        if (preset == null)
            return;

        if (preset.OverrideDescription)
            def.description = preset.CustomDescription ?? string.Empty;
        if (preset.AppendLabelSuffix && !string.IsNullOrEmpty(preset.LabelSuffix))
            def.label = (original.Label ?? def.defName) + preset.LabelSuffix;
        if (preset.OverrideStackLimit)
            def.stackLimit = Math.Max(1, preset.StackLimit);

        ApplyPresetCraftingSettings(def, original, preset);
        ApplyPresetThingCategories(def, preset);
        ApplyPresetTags(def, preset);
        ApplyPresetApparelProperties(def, preset);
        ApplyPresetRecipeUsers(def, original, preset);
        ApplyPresetStatSettings(def, original, preset);
    }

    private static void ApplyPresetCraftingSettings(
        ThingDef def,
        ApparelDefSnapshot original,
        LillyClothesApparelPreset preset)
    {
        if (def.recipeMaker != null)
        {
            def.recipeMaker.useIngredientsForColor = false;
            def.recipeMaker.productCount = preset.UseCustomProductCount
                ? Math.Max(1, preset.CustomProductCount)
                : original.RecipeProductCount;
            def.recipeMaker.workAmount = preset.UseCustomWorkAmount
                ? Math.Max(1, preset.CustomWorkAmount)
                : original.RecipeWorkAmount;
        }

        if (!preset.UseCustomCost)
            return;

        var costs = new List<ThingDefCountClass>();
        foreach (ApparelCostSetting entry in preset.CustomCostMaterials ?? new List<ApparelCostSetting>())
        {
            if (entry == null || entry.Count <= 0 || string.IsNullOrWhiteSpace(entry.ThingDefName))
                continue;
            ThingDef material = DefDatabase<ThingDef>.GetNamedSilentFail(entry.ThingDefName);
            if (material == null)
            {
                Log.Warning("[Lilly-Clothes] 제작 재료를 찾지 못했습니다: " + entry.ThingDefName
                    + " (" + def.defName + ")");
                continue;
            }
            costs.Add(new ThingDefCountClass(material, entry.Count));
        }

        def.costList = costs;
        def.costListForDifficulty = null;

        var categories = new List<StuffCategoryDef>();
        if (preset.UseStuffIngredient && preset.CustomCostStuffCount > 0)
        {
            foreach (string defName in preset.CustomStuffCategoryDefNames ?? new List<string>())
            {
                StuffCategoryDef category = DefDatabase<StuffCategoryDef>.GetNamedSilentFail(defName);
                if (category != null && !categories.Contains(category))
                    categories.Add(category);
                else if (category == null)
                    Log.Warning("[Lilly-Clothes] Stuff 카테고리를 찾지 못했습니다: " + defName
                        + " (" + def.defName + ")");
            }
        }

        def.stuffCategories = categories;
        def.costStuffCount = preset.UseStuffIngredient
            ? Math.Max(0, preset.CustomCostStuffCount)
            : 0;
        def.stuffCategorySummary = null;
    }

    private static void ApplyPresetThingCategories(ThingDef def, LillyClothesApparelPreset preset)
    {
        if (preset.UseLillyClothesPresetCategory)
        {
            ThingCategoryDef lillyCategory =
                DefDatabase<ThingCategoryDef>.GetNamedSilentFail("LillyClothes_PresetCategory");
            if (lillyCategory != null)
                def.thingCategories = new List<ThingCategoryDef> { lillyCategory };
            else
                Log.Error("[Lilly-Clothes] 전용 ThingCategoryDef를 찾지 못했습니다: LillyClothes_PresetCategory");
            return;
        }

        if (!preset.OverrideThingCategories)
            return;

        var categories = new List<ThingCategoryDef>();
        foreach (string defName in preset.ThingCategoryDefNames ?? new List<string>())
        {
            ThingCategoryDef category = DefDatabase<ThingCategoryDef>.GetNamedSilentFail(defName);
            if (category != null && !categories.Contains(category))
                categories.Add(category);
            else if (category == null)
                Log.Warning("[Lilly-Clothes] ThingCategoryDef를 찾지 못했습니다: " + defName
                    + " (" + def.defName + ")");
        }
        def.thingCategories = categories;
    }

    private static void ApplyPresetTags(ThingDef def, LillyClothesApparelPreset preset)
    {
        if (preset.ReplaceTradeTags)
            def.tradeTags = new List<string>();
        else
            def.tradeTags = def.tradeTags == null
                ? new List<string>()
                : new List<string>(def.tradeTags);

        foreach (string tag in preset.TradeTags ?? new List<string>())
        {
            if (!string.IsNullOrWhiteSpace(tag) && !def.tradeTags.Contains(tag))
                def.tradeTags.Add(tag);
        }

        if (preset.ReplaceApparelTags)
            def.apparel.tags = new List<string>();
        else
            def.apparel.tags = def.apparel.tags == null
                ? new List<string>()
                : new List<string>(def.apparel.tags);

        foreach (string tag in preset.ApparelTags ?? new List<string>())
        {
            if (!string.IsNullOrWhiteSpace(tag) && !def.apparel.tags.Contains(tag))
                def.apparel.tags.Add(tag);
        }
    }

    private static void ApplyPresetApparelProperties(ThingDef def, LillyClothesApparelPreset preset)
    {
        if (preset.ReplaceBodyPartGroups)
        {
            var groups = new List<BodyPartGroupDef>();
            foreach (string defName in preset.BodyPartGroupDefNames ?? new List<string>())
            {
                BodyPartGroupDef group = DefDatabase<BodyPartGroupDef>.GetNamedSilentFail(defName);
                if (group != null && !groups.Contains(group))
                    groups.Add(group);
                else if (group == null)
                    Log.Warning("[Lilly-Clothes] BodyPartGroupDef를 찾지 못했습니다: " + defName
                        + " (" + def.defName + ")");
            }
            def.apparel.bodyPartGroups = groups;
        }

        if (preset.ReplaceApparelLayers)
        {
            var layers = new List<ApparelLayerDef>();
            foreach (string defName in preset.ApparelLayerDefNames ?? new List<string>())
            {
                ApparelLayerDef layer = DefDatabase<ApparelLayerDef>.GetNamedSilentFail(defName);
                if (layer != null && !layers.Contains(layer))
                    layers.Add(layer);
                else if (layer == null)
                    Log.Warning("[Lilly-Clothes] ApparelLayerDef를 찾지 못했습니다: " + defName
                        + " (" + def.defName + ")");
            }

            if (layers.Count > 0)
                def.apparel.layers = layers;
            else
                Log.Warning("[Lilly-Clothes] 유효한 ApparelLayerDef가 없어 원본 레이어를 유지합니다: "
                    + def.defName);
        }

        def.modExtensions ??= new List<DefModExtension>();
        def.modExtensions.RemoveAll(extension =>
            extension is LillyClothesApparelLayerDrawOrderExtension);

        ApparelLayerDef lastLayer = def.apparel.layers?.LastOrDefault();
        LillyClothesApparelLayerDrawOrderOverride drawOverride =
            (preset.ManualApparelLayerDrawOrderOverrides
                ?? new List<LillyClothesApparelLayerDrawOrderOverride>())
            .FirstOrDefault(item => item != null
                && lastLayer != null
                && item.ApparelLayerDefName == lastLayer.defName);
        if (drawOverride != null && lastLayer != null)
        {
            def.modExtensions.Add(new LillyClothesApparelLayerDrawOrderExtension
            {
                ApparelLayerDefName = lastLayer.defName,
                DrawOrder = drawOverride.DrawOrder
            });
        }
    }

    private static void ApplyPresetRecipeUsers(
        ThingDef def,
        ApparelDefSnapshot original,
        LillyClothesApparelPreset preset)
    {
        if (def.recipeMaker == null)
            return;

        List<ThingDef> selected = (preset.RecipeUserDefNames ?? new List<string>())
            .Select(name => DefDatabase<ThingDef>.GetNamedSilentFail(name))
            .Where(item => item != null)
            .Distinct()
            .ToList();

        switch (preset.RecipeUserMode)
        {
            case LillyClothesPresetRecipeUserMode.Add:
                var combined = new List<ThingDef>(original.RecipeUsers ?? new List<ThingDef>());
                foreach (ThingDef table in selected)
                    if (!combined.Contains(table)) combined.Add(table);
                def.recipeMaker.recipeUsers = combined;
                break;
            case LillyClothesPresetRecipeUserMode.Replace:
                def.recipeMaker.recipeUsers = selected;
                break;
            case LillyClothesPresetRecipeUserMode.None:
                def.recipeMaker.recipeUsers = new List<ThingDef>();
                break;
            default:
                def.recipeMaker.recipeUsers = original.RecipeUsers == null
                    ? null
                    : new List<ThingDef>(original.RecipeUsers);
                break;
        }
    }

    private static void ApplyPresetStatSettings(
        ThingDef def,
        ApparelDefSnapshot original,
        LillyClothesApparelPreset preset)
    {
        def.statBases = CloneStatModifiers(original.StatBases);
        def.equippedStatOffsets = CloneStatModifiers(original.EquippedStatOffsets);
        def.modExtensions ??= new List<DefModExtension>();
        def.modExtensions.RemoveAll(extension => extension is LillyClothesApparelStatFactorsExtension);

        if (preset.ClearOriginalStats)
        {
            def.statBases.Clear();
            def.equippedStatOffsets.Clear();
        }

        ApplyPresetStatList(def.statBases, preset.StatBaseSettings, def.defName);
        ApplyPresetStatList(def.equippedStatOffsets, preset.StatOffsetSettings, def.defName);

        List<StatModifier> factors = ApplyPresetFactorList(
            original.ModExtensions, preset, def.defName);
        if (preset.ClearOriginalStats)
            factors = factors.Where(modifier => modifier != null).ToList();
        if (factors.Count > 0)
        {
            def.modExtensions.Add(new LillyClothesApparelStatFactorsExtension
            {
                statFactors = factors
            });
        }
    }

    private static void ApplyPresetStatList(
        List<StatModifier> target,
        IEnumerable<ApparelPresetStatSetting> entries,
        string apparelDefName)
    {
        if (target == null) return;
        foreach (ApparelPresetStatSetting entry in entries ?? Enumerable.Empty<ApparelPresetStatSetting>())
        {
            if (entry == null || string.IsNullOrWhiteSpace(entry.StatDefName)
                || entry.Mode == LillyClothesPresetStatMode.KeepOriginal)
                continue;

            StatDef stat = DefDatabase<StatDef>.GetNamedSilentFail(entry.StatDefName);
            if (stat == null)
            {
                Log.Warning("[Lilly-Clothes] StatDef를 찾지 못했습니다: " + entry.StatDefName
                    + " (" + apparelDefName + ")");
                continue;
            }

            StatModifier existing = target.FirstOrDefault(modifier => modifier != null
                && modifier.stat == stat);
            if (entry.Mode == LillyClothesPresetStatMode.RemoveOriginal)
            {
                target.RemoveAll(modifier => modifier != null && modifier.stat == stat);
            }
            else if (existing != null)
            {
                existing.value = entry.Value;
            }
            else
            {
                target.Add(new StatModifier { stat = stat, value = entry.Value });
            }
        }
    }

    private static List<StatModifier> ApplyPresetFactorList(
        List<DefModExtension> originalExtensions,
        LillyClothesApparelPreset preset,
        string apparelDefName)
    {
        List<StatModifier> factors = new();
        if (!preset.ClearOriginalStats)
        {
            LillyClothesApparelStatFactorsExtension original = originalExtensions?
                .OfType<LillyClothesApparelStatFactorsExtension>().FirstOrDefault();
            if (original?.statFactors != null)
                factors.AddRange(CloneStatModifiers(original.statFactors));
        }

        foreach (ApparelPresetStatSetting entry in preset.StatFactorSettings
            ?? new List<ApparelPresetStatSetting>())
        {
            if (entry == null || string.IsNullOrWhiteSpace(entry.StatDefName)
                || entry.Mode == LillyClothesPresetStatMode.KeepOriginal)
                continue;
            StatDef stat = DefDatabase<StatDef>.GetNamedSilentFail(entry.StatDefName);
            if (stat == null)
            {
                Log.Warning("[Lilly-Clothes] Factor StatDef를 찾지 못했습니다: " + entry.StatDefName
                    + " (" + apparelDefName + ")");
                continue;
            }
            factors.RemoveAll(modifier => modifier != null && modifier.stat == stat);
            if (entry.Mode == LillyClothesPresetStatMode.SetValue)
                factors.Add(new StatModifier { stat = stat, value = entry.Value });
        }
        return factors;
    }

    private static void ApplyColorComponentSettings(
        ThingDef def,
        LillyClothesSettings settings)
    {
        if (!settings.RemoveCompColorable || def.comps == null)
        {
            return;
        }

        // Preserve every other inherited component; remove only CompColorable and subclasses.
        def.comps.RemoveAll(comp => comp?.compClass != null
            && typeof(CompColorable).IsAssignableFrom(comp.compClass));
    }

    private static void ApplyCraftingSettings(
        ThingDef def,
        ApparelDefSnapshot original,
        LillyClothesSettings settings)
    {
        if (def.recipeMaker != null)
        {
            // Keep Stuff requirements but do not transfer ingredient colors to the product.
            def.recipeMaker.useIngredientsForColor = false;
            def.recipeMaker.productCount = settings.UseCustomProductCount
                ? Math.Max(1, settings.CustomProductCount)
                : original.RecipeProductCount;
            def.recipeMaker.workAmount = settings.UseCustomWorkAmount
                ? Math.Max(1, settings.CustomWorkAmount)
                : original.RecipeWorkAmount;
        }

        if (settings.UseCustomCost)
        {
            List<ThingDefCountClass> costs = new();
            foreach (ApparelCostSetting entry in settings.CustomCostMaterials)
            {
                if (entry == null || entry.Count <= 0 || string.IsNullOrWhiteSpace(entry.ThingDefName))
                {
                    continue;
                }

                ThingDef material = DefDatabase<ThingDef>.GetNamedSilentFail(entry.ThingDefName);
                if (material == null)
                {
                    Log.Warning("[Lilly-Clothes] 제작 재료를 찾지 못했습니다: " + entry.ThingDefName
                        + " (" + def.defName + ")");
                    continue;
                }

                costs.Add(new ThingDefCountClass(material, entry.Count));
            }

            // The selected list is the complete fixed-material configuration.
            // An empty list intentionally removes all inherited fixed ingredients.
            def.costList = costs;
            def.costListForDifficulty = null;

            List<StuffCategoryDef> categories = new();
            if (settings.UseStuffIngredient && settings.CustomCostStuffCount > 0)
            {
                foreach (string defName in settings.CustomStuffCategoryDefNames)
                {
                    StuffCategoryDef category = DefDatabase<StuffCategoryDef>.GetNamedSilentFail(defName);
                    if (category != null && !categories.Contains(category))
                    {
                        categories.Add(category);
                    }
                    else if (category == null)
                    {
                        Log.Warning("[Lilly-Clothes] Stuff 카테고리를 찾지 못했습니다: " + defName
                            + " (" + def.defName + ")");
                    }
                }
            }

            // RimWorld 1.7 determines MadeFromStuff from stuffCategories.
            // An empty category list deliberately disables the Stuff ingredient.
            def.stuffCategories = categories;
            def.costStuffCount = settings.UseStuffIngredient
                ? Math.Max(0, settings.CustomCostStuffCount)
                : 0;
            def.stuffCategorySummary = null;
        }
    }

    private static void ApplyStatSettings(
        ThingDef def,
        ApparelDefSnapshot original,
        LillyClothesSettings settings)
    {
        def.statBases = CloneStatModifiers(original.StatBases);
        def.equippedStatOffsets = CloneStatModifiers(original.EquippedStatOffsets);

        ApplyStatList(def.statBases, settings.StatBaseSettings, def.defName);
        ApplyStatList(def.equippedStatOffsets, settings.StatOffsetSettings, def.defName);

        def.modExtensions ??= new List<DefModExtension>();
        def.modExtensions.RemoveAll(extension => extension is LillyClothesApparelStatFactorsExtension);

        List<StatModifier> factors = settings.StatFactorSettings
            .Where(entry => entry != null && entry.Enabled)
            .Select(entry => new StatModifier
            {
                stat = DefDatabase<StatDef>.GetNamedSilentFail(entry.StatDefName),
                value = entry.Value
            })
            .Where(modifier => modifier.stat != null)
            .ToList();

        if (factors.Count > 0)
        {
            def.modExtensions.Add(new LillyClothesApparelStatFactorsExtension
            {
                statFactors = factors
            });
        }
    }

    private static void ApplyStatList(
        List<StatModifier> target,
        IEnumerable<ApparelStatValueSetting> settings,
        string apparelDefName)
    {
        if (target == null)
        {
            target = new List<StatModifier>();
        }

        foreach (ApparelStatValueSetting entry in settings.Where(entry => entry != null && entry.Enabled))
        {
            StatDef stat = DefDatabase<StatDef>.GetNamedSilentFail(entry.StatDefName);
            if (stat == null)
            {
                Log.Warning("[Lilly-Clothes] StatDef를 찾지 못했습니다: " + entry.StatDefName
                    + " (" + apparelDefName + ")");
                continue;
            }

            StatModifier existing = target.FirstOrDefault(modifier => modifier != null && modifier.stat == stat);
            if (existing != null)
            {
                existing.value = entry.Value;
            }
            else
            {
                target.Add(new StatModifier { stat = stat, value = entry.Value });
            }
        }
    }

    private static int UpdateImpliedRecipes(List<ThingDef> apparelDefs, LillyClothesSettings settings)
    {
        int updatedCount = 0;
        foreach (ThingDef apparelDef in apparelDefs)
        {
            if (apparelDef?.recipeMaker == null)
            {
                continue;
            }

            string recipeName = "Make_" + apparelDef.defName;
            List<RecipeDef> recipes = DefDatabase<RecipeDef>.AllDefsListForReading
                .Where(recipe => recipe != null
                    && (recipe.defName == recipeName
                        || recipe.defName.StartsWith(recipeName + "Bulk", StringComparison.Ordinal))
                    && recipe.products != null
                    && recipe.products.Any(product => product != null && product.thingDef == apparelDef))
                .ToList();

            foreach (RecipeDef recipe in recipes)
            {
                try
                {
                    int adjustedCount = Math.Max(1, recipe.adjustedCount);
                    recipe.products.Clear();
                    recipe.products.Add(new ThingDefCountClass(
                        apparelDef,
                        apparelDef.recipeMaker.productCount * adjustedCount));

                    recipe.fixedIngredientFilter = new ThingFilter();
                    recipe.productHasIngredientStuff = false;
                    RecipeDefGenerator.SetIngredients(recipe, apparelDef, adjustedCount);
                    recipe.useIngredientsForColor = apparelDef.recipeMaker.useIngredientsForColor;
                    recipe.regenerateOnDifficultyChange = apparelDef.costListForDifficulty != null;
                    recipe.workAmount = apparelDef.recipeMaker.workAmount * adjustedCount;
                    if (adjustedCount != 1 && recipe.workAmount < 0f)
                    {
                        recipe.workAmount = recipe.WorkAmountTotal(null) * adjustedCount;
                    }

                    recipe.defaultIngredientFilter = apparelDef.recipeMaker.defaultIngredientFilter;

                    // These implied recipes were already resolved during game startup.
                    // Re-resolve after replacing their IngredientCount and filters so that
                    // a null maker default filter is rebuilt from fixedIngredientFilter.
                    // Bill's constructor copies defaultIngredientFilter and cannot accept null.
                    recipe.ResolveReferences();

                    recipe.recipeUsers = settings.DisabledRecipeApparelDefNames.Contains(apparelDef.defName)
                        ? new List<ThingDef>()
                        : apparelDef.recipeMaker.recipeUsers == null
                            ? null
                            : new List<ThingDef>(apparelDef.recipeMaker.recipeUsers);
                    if (RecipePremultipliedSmallIngredients != null)
                    {
                        RecipePremultipliedSmallIngredients.SetValue(recipe, null);
                    }

                    updatedCount++;
                }
                catch (Exception exception)
                {
                    Log.Error("[Lilly-Clothes] 자동 제작 레시피 갱신 실패: " + recipe.defName + "\n" + exception);
                }
            }
        }

        return updatedCount;
    }

    private static void RefreshWorkTableRecipeCaches()
    {
        if (ThingDefAllRecipesCache == null)
        {
            return;
        }

        foreach (ThingDef def in DefDatabase<ThingDef>.AllDefsListForReading)
        {
            if (def != null && def.IsWorkTable)
            {
                ThingDefAllRecipesCache.SetValue(def, null);
            }
        }
    }

    private static List<StatModifier> CloneStatModifiers(List<StatModifier> source)
    {
        if (source == null)
        {
            return new List<StatModifier>();
        }

        return source.Select(modifier => modifier == null
            ? null
            : new StatModifier { stat = modifier.stat, value = modifier.value }).ToList();
    }

    private sealed class ApparelDefSnapshot
    {
        private readonly string label;
        private readonly string description;
        private readonly int stackLimit;
        private readonly List<string> tradeTags;
        private readonly List<ThingCategoryDef> thingCategories;
        private readonly List<string> apparelTags;
        private readonly List<BodyPartGroupDef> bodyPartGroups;
        private readonly List<ApparelLayerDef> apparelLayers;
        private readonly List<ThingDef> recipeUsers;
        private readonly List<CompProperties> comps;
        private readonly List<ThingDefCountClass> costList;
        private readonly CostListForDifficulty costListForDifficulty;
        private readonly int costStuffCount;
        private readonly List<StuffCategoryDef> stuffCategories;
        private readonly string stuffCategorySummary;

        public readonly List<StatModifier> StatBases;
        public readonly List<StatModifier> EquippedStatOffsets;
        public readonly List<DefModExtension> ModExtensions;
        public readonly int RecipeProductCount;
        public readonly int RecipeWorkAmount;
        public readonly List<ThingDef> RecipeUsers => recipeUsers;

        public string Label => label;

        public ApparelDefSnapshot(ThingDef def)
        {
            label = def.label;
            description = def.description;
            stackLimit = def.stackLimit;
            tradeTags = def.tradeTags == null ? null : new List<string>(def.tradeTags);
            thingCategories = def.thingCategories == null
                ? null : new List<ThingCategoryDef>(def.thingCategories);
            apparelTags = def.apparel.tags == null ? null : new List<string>(def.apparel.tags);
            bodyPartGroups = def.apparel.bodyPartGroups == null
                ? null : new List<BodyPartGroupDef>(def.apparel.bodyPartGroups);
            apparelLayers = def.apparel.layers == null
                ? null : new List<ApparelLayerDef>(def.apparel.layers);
            recipeUsers = def.recipeMaker?.recipeUsers == null
                ? null : new List<ThingDef>(def.recipeMaker.recipeUsers);
            costList = CloneCostList(def.costList);
            costListForDifficulty = CloneCostListForDifficulty(def.costListForDifficulty);
            costStuffCount = def.costStuffCount;
            stuffCategories = def.stuffCategories == null
                ? new List<StuffCategoryDef>()
                : new List<StuffCategoryDef>(def.stuffCategories);
            stuffCategorySummary = def.stuffCategorySummary;
            comps = def.comps == null ? null : new List<CompProperties>(def.comps);
            StatBases = CloneStatModifiers(def.statBases);
            EquippedStatOffsets = CloneStatModifiers(def.equippedStatOffsets);
            ModExtensions = CloneModExtensions(def.modExtensions);
            RecipeProductCount = def.recipeMaker?.productCount ?? 1;
            RecipeWorkAmount = def.recipeMaker?.workAmount ?? -1;
        }

        public void Restore(ThingDef def)
        {
            def.label = label;
            def.description = description;
            def.stackLimit = stackLimit;
            def.tradeTags = tradeTags == null ? null : new List<string>(tradeTags);
            def.thingCategories = thingCategories == null
                ? null : new List<ThingCategoryDef>(thingCategories);
            def.apparel.tags = apparelTags == null ? null : new List<string>(apparelTags);
            def.apparel.bodyPartGroups = bodyPartGroups == null
                ? null : new List<BodyPartGroupDef>(bodyPartGroups);
            def.apparel.layers = apparelLayers == null
                ? null : new List<ApparelLayerDef>(apparelLayers);
            def.costList = CloneCostList(costList);
            def.costListForDifficulty = CloneCostListForDifficulty(costListForDifficulty);
            def.costStuffCount = costStuffCount;
            def.stuffCategories = new List<StuffCategoryDef>(stuffCategories);
            def.stuffCategorySummary = stuffCategorySummary;
            def.comps = comps == null ? null : new List<CompProperties>(comps);
            def.statBases = CloneStatModifiers(StatBases);
            def.equippedStatOffsets = CloneStatModifiers(EquippedStatOffsets);
            def.modExtensions = CloneModExtensions(ModExtensions);
            if (def.recipeMaker != null)
            {
                def.recipeMaker.productCount = RecipeProductCount;
                def.recipeMaker.workAmount = RecipeWorkAmount;
                def.recipeMaker.recipeUsers = recipeUsers == null
                    ? null : new List<ThingDef>(recipeUsers);
            }
        }
    }

    private static List<DefModExtension> CloneModExtensions(List<DefModExtension> source)
    {
        if (source == null) return null;
        var result = new List<DefModExtension>(source.Count);
        foreach (DefModExtension extension in source)
        {
            if (extension is LillyClothesApparelStatFactorsExtension factors)
            {
                result.Add(new LillyClothesApparelStatFactorsExtension
                {
                    statFactors = CloneStatModifiers(factors.statFactors)
                });
            }
            else if (extension is LillyClothesApparelLayerDrawOrderExtension drawOrder)
            {
                result.Add(new LillyClothesApparelLayerDrawOrderExtension
                {
                    ApparelLayerDefName = drawOrder.ApparelLayerDefName,
                    DrawOrder = drawOrder.DrawOrder
                });
            }
            else
            {
                result.Add(extension);
            }
        }
        return result;
    }

    private static List<ThingDefCountClass> CloneCostList(List<ThingDefCountClass> source)
    {
        if (source == null)
        {
            return null;
        }

        return source.Select(entry => entry == null
            ? null
            : new ThingDefCountClass(entry.thingDef, entry.count) { stuff = entry.stuff }).ToList();
    }

    private static CostListForDifficulty CloneCostListForDifficulty(CostListForDifficulty source)
    {
        if (source == null)
        {
            return null;
        }

        var clone = (CostListForDifficulty)MemberwiseCloneMethod.Invoke(source, null);
        clone.costList = CloneCostList(source.costList);
        return clone;
    }
}