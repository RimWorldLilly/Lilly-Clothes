using System;
using System.Collections.Generic;
using System.Globalization;
using System.Linq;
using RimWorld;
using UnityEngine;
using Verse;

namespace Lilly.Clothes;

public sealed class ApparelSettingsWindow : Window
{
    private enum SettingsTab
    {
        Crafting,
        Stats
    }

    private readonly LillyClothesMod mod;
    private readonly LillyClothesSettings settings;
    private SettingsTab selectedTab;
    private Vector2 craftingScroll;
    private Vector2 statScroll;
    private string statSearch = string.Empty;
    private string productCountBuffer = string.Empty;
    private string workAmountBuffer = string.Empty;
    private string stuffCountBuffer = string.Empty;
    private readonly Dictionary<string, string> materialCountBuffers = new(StringComparer.Ordinal);
    private readonly Dictionary<string, string> statValueBuffers = new(StringComparer.Ordinal);
    private List<ThingDef> availableMaterials;
    private List<StuffCategoryDef> availableStuffCategories;
    private List<StatDef> availableStats;

    public ApparelSettingsWindow(LillyClothesMod mod)
    {
        this.mod = mod;
        settings = LillyClothesMod.Settings;
        settings.EnsureDefaults();

        forcePause = false;
        absorbInputAroundWindow = true;
        closeOnClickedOutside = false;
        doCloseX = true;
        doCloseButton = false;
        draggable = false;
        resizeable = false;
        preventCameraMotion = true;
    }

    public override Vector2 InitialSize =>
        new(Mathf.Max(900f, global::Verse.UI.screenWidth * 0.92f),
            Mathf.Max(650f, global::Verse.UI.screenHeight * 0.88f));

    protected override float Margin => 0f;

    public override void DoWindowContents(Rect inRect)
    {
        Widgets.DrawMenuSection(inRect);
        Rect content = inRect.ContractedBy(10f);

        Widgets.Label(new Rect(content.x, content.y, content.width, 28f),
            "LillyClothes_ApparelSettingsTitle".Translate());

        float tabY = content.y + 30f;
        float tabWidth = 150f;
        if (Widgets.ButtonText(new Rect(content.x, tabY, tabWidth, 28f),
            "LillyClothes_CraftingTab".Translate(), selectedTab == SettingsTab.Crafting))
        {
            selectedTab = SettingsTab.Crafting;
        }

        if (Widgets.ButtonText(new Rect(content.x + tabWidth + 4f, tabY, tabWidth, 28f),
            "LillyClothes_StatsTab".Translate(), selectedTab == SettingsTab.Stats))
        {
            selectedTab = SettingsTab.Stats;
        }

        Rect body = new(content.x, tabY + 34f, content.width, content.height - 76f);
        if (selectedTab == SettingsTab.Crafting)
        {
            DrawCraftingTab(body);
        }
        else
        {
            DrawStatsTab(body);
        }

        Rect applyRect = new(content.xMax - 170f, content.yMax - 31f, 170f, 28f);
        if (Widgets.ButtonText(applyRect, "LillyClothes_ApplySettings".Translate()))
        {
            ApplySettings();
        }

        Rect closeRect = new(applyRect.x - 104f, applyRect.y, 98f, 28f);
        if (Widgets.ButtonText(closeRect, "CloseButton".Translate()))
        {
            Close();
        }
    }

