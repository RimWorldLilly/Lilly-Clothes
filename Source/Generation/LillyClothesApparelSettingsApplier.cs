using System;
using System.Collections.Generic;
using System.Linq;
using System.Reflection;

using Lilly.Framework.Application;
using Lilly.Framework.Defs;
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
        LillyClothesSettings settings, ModContentPack content,
        out int addedBillCount, out int workbenchCount, out int existingBillCount,
        out int repeatFallbackBillCount, out int skippedBillCount)
    {
        addedBillCount = 0;
        workbenchCount = 0;
        existingBillCount = 0;
        repeatFallbackBillCount = 0;
        skippedBillCount = 0;
        if (settings == null || content == null) return 0;
        settings.EnsureDefaults();

        ThingDef workbench = DefDatabase<ThingDef>.GetNamedSilentFail("LillyClothes_TailoringBench");
        if (workbench == null || workbench.modContentPack != content)
        {
            Log.Error("[Lilly-Clothes] 현재 모드의 전용 재봉 작업대를 찾지 못해 전체 등록을 취소했습니다.");
            return 0;
        }

        List<ThingDef> apparelDefs = DefDatabase<ThingDef>.AllDefsListForReading
            .Where(def => def != null && def.apparel != null
                && def.recipeMaker != null && def.modContentPack == content).ToList();
        if (apparelDefs.Count == 0) return 0;

        HashSet<string> currentNames = new(apparelDefs.Select(def => def.defName), StringComparer.Ordinal);
        settings.DisabledRecipeApparelDefNames.RemoveAll(name => currentNames.Contains(name));
        foreach (ThingDef apparelDef in apparelDefs)
        {
            List<ThingDef> users = apparelDef.recipeMaker.recipeUsers == null
                ? new List<ThingDef>() : new List<ThingDef>(apparelDef.recipeMaker.recipeUsers);
            if (!users.Contains(workbench))
            {
                users.Add(workbench);
                apparelDef.recipeMaker.recipeUsers = users;
            }
        }

        int updatedRecipeCount = UpdateImpliedRecipes(apparelDefs, settings);
        if (updatedRecipeCount <= 0) return updatedRecipeCount;
        RefreshWorkTableRecipeCaches();

        List<RecipeDef> recipes = DefDatabase<RecipeDef>.AllDefsListForReading
            .Where(recipe => recipe != null && recipe.modContentPack == content
                && recipe.recipeUsers != null && recipe.recipeUsers.Contains(workbench)
                && recipe.products != null
                && recipe.products.Any(product => product != null && product.thingDef != null
                    && product.thingDef.apparel != null && product.thingDef.modContentPack == content))
            .ToList();

        if (Current.Game?.Maps != null)
        {
            foreach (Map map in Current.Game.Maps)
            {
                List<Building_WorkTable> tables = map.listerBuildings
                    .AllBuildingsColonistOfDef(workbench).OfType<Building_WorkTable>().ToList();
                workbenchCount += tables.Count;
                HashSet<RecipeDef> recipeSet = new(recipes);
                foreach (Building_WorkTable table in tables)
                {
                    if (table?.BillStack == null) continue;

                    // Preserve existing Bills and automatically create no more than
                    // the vanilla Bill limit of Lilly-Clothes Bills on each bench.
                    // Remaining enabled recipes stay available through the Add Bill menu.
                    int ownedBillCount = table.BillStack.Bills.Count(existing =>
                        existing != null && recipeSet.Contains(existing.recipe));

                    foreach (RecipeDef recipe in recipes)
                    {
                        try
                        {
                            if (table.BillStack.Bills.Any(existing =>
                                existing != null && existing.recipe == recipe))
                            {
                                existingBillCount++;
                                continue;
                            }

                            if (ownedBillCount >= BillStack.MaxCount)
                            {
                                skippedBillCount++;
                                continue;
                            }

                            Bill bill = recipe.MakeNewBill();
                            if (bill is not Bill_Production productionBill)
                            {
                                skippedBillCount++;
                                continue;
                            }

                            if (ApplyBulkRecipeBillPolicy(productionBill, settings))
                                repeatFallbackBillCount++;
                            table.BillStack.AddBill(productionBill);
                            addedBillCount++;
                            ownedBillCount++;
                        }
                        catch (Exception exception)
                        {
                            skippedBillCount++;
                            Log.Error("[Lilly-Clothes] 전체 레시피 Bill 생성 실패: "
                                + recipe.defName + " / " + table.Label + "\n" + exception);
                        }
                    }
                }
            }
        }

        Log.Message("[Lilly-Clothes] 전체 등록: RecipeDef " + updatedRecipeCount
            + "개, 작업대 " + workbenchCount + "개, 신규 Bill " + addedBillCount
            + "개, 기존 Bill " + existingBillCount + "개 보존, TargetCount 대체 "
            + repeatFallbackBillCount + "개, 미지원 " + skippedBillCount + "개.");
        return updatedRecipeCount;
    }

    public static void RemoveAllApparelRecipesFromWorkbenches(
        LillyClothesSettings settings,
        ModContentPack content,
        out int disabledRecipeCount,
        out int removedBillCount,
        out int workbenchCount)
    {
        disabledRecipeCount = 0;
        removedBillCount = 0;
        workbenchCount = 0;
        if (settings == null || content == null)
            return;

        settings.EnsureDefaults();
        List<ThingDef> apparelDefs = DefDatabase<ThingDef>.AllDefsListForReading
            .Where(def => def != null && def.apparel != null
                && def.recipeMaker != null && def.modContentPack == content)
            .ToList();
        if (apparelDefs.Count == 0)
            return;

        // Persist the disabled state so removed recipes do not return after loading a save.
        HashSet<string> allOwnApparelNames = new(
            apparelDefs.Select(def => def.defName), StringComparer.Ordinal);
        foreach (string defName in allOwnApparelNames)
        {
            if (!settings.DisabledRecipeApparelDefNames.Contains(defName))
                settings.DisabledRecipeApparelDefNames.Add(defName);
        }

        // Keep each apparel Def's allowed worktables intact. DisabledRecipeApparelDefNames
        // suppresses the generated RecipeDefs without destroying the source recipeMaker list.
        disabledRecipeCount = UpdateImpliedRecipes(apparelDefs, settings);
        RefreshWorkTableRecipeCaches();

        HashSet<RecipeDef> ownedRecipes = new(
            DefDatabase<RecipeDef>.AllDefsListForReading.Where(recipe =>
                recipe != null
                && recipe.products != null
                && recipe.products.Any(product =>
                    product?.thingDef?.apparel != null
                    && product.thingDef.modContentPack == content)
                && !recipe.products.Any(product =>
                    product?.thingDef?.apparel != null
                    && product.thingDef.modContentPack != content)));

        if (Current.Game?.Maps != null)
        {
            foreach (Map map in Current.Game.Maps)
            {
                if (map?.listerBuildings == null)
                    continue;

                foreach (Building_WorkTable table
                    in map.listerBuildings.AllBuildingsColonistOfClass<Building_WorkTable>())
                {
                    if (table?.BillStack == null)
                        continue;

                    workbenchCount++;
                    List<Bill> billsToRemove = table.BillStack.Bills
                        .Where(bill => bill != null && ownedRecipes.Contains(bill.recipe))
                        .ToList();
                    foreach (Bill bill in billsToRemove)
                    {
                        table.BillStack.Delete(bill);
                        removedBillCount++;
                    }
                }
            }
        }

        Log.Message("[Lilly-Clothes] 전체 작업대 레시피 제거: 비활성 레시피 "
            + disabledRecipeCount + "개, 작업대 " + workbenchCount
            + "개, 제거 Bill " + removedBillCount + "개.");
    }

    public static bool RegisterApparelRecipesOnWorkbench(
        Building_WorkTable table,
        LillyClothesSettings settings,
        ModContentPack content,
        out int recipeCount,
        out int removedBillCount,
        out int addedBillCount,
        out int repeatFallbackBillCount,
        out int skippedBillCount)
    {
        recipeCount = 0;
        removedBillCount = 0;
        addedBillCount = 0;
        repeatFallbackBillCount = 0;
        skippedBillCount = 0;

        if (table == null
            || !table.Spawned
            || table.def == null
            || table.def.defName != "LillyClothes_TailoringBench"
            || table.def.modContentPack != content
            || table.Faction != Faction.OfPlayer
            || table.BillStack == null
            || settings == null
            || content == null)
        {
            return false;
        }

        settings.EnsureDefaults();
        List<ThingDef> apparelDefs = DefDatabase<ThingDef>.AllDefsListForReading
            .Where(def => def != null
                && def.apparel != null
                && def.recipeMaker != null
                && def.modContentPack == content)
            .ToList();
        if (apparelDefs.Count == 0)
            return true;

        UpdateImpliedRecipes(apparelDefs, settings);
        RefreshWorkTableRecipeCaches();

        // Include disabled apparel recipes in the removal set so stale Bills cannot
        // survive a refresh after the user has unchecked an apparel in settings.
        HashSet<RecipeDef> ownedRecipes = new(
            DefDatabase<RecipeDef>.AllDefsListForReading.Where(recipe =>
                recipe != null
                && recipe.modContentPack == content
                && recipe.products != null
                && recipe.products.Any(product => product?.thingDef?.apparel != null
                    && product.thingDef.modContentPack == content)));

        List<RecipeDef> activeRecipes = ownedRecipes
            .Where(recipe => recipe.recipeUsers == null || recipe.recipeUsers.Contains(table.def))
            .OrderBy(recipe => recipe.defName, StringComparer.Ordinal)
            .ToList();
        recipeCount = activeRecipes.Count;

        // Delete all old Lilly-Clothes Bills for this bench first. Bills belonging
        // to other mods and every other workbench remain untouched.
        List<Bill> oldBills = table.BillStack.Bills
            .Where(bill => bill != null && ownedRecipes.Contains(bill.recipe))
            .ToList();
        foreach (Bill oldBill in oldBills)
        {
            table.BillStack.Delete(oldBill);
            removedBillCount++;
        }

        foreach (RecipeDef recipe in activeRecipes)
        {
            if (addedBillCount >= BillStack.MaxCount)
            {
                skippedBillCount++;
                continue;
            }

            try
            {
                Bill bill = recipe.MakeNewBill();
                if (bill is not Bill_Production productionBill)
                {
                    skippedBillCount++;
                    continue;
                }

                if (ApplyBulkRecipeBillPolicy(productionBill, settings))
                    repeatFallbackBillCount++;

                table.BillStack.AddBill(productionBill);
                addedBillCount++;
            }
            catch (Exception exception)
            {
                skippedBillCount++;
                Log.Error("[Lilly-Clothes] 재봉 작업대 레시피 재등록 실패: "
                    + recipe.defName + "\n" + exception);
            }
        }

        Log.Message("[Lilly-Clothes] 작업대별 레시피 갱신: " + table.Label
            + ", 활성 레시피 " + recipeCount
            + "개, 기존 Bill 제거 " + removedBillCount
            + "개, 신규 Bill " + addedBillCount
            + "개, TargetCount 대체 " + repeatFallbackBillCount
            + "개, 자동 등록 제한/오류로 보류·건너뜀 " + skippedBillCount + "개.");
        return true;
    }

    internal static bool ApplyBulkRecipeBillPolicy(
        Bill_Production bill,
        LillyClothesSettings settings)
    {
        if (bill == null || settings == null)
            return false;

        bill.includeEquipped = settings.BulkRecipeBillIncludeEquipped;

        int count = Math.Max(1, Math.Min(999999, settings.BulkRecipeBillCount));
        bill.pauseWhenSatisfied = false;

        switch (settings.BulkRecipeBillMode)
        {
            case LillyClothesBulkRecipeBillMode.Forever:
                bill.repeatMode = BillRepeatModeDefOf.Forever;
                return false;

            case LillyClothesBulkRecipeBillMode.RepeatCount:
                bill.repeatMode = BillRepeatModeDefOf.RepeatCount;
                bill.repeatCount = count;
                return false;

            case LillyClothesBulkRecipeBillMode.TargetCount:
            default:
                if (bill.recipe != null && bill.recipe.WorkerCounter.CanCountProducts(bill))
                {
                    bill.repeatMode = BillRepeatModeDefOf.TargetCount;
                    bill.targetCount = count;
                    return false;
                }

                bill.repeatMode = BillRepeatModeDefOf.RepeatCount;
                bill.repeatCount = count;
                return true;
        }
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
            // 상위 카테고리가 아니라 레이어 기준 하위 카테고리(의류/악세사리)를 쓴다.
            ThingCategoryDef lillyCategory = GetLillySubcategory(def);
            if (lillyCategory != null)
                def.thingCategories = new List<ThingCategoryDef> { lillyCategory };
            else
                Log.Error("[Lilly-Clothes] 전용 ThingCategoryDef를 찾지 못했습니다: "
                    + "LillyClothes_PresetCategory_Clothing / _Accessory");
            return;
        }

        if (!preset.OverrideThingCategories)
            return;

        var categories = new List<ThingCategoryDef>();
        foreach (string defName in preset.ThingCategoryDefNames ?? new List<string>())
        {
            ThingCategoryDef category = defName == "LillyClothes_PresetCategory"
                ? GetLillySubcategory(def)
                : DefDatabase<ThingCategoryDef>.GetNamedSilentFail(defName);
            if (category != null && !categories.Contains(category))
                categories.Add(category);
            else if (category == null)
                Log.Warning("[Lilly-Clothes] ThingCategoryDef를 찾지 못했습니다: " + defName
                    + " (" + def.defName + ")");
        }
        def.thingCategories = categories;
    }

    private static ThingCategoryDef GetLillySubcategory(ThingDef def)
    {
        // 모자·머리 장식(*Overhead), 안경·마스크·귀걸이(*EyeCover),
        // 옷 장식품(Layer_Belt)은 악세사리, 그 외(Outer/Top/Bottom)는 의류.
        bool accessory = def.apparel?.layers != null && def.apparel.layers.Any(layer =>
            layer != null && (EquipmentApparelLayerUtility.IsHeadAttachedLayer(layer)
                || layer.defName == "LillyClothes_Layer_Belt"));
        return DefDatabase<ThingCategoryDef>.GetNamedSilentFail(accessory
            ? "LillyClothes_PresetCategory_Accessory"
            : "LillyClothes_PresetCategory_Clothing");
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
        EquipmentApparelLayerDrawOrderExtension existingSharedDrawOrder =
            def.GetModExtension<EquipmentApparelLayerDrawOrderExtension>();
        List<EquipmentApparelLayerDrawOrderOverride> sharedOverrides =
            (existingSharedDrawOrder?.Overrides ?? new List<EquipmentApparelLayerDrawOrderOverride>())
            .Where(item => item != null)
            .Select(item => new EquipmentApparelLayerDrawOrderOverride
            {
                ApparelLayerDefName = item.ApparelLayerDefName,
                DrawOrder = item.DrawOrder
            }).ToList();

        ApparelLayerDef lastLayer = def.apparel.layers?.LastOrDefault();
        LillyClothesApparelLayerDrawOrderOverride drawOverride =
            (preset.ManualApparelLayerDrawOrderOverrides
                ?? new List<LillyClothesApparelLayerDrawOrderOverride>())
            .FirstOrDefault(item => item != null
                && lastLayer != null
                && item.ApparelLayerDefName == lastLayer.defName);
        if (drawOverride != null && lastLayer != null)
        {
            // Replace only this preset's last-layer entry; keep unrelated Framework overrides.
            sharedOverrides.RemoveAll(item => string.Equals(
                item.ApparelLayerDefName, lastLayer.defName, StringComparison.Ordinal));
            sharedOverrides.Add(new EquipmentApparelLayerDrawOrderOverride
            {
                ApparelLayerDefName = lastLayer.defName,
                DrawOrder = drawOverride.DrawOrder
            });
        }

        def.modExtensions.RemoveAll(extension =>
            extension is LillyClothesApparelLayerDrawOrderExtension
            || extension is EquipmentApparelLayerDrawOrderExtension);
        if (sharedOverrides.Count > 0)
        {
            def.modExtensions.Add(new EquipmentApparelLayerDrawOrderExtension
            {
                Overrides = sharedOverrides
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
        if (def.comps == null || settings.IsApparelColorable(def.defName))
            return;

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
        List<ThingDef> targets = (apparelDefs ?? new List<ThingDef>())
            .Where(def => def != null && def.apparel != null)
            .Distinct().ToList();
        if (targets.Count == 0)
            return 0;

        // Build the implied-recipe index in one pass. The previous implementation
        // scanned every RecipeDef once for every apparel Def (O(apparel × recipes)).
        HashSet<ThingDef> targetSet = new(targets);
        Dictionary<ThingDef, List<RecipeDef>> recipesByApparel = new();
        foreach (RecipeDef recipe in DefDatabase<RecipeDef>.AllDefsListForReading)
        {
            if (recipe?.products == null || string.IsNullOrEmpty(recipe.defName))
                continue;

            ThingDef matchedApparel = null;
            foreach (ThingDefCountClass product in recipe.products)
            {
                ThingDef candidate = product?.thingDef;
                if (candidate == null || !targetSet.Contains(candidate))
                    continue;

                string recipeName = "Make_" + candidate.defName;
                if (recipe.defName == recipeName
                    || recipe.defName.StartsWith(recipeName + "Bulk", StringComparison.Ordinal))
                {
                    matchedApparel = candidate;
                    break;
                }
            }

            if (matchedApparel == null)
                continue;

            if (!recipesByApparel.TryGetValue(matchedApparel, out List<RecipeDef> matchedRecipes))
            {
                matchedRecipes = new List<RecipeDef>();
                recipesByApparel.Add(matchedApparel, matchedRecipes);
            }
            if (!matchedRecipes.Contains(recipe))
                matchedRecipes.Add(recipe);
        }

        foreach (ThingDef apparelDef in targets)
        {
            if (apparelDef.recipeMaker == null
                || !recipesByApparel.TryGetValue(apparelDef, out List<RecipeDef> recipes))
                continue;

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
        public List<ThingDef> RecipeUsers => recipeUsers;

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
                // Keep compatibility with legacy extensions already present on loaded Defs.
                result.Add(new LillyClothesApparelLayerDrawOrderExtension
                {
                    ApparelLayerDefName = drawOrder.ApparelLayerDefName,
                    DrawOrder = drawOrder.DrawOrder
                });
            }
            else if (extension is EquipmentApparelLayerDrawOrderExtension sharedDrawOrder)
            {
                result.Add(new EquipmentApparelLayerDrawOrderExtension
                {
                    Overrides = (sharedDrawOrder.Overrides ?? new List<EquipmentApparelLayerDrawOrderOverride>())
                        .Where(item => item != null)
                        .Select(item => new EquipmentApparelLayerDrawOrderOverride
                        {
                            ApparelLayerDefName = item.ApparelLayerDefName,
                            DrawOrder = item.DrawOrder
                        }).ToList()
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