    private void DrawCraftingTab(Rect rect)
    {
        float contentWidth = Mathf.Max(0f, rect.width - 18f);
        float estimatedHeight = 360f
            + settings.CustomCostMaterials.Count * 32f
            + GetAvailableStuffCategories().Count * 25f;
        Rect viewRect = new(0f, 0f, contentWidth, Mathf.Max(rect.height, estimatedHeight));

        Widgets.BeginScrollView(rect, ref craftingScroll, viewRect);
        float y = 0f;

        DrawSettingHeader(viewRect.width, ref y, "LillyClothes_ProductQuantityHeader");
        DrawToggle(viewRect.width, ref y, "LillyClothes_UseCustomProductCount",
            ref settings.UseCustomProductCount);
        if (settings.UseCustomProductCount)
        {
            DrawIntegerInput(viewRect.width, ref y, "LillyClothes_ProductCount",
                ref productCountBuffer, settings.CustomProductCount, value => settings.CustomProductCount = Math.Max(1, value));
        }
        else
        {
            DrawHint(viewRect.width, ref y, "LillyClothes_ProductCountInherited");
        }

        DrawToggle(viewRect.width, ref y, "LillyClothes_UseCustomWorkAmount",
            ref settings.UseCustomWorkAmount);
        if (settings.UseCustomWorkAmount)
        {
            DrawIntegerInput(viewRect.width, ref y, "LillyClothes_WorkAmount",
                ref workAmountBuffer, settings.CustomWorkAmount, value => settings.CustomWorkAmount = Math.Max(1, value));
        }

        DrawDivider(viewRect.width, ref y);
        DrawSettingHeader(viewRect.width, ref y, "LillyClothes_FixedCostHeader");
        DrawToggle(viewRect.width, ref y, "LillyClothes_UseCustomCost",
            ref settings.UseCustomCost);
        if (settings.UseCustomCost)
        {
            Widgets.Label(new Rect(0f, y, viewRect.width, 24f),
                "LillyClothes_FixedCostDescription".Translate());
            y += 26f;

            for (int i = 0; i < settings.CustomCostMaterials.Count; i++)
            {
                ApparelCostSetting entry = settings.CustomCostMaterials[i];
                if (entry == null)
                {
                    continue;
                }

                DrawCostEntry(viewRect.width, ref y, i, entry);
            }

            if (Widgets.ButtonText(new Rect(0f, y, 150f, 27f),
                "LillyClothes_AddMaterial".Translate()))
            {
                ShowCostMaterialMenu(null);
            }
            y += 32f;
        }
        else
        {
            DrawHint(viewRect.width, ref y, "LillyClothes_KeepOriginalCost");
        }

        DrawDivider(viewRect.width, ref y);
        DrawSettingHeader(viewRect.width, ref y, "LillyClothes_StuffSettingsHeader");
        DrawToggle(viewRect.width, ref y, "LillyClothes_UseCustomStuffCount",
            ref settings.UseCustomCostStuffCount);
        if (settings.UseCustomCostStuffCount)
        {
            DrawIntegerInput(viewRect.width, ref y, "LillyClothes_StuffCount",
                ref stuffCountBuffer, settings.CustomCostStuffCount,
                value => settings.CustomCostStuffCount = Math.Max(0, value));
        }
        DrawToggle(viewRect.width, ref y, "LillyClothes_UseCustomStuffCategories",
            ref settings.UseCustomStuffCategories);

        if (settings.UseCustomStuffCategories)
        {
            List<StuffCategoryDef> categories = GetAvailableStuffCategories();
            float actionGap = 4f;
            float actionWidth = (viewRect.width - actionGap) / 2f;

            if (Widgets.ButtonText(new Rect(0f, y, actionWidth, 26f),
                "LillyClothes_SelectAllStuffCategories".Translate()))
            {
                settings.CustomStuffCategoryDefNames.Clear();
                settings.CustomStuffCategoryDefNames.AddRange(categories.Select(category => category.defName));
            }

            if (Widgets.ButtonText(new Rect(actionWidth + actionGap, y, actionWidth, 26f),
                "LillyClothes_ClearStuffCategories".Translate()))
            {
                settings.CustomStuffCategoryDefNames.Clear();
            }
            y += 29f;

            foreach (StuffCategoryDef category in categories)
            {
                bool selected = settings.CustomStuffCategoryDefNames.Contains(category.defName);
                Rect row = new(0f, y, viewRect.width, 24f);
                Widgets.CheckboxLabeled(row,
                    category.LabelCap + " [" + category.defName + "]", ref selected);
                if (selected && !settings.CustomStuffCategoryDefNames.Contains(category.defName))
                {
                    settings.CustomStuffCategoryDefNames.Add(category.defName);
                }
                else if (!selected)
                {
                    settings.CustomStuffCategoryDefNames.Remove(category.defName);
                }
                y += 25f;
            }
        }

        Widgets.EndScrollView();
    }

    private void DrawStatsTab(Rect rect)
    {
        float contentWidth = Mathf.Max(0f, rect.width - 18f);
        float headerHeight = 66f;
        List<StatDef> visibleStats = GetAvailableStats()
            .Where(stat => IsStatVisible(stat))
            .ToList();

        Widgets.Label(new Rect(rect.x, rect.y, rect.width, 24f),
            "LillyClothes_StatsDescription".Translate());
        Widgets.Label(new Rect(rect.x, rect.y + 27f, 74f, 24f),
            "LillyClothes_SearchLabel".Translate());
        Rect searchRect = new(rect.x + 78f, rect.y + 27f, Mathf.Min(440f, rect.width - 82f), 24f);
        GUI.SetNextControlName("LillyClothes_ApparelStatSearch");
        statSearch = Widgets.TextField(searchRect, statSearch);
        Widgets.Label(new Rect(searchRect.xMax + 10f, searchRect.y,
            Mathf.Max(0f, rect.xMax - searchRect.xMax - 10f), 24f),
            "LillyClothes_StatCount".Translate(visibleStats.Count, GetAvailableStats().Count));

        float tableY = rect.y + headerHeight;
        float labelWidth = contentWidth * 0.40f;
        float groupWidth = (contentWidth - labelWidth) / 3f;
        Rect headerRect = new(rect.x, tableY, contentWidth, 27f);
        Widgets.DrawLightHighlight(headerRect);
        Widgets.Label(new Rect(headerRect.x + 4f, headerRect.y, labelWidth - 4f, 27f),
            "LillyClothes_StatNameHeader".Translate());
        Widgets.Label(new Rect(headerRect.x + labelWidth, headerRect.y, groupWidth, 27f),
            "LillyClothes_StatBaseHeader".Translate());
        Widgets.Label(new Rect(headerRect.x + labelWidth + groupWidth, headerRect.y, groupWidth, 27f),
            "LillyClothes_StatFactorHeader".Translate());
        Widgets.Label(new Rect(headerRect.x + labelWidth + groupWidth * 2f, headerRect.y, groupWidth, 27f),
            "LillyClothes_StatOffsetHeader".Translate());

        Rect scrollRect = new(rect.x, tableY + 27f, rect.width, rect.height - headerHeight - 27f);
        Rect viewRect = new(0f, 0f, contentWidth, Math.Max(scrollRect.height, visibleStats.Count * 31f));
        Widgets.BeginScrollView(scrollRect, ref statScroll, viewRect);

        float y = 0f;
        foreach (StatDef stat in visibleStats)
        {
            Rect row = new(0f, y, contentWidth, 30f);
            if (((int)(y / 31f)) % 2 == 1)
            {
                Widgets.DrawLightHighlight(row);
            }

            Widgets.Label(new Rect(4f, y, labelWidth - 8f, 28f), stat.LabelCap);
            TooltipHandler.TipRegion(new Rect(0f, y, labelWidth, 30f),
                stat.defName + (stat.description.NullOrEmpty() ? string.Empty : "\n" + stat.description));

            DrawStatValueEditor(y, labelWidth, groupWidth, stat, settings.StatBaseSettings,
                "Base", "LillyClothes_StatBaseTooltip");
            DrawStatValueEditor(y, labelWidth + groupWidth, groupWidth, stat, settings.StatFactorSettings,
                "Factor", "LillyClothes_StatFactorTooltip");
            DrawStatValueEditor(y, labelWidth + groupWidth * 2f, groupWidth, stat, settings.StatOffsetSettings,
                "Offset", "LillyClothes_StatOffsetTooltip");
            y += 31f;
        }

        Widgets.EndScrollView();
    }

    private void DrawStatValueEditor(
        float y,
        float columnX,
        float columnWidth,
        StatDef stat,
        List<ApparelStatValueSetting> entries,
        string valueType,
        string tooltipKey)
    {
        ApparelStatValueSetting entry = entries.FirstOrDefault(item => item != null && item.StatDefName == stat.defName);
        if (entry == null)
        {
            return;
        }

        Rect checkboxRect = new(columnX + 4f, y + 4f, 20f, 20f);
        Widgets.Checkbox(checkboxRect.position, ref entry.Enabled);

        Rect valueRect = new(columnX + 29f, y + 2f, Mathf.Max(55f, columnWidth - 34f), 24f);
        string key = valueType + ":" + stat.defName;
        if (!statValueBuffers.TryGetValue(key, out string buffer))
        {
            buffer = entry.Value.ToString("0.###", CultureInfo.InvariantCulture);
        }

        GUI.SetNextControlName("LillyClothes_" + key.Replace(':', '_'));
        string changed = Widgets.TextField(valueRect, buffer);
        if (changed != buffer)
        {
            statValueBuffers[key] = changed;
            if (float.TryParse(changed, NumberStyles.Float, CultureInfo.InvariantCulture, out float value))
            {
                entry.Value = value;
            }
        }

        TooltipHandler.TipRegion(valueRect, tooltipKey.Translate());
    }

    private void DrawCostEntry(float width, ref float y, int index, ApparelCostSetting entry)
    {
        ThingDef material = DefDatabase<ThingDef>.GetNamedSilentFail(entry.ThingDefName);
        string label = material != null
            ? material.LabelCap + " [" + material.defName + "]"
            : "Unknown material [" + entry.ThingDefName + "]";

        float removeWidth = 30f;
        float countWidth = 80f;
        float materialWidth = Mathf.Max(120f, width - removeWidth - countWidth - 12f);
        Rect materialRect = new(0f, y, materialWidth, 26f);
        Rect countRect = new(materialRect.xMax + 4f, y, countWidth, 26f);
        Rect removeRect = new(countRect.xMax + 4f, y, removeWidth, 26f);

        if (Widgets.ButtonText(materialRect, label))
        {
            ShowCostMaterialMenu(entry);
        }

        string key = entry.ThingDefName;
        if (!materialCountBuffers.TryGetValue(key, out string buffer))
        {
            buffer = entry.Count.ToString(CultureInfo.InvariantCulture);
        }

        GUI.SetNextControlName("LillyClothes_CostCount_" + key);
        string changed = Widgets.TextField(countRect, buffer);
        if (changed != buffer)
        {
            materialCountBuffers[key] = changed;
            if (int.TryParse(changed, NumberStyles.Integer, CultureInfo.InvariantCulture, out int count) && count > 0)
            {
                entry.Count = count;
            }
        }

        if (Widgets.ButtonText(removeRect, "X"))
        {
            settings.CustomCostMaterials.Remove(entry);
            materialCountBuffers.Remove(key);
        }

        TooltipHandler.TipRegion(countRect, "LillyClothes_MaterialCountTooltip".Translate());
        y += 30f;
    }

    private void DrawSettingHeader(float width, ref float y, string key)
    {
        Widgets.Label(new Rect(0f, y, width, 26f), key.Translate());
        y += 28f;
    }

    private void DrawToggle(float width, ref float y, string key, ref bool value)
    {
        Rect row = new(0f, y, width, 26f);
        Widgets.CheckboxLabeled(row, key.Translate(), ref value);
        y += 28f;
    }

    private void DrawIntegerInput(
        float width,
        ref float y,
        string key,
        ref string buffer,
        int currentValue,
        Action<int> setter)
    {
        Widgets.Label(new Rect(16f, y, 180f, 25f), key.Translate());
        Rect inputRect = new(200f, y, Mathf.Min(160f, Mathf.Max(80f, width - 204f)), 25f);
        if (string.IsNullOrEmpty(buffer))
        {
            buffer = currentValue.ToString(CultureInfo.InvariantCulture);
        }

        GUI.SetNextControlName("LillyClothes_" + key);
        string changed = Widgets.TextField(inputRect, buffer);
        if (changed != buffer)
        {
            buffer = changed;
            if (int.TryParse(changed, NumberStyles.Integer, CultureInfo.InvariantCulture, out int value))
            {
                setter(value);
            }
        }
        y += 29f;
    }

    private void DrawHint(float width, ref float y, string key)
    {
        Widgets.Label(new Rect(16f, y, width - 16f, 25f), key.Translate());
        y += 27f;
    }

    private void DrawDivider(float width, ref float y)
    {
        Widgets.DrawLineHorizontal(0f, y + 2f, width);
        y += 10f;
    }

    private bool IsStatVisible(StatDef stat)
    {
        if (string.IsNullOrWhiteSpace(statSearch))
        {
            return true;
        }

        return (stat.label?.IndexOf(statSearch, StringComparison.OrdinalIgnoreCase) ?? -1) >= 0
            || stat.defName.IndexOf(statSearch, StringComparison.OrdinalIgnoreCase) >= 0
            || (stat.description?.IndexOf(statSearch, StringComparison.OrdinalIgnoreCase) ?? -1) >= 0;
    }

    private List<StatDef> GetAvailableStats()
    {
        availableStats ??= DefDatabase<StatDef>.AllDefsListForReading
            .Where(stat => stat != null)
            .OrderBy(stat => stat.label ?? stat.defName, StringComparer.OrdinalIgnoreCase)
            .ThenBy(stat => stat.defName, StringComparer.Ordinal)
            .ToList();
        return availableStats;
    }

    private List<StuffCategoryDef> GetAvailableStuffCategories()
    {
        availableStuffCategories ??= DefDatabase<StuffCategoryDef>.AllDefsListForReading
            .Where(category => category != null)
            .OrderBy(category => category.label ?? category.defName, StringComparer.OrdinalIgnoreCase)
            .ThenBy(category => category.defName, StringComparer.Ordinal)
            .ToList();
        return availableStuffCategories;
    }

    private List<ThingDef> GetAvailableMaterials()
    {
        availableMaterials ??= DefDatabase<ThingDef>.AllDefsListForReading
            .Where(def => def != null
                && def.category == ThingCategory.Item
                && def.apparel == null
                && def.equipmentType == EquipmentType.None)
            .OrderBy(def => def.label ?? def.defName, StringComparer.OrdinalIgnoreCase)
            .ThenBy(def => def.defName, StringComparer.Ordinal)
            .ToList();
        return availableMaterials;
    }

    private void ShowCostMaterialMenu(ApparelCostSetting editingEntry)
    {
        List<ThingDef> choices = GetAvailableMaterials()
            .Where(material => !settings.CustomCostMaterials.Any(entry => entry != null
                && entry != editingEntry && entry.ThingDefName == material.defName))
            .ToList();

        List<FloatMenuOption> options = choices.Select(material =>
            new FloatMenuOption(material.LabelCap + " [" + material.defName + "]",
                () => SetCostMaterial(editingEntry, material))).ToList();

        if (options.Count == 0)
        {
            Messages.Message("LillyClothes_NoAvailableMaterials".Translate(), MessageTypeDefOf.RejectInput, false);
            return;
        }

        Find.WindowStack.Add(new FloatMenu(options));
    }

    private void SetCostMaterial(ApparelCostSetting editingEntry, ThingDef material)
    {
        if (material == null)
        {
            return;
        }

        if (editingEntry == null)
        {
            settings.CustomCostMaterials.Add(new ApparelCostSetting(material.defName, 1));
        }
        else
        {
            string previousName = editingEntry.ThingDefName;
            editingEntry.ThingDefName = material.defName;
            materialCountBuffers.Remove(previousName);
        }
    }

    private void ApplySettings()
    {
        settings.EnsureDefaults();
        mod.WriteSettings();

        int updatedRecipes;
        int updatedApparel = LillyClothesApparelSettingsApplier.Apply(
            settings, mod.Content, out updatedRecipes);

        if (updatedApparel > 0)
        {
            Messages.Message(
                "LillyClothes_SettingsApplied".Translate(updatedApparel, updatedRecipes),
                MessageTypeDefOf.PositiveEvent, false);
        }
        else
        {
            Messages.Message(
                "LillyClothes_NoApparelUpdated".Translate(),
                MessageTypeDefOf.RejectInput, false);
        }
    }
}
