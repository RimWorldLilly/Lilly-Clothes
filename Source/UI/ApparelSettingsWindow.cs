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
        RecipeRegistration,
        Stats
    }

    private const string AllFilterKey = "__ALL__";
    private const string UncategorizedFilterKey = "__UNCATEGORIZED__";

    private readonly LillyClothesMod mod;
    private readonly LillyClothesSettings settings;
    private SettingsTab selectedTab;
    private Vector2 craftingScroll;
    private Vector2 materialCandidateScroll;
    private Vector2 selectedMaterialScroll;
    private Vector2 recipeScroll;
    private Vector2 statCategoryScroll;
    private Vector2 statModScroll;
    private Vector2 statScroll;
    private string statSearch = string.Empty;
    private string recipeSearch = string.Empty;
    private string materialSearch = string.Empty;
    private string selectedMaterialCategory = AllFilterKey;
    private ModContentPack selectedMaterialMod;
    private bool selectedUnknownMaterialMod;
    private readonly HashSet<string> pendingMaterialDefNames = new(StringComparer.Ordinal);
    private string selectedStatCategory = AllFilterKey;
    private ModContentPack selectedStatMod;
    private bool selectedUnknownStatMod;
    private string productCountBuffer = string.Empty;
    private string workAmountBuffer = string.Empty;
    private string stuffCountBuffer = string.Empty;
    private readonly Dictionary<string, string> materialCountBuffers = new(StringComparer.Ordinal);
    private readonly Dictionary<string, string> statValueBuffers = new(StringComparer.Ordinal);
    private List<ThingDef> availableMaterials;
    private List<ThingCategoryDef> availableMaterialCategories;
    private List<ModContentPack> availableMaterialMods;
    private List<StuffCategoryDef> availableStuffCategories;
    private List<StatDef> availableStats;
    private List<StatCategoryDef> availableStatCategories;
    private List<ModContentPack> availableStatMods;
    private List<ThingDef> availableRecipeApparel;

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
        new(Mathf.Max(1000f, global::Verse.UI.screenWidth * 0.94f),
            Mathf.Max(650f, global::Verse.UI.screenHeight * 0.88f));

    protected override float Margin => 0f;

    public override void DoWindowContents(Rect inRect)
    {
        Widgets.DrawMenuSection(inRect);
        Rect content = inRect.ContractedBy(10f);

        Widgets.Label(new Rect(content.x, content.y, content.width, 28f),
            "LillyClothes_ApparelSettingsTitle".Translate());

        float tabY = content.y + 30f;
        Rect tabPanel = new(content.x, tabY + 32f, content.width, content.height - 104f);
        Widgets.DrawMenuSection(tabPanel);

        List<TabRecord> tabs = new()
        {
            new TabRecord("LillyClothes_CraftingTab".Translate(),
                () => selectedTab = SettingsTab.Crafting, selectedTab == SettingsTab.Crafting),
            new TabRecord("LillyClothes_RecipeRegistrationTab".Translate(),
                () => selectedTab = SettingsTab.RecipeRegistration,
                selectedTab == SettingsTab.RecipeRegistration),
            new TabRecord("LillyClothes_StatsTab".Translate(),
                () => selectedTab = SettingsTab.Stats, selectedTab == SettingsTab.Stats)
        };
        TabDrawer.DrawTabs(tabPanel, tabs, 220f);

        Rect body = tabPanel.ContractedBy(17f);
        switch (selectedTab)
        {
            case SettingsTab.Crafting:
                DrawCraftingTab(body);
                break;
            case SettingsTab.RecipeRegistration:
                DrawRecipeRegistrationTab(body);
                break;
            case SettingsTab.Stats:
                DrawStatsTab(body);
                break;
        }

        Rect applyRect = new(content.xMax - 170f, content.yMax - 31f, 170f, 28f);
        if (Widgets.ButtonText(applyRect, "LillyClothes_ApplySettings".Translate()))
        {
            ApplySettings();
        }
    }

    private void DrawCraftingTab(Rect rect)
    {
        float contentWidth = Mathf.Max(0f, rect.width - 18f);
        float estimatedHeight = 520f
            + (settings.UseStuffIngredient ? GetAvailableStuffCategories().Count * 25f : 0f);
        Rect viewRect = new(0f, 0f, contentWidth, Mathf.Max(rect.height, estimatedHeight));

        Widgets.BeginScrollView(rect, ref craftingScroll, viewRect);
        float y = 0f;

        DrawSettingHeader(viewRect.width, ref y, "LillyClothes_ProductQuantityHeader");
        DrawToggle(viewRect.width, ref y, "LillyClothes_UseCustomProductCount",
            ref settings.UseCustomProductCount);
        if (settings.UseCustomProductCount)
        {
            DrawIntegerInput(viewRect.width, ref y, "LillyClothes_ProductCount",
                ref productCountBuffer, settings.CustomProductCount,
                value => settings.CustomProductCount = Math.Max(1, value));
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
                ref workAmountBuffer, settings.CustomWorkAmount,
                value => settings.CustomWorkAmount = Math.Max(1, value));
        }

        DrawDivider(viewRect.width, ref y);
        DrawSettingHeader(viewRect.width, ref y, "LillyClothes_MaterialCompositionHeader");
        DrawToggle(viewRect.width, ref y, "LillyClothes_UseCustomCost",
            ref settings.UseCustomCost);

        if (!settings.UseCustomCost)
        {
            DrawHint(viewRect.width, ref y, "LillyClothes_KeepOriginalCost");
        }
        else
        {
            DrawHint(viewRect.width, ref y, "LillyClothes_MaterialCompositionDescription");

            DrawToggle(viewRect.width, ref y, "LillyClothes_UseStuffIngredient",
                ref settings.UseStuffIngredient);
            if (settings.UseStuffIngredient)
            {
                DrawIntegerInput(viewRect.width, ref y, "LillyClothes_StuffCount",
                    ref stuffCountBuffer, settings.CustomCostStuffCount,
                    value => settings.CustomCostStuffCount = Math.Max(0, value));

                DrawSettingHeader(viewRect.width, ref y, "LillyClothes_StuffCategoriesHeader");
                List<StuffCategoryDef> categories = GetAvailableStuffCategories();
                float actionGap = 4f;
                float actionWidth = (viewRect.width - actionGap) / 2f;

                if (Widgets.ButtonText(new Rect(0f, y, actionWidth, 26f),
                    "LillyClothes_SelectAllStuffCategories".Translate()))
                {
                    settings.CustomStuffCategoryDefNames.Clear();
                    settings.CustomStuffCategoryDefNames.AddRange(
                        categories.Select(category => category.defName));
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

            DrawDivider(viewRect.width, ref y);
            DrawSettingHeader(viewRect.width, ref y, "LillyClothes_FixedMaterialsHeader");
            DrawFixedMaterialSelector(viewRect.width, ref y);

            bool hasStuffRequirement = settings.UseStuffIngredient
                && settings.CustomCostStuffCount > 0
                && settings.CustomStuffCategoryDefNames.Count > 0;
            if (!hasStuffRequirement && settings.CustomCostMaterials.Count == 0)
            {
                DrawHint(viewRect.width, ref y, "LillyClothes_NoMaterialRequirements");
            }
        }

        Widgets.EndScrollView();
    }

    private void DrawRecipeRegistrationTab(Rect rect)
    {
        List<ThingDef> apparel = GetAvailableRecipeApparel();
        List<ThingDef> visibleApparel = apparel.Where(IsRecipeApparelVisible).ToList();
        int registeredCount = apparel.Count(def =>
            !settings.DisabledRecipeApparelDefNames.Contains(def.defName));

        Widgets.Label(new Rect(rect.x, rect.y, rect.width, 24f),
            "LillyClothes_RecipeRegistrationDescription".Translate());
        Widgets.Label(new Rect(rect.x, rect.y + 29f, 76f, 24f),
            "LillyClothes_SearchLabel".Translate());

        Rect searchRect = new(rect.x + 78f, rect.y + 29f,
            Mathf.Min(440f, rect.width - 82f), 24f);
        GUI.SetNextControlName("LillyClothes_RecipeSearch");
        recipeSearch = Widgets.TextField(searchRect, recipeSearch);

        Widgets.Label(new Rect(searchRect.xMax + 10f, searchRect.y,
            Mathf.Max(0f, rect.xMax - searchRect.xMax - 10f), 24f),
            "LillyClothes_RecipeRegistrationCount".Translate(registeredCount, apparel.Count));

        float buttonY = rect.y + 60f;
        float buttonWidth = 142f;
        if (Widgets.ButtonText(new Rect(rect.x, buttonY, buttonWidth, 26f),
            "LillyClothes_SelectAllRecipes".Translate()))
        {
            settings.DisabledRecipeApparelDefNames.Clear();
        }

        if (Widgets.ButtonText(new Rect(rect.x + buttonWidth + 6f, buttonY, buttonWidth, 26f),
            "LillyClothes_ClearAllRecipes".Translate()))
        {
            settings.DisabledRecipeApparelDefNames.Clear();
            settings.DisabledRecipeApparelDefNames.AddRange(apparel.Select(def => def.defName));
        }

        Rect listRect = new(rect.x, buttonY + 32f, rect.width, rect.height - 92f);
        Widgets.DrawMenuSection(listRect);

        if (apparel.Count == 0)
        {
            Widgets.Label(listRect.ContractedBy(10f),
                "LillyClothes_NoRecipeApparel".Translate());
            return;
        }

        Rect scrollRect = listRect.ContractedBy(6f);
        const float preferredTileWidth = 128f;
        const float tileHeight = 132f;
        const float tileGap = 6f;
        float availableWidth = Mathf.Max(0f, scrollRect.width - 16f);
        int columnCount = Mathf.Max(1,
            Mathf.FloorToInt((availableWidth + tileGap) / (preferredTileWidth + tileGap)));
        float tileWidth = Mathf.Max(preferredTileWidth,
            (availableWidth - (columnCount - 1) * tileGap) / columnCount);
        int rowCount = (visibleApparel.Count + columnCount - 1) / columnCount;
        float viewHeight = Mathf.Max(scrollRect.height,
            rowCount * tileHeight + Mathf.Max(0, rowCount - 1) * tileGap);
        Rect viewRect = new(0f, 0f, availableWidth, viewHeight);
        Widgets.BeginScrollView(scrollRect, ref recipeScroll, viewRect);

        for (int i = 0; i < visibleApparel.Count; i++)
        {
            ThingDef apparelDef = visibleApparel[i];
            int column = i % columnCount;
            int row = i / columnCount;
            Rect tileRect = new(
                column * (tileWidth + tileGap),
                row * (tileHeight + tileGap),
                tileWidth,
                tileHeight);

            bool selected = !settings.DisabledRecipeApparelDefNames.Contains(apparelDef.defName);
            Widgets.DrawMenuSection(tileRect);
            if (selected)
            {
                Widgets.DrawLightHighlight(tileRect);
            }

            Rect iconRect = new(
                tileRect.x + (tileRect.width - 96f) * 0.5f,
                tileRect.y + 4f,
                96f,
                96f);
            Widgets.DefIcon(iconRect, apparelDef, null, 1f, null, true);

            Rect checkRect = new(
                tileRect.x + 4f,
                tileRect.y + 100f,
                tileRect.width - 8f,
                28f);
            bool wasSelected = selected;
            Widgets.CheckboxLabeled(checkRect, apparelDef.LabelCap, ref selected);

            if (selected && !wasSelected)
            {
                settings.DisabledRecipeApparelDefNames.RemoveAll(name => name == apparelDef.defName);
            }
            else if (!selected && wasSelected
                && !settings.DisabledRecipeApparelDefNames.Contains(apparelDef.defName))
            {
                settings.DisabledRecipeApparelDefNames.Add(apparelDef.defName);
            }

            TooltipHandler.TipRegion(tileRect, apparelDef.LabelCap + "\n" + apparelDef.defName);
        }

        Widgets.EndScrollView();
    }

    private void DrawStatsTab(Rect rect)
    {
        Widgets.Label(new Rect(rect.x, rect.y, rect.width, 24f),
            "LillyClothes_StatsDescription".Translate());
        Widgets.Label(new Rect(rect.x, rect.y + 28f, 74f, 24f),
            "LillyClothes_SearchLabel".Translate());

        Rect searchRect = new(rect.x + 78f, rect.y + 28f,
            Mathf.Min(440f, rect.width - 82f), 24f);
        GUI.SetNextControlName("LillyClothes_ApparelStatSearch");
        statSearch = Widgets.TextField(searchRect, statSearch);

        List<StatDef> visibleStats = GetFilteredStats();
        Widgets.Label(new Rect(searchRect.xMax + 10f, searchRect.y,
            Mathf.Max(0f, rect.xMax - searchRect.xMax - 10f), 24f),
            "LillyClothes_StatCount".Translate(visibleStats.Count, GetAvailableStats().Count));

        float listY = rect.y + 60f;
        float listHeight = Mathf.Max(0f, rect.height - 60f);
        float gap = 7f;
        float categoryWidth = Mathf.Max(150f, rect.width * 0.18f);
        float modWidth = Mathf.Max(180f, rect.width * 0.23f);
        float statsWidth = Mathf.Max(280f, rect.width - categoryWidth - modWidth - gap * 2f);

        float totalWidth = categoryWidth + modWidth + statsWidth + gap * 2f;
        if (totalWidth > rect.width)
        {
            float scale = rect.width / totalWidth;
            categoryWidth *= scale;
            modWidth *= scale;
            statsWidth *= scale;
        }

        Rect categoryRect = new(rect.x, listY, categoryWidth, listHeight);
        Rect modRect = new(categoryRect.xMax + gap, listY, modWidth, listHeight);
        Rect statsRect = new(modRect.xMax + gap, listY, statsWidth, listHeight);

        DrawCategoryFilterPanel(categoryRect);
        DrawModFilterPanel(modRect);
        DrawStatsEditorPanel(statsRect, visibleStats);
    }

    private void DrawCategoryFilterPanel(Rect rect)
    {
        Widgets.DrawMenuSection(rect);
        Widgets.Label(new Rect(rect.x + 7f, rect.y + 4f, rect.width - 14f, 24f),
            "LillyClothes_StatCategoryColumn".Translate());

        Rect scrollRect = new(rect.x + 4f, rect.y + 29f,
            Mathf.Max(0f, rect.width - 8f), Mathf.Max(0f, rect.height - 33f));
        List<StatCategoryDef> categories = GetAvailableStatCategories();
        bool hasUncategorized = GetAvailableStats().Any(stat => stat.category == null);
        const float entryHeight = 32f;
        const float entrySpacing = 34f;
        int rowCount = 1 + categories.Count + (hasUncategorized ? 1 : 0);
        Rect viewRect = new(0f, 0f, Mathf.Max(0f, scrollRect.width - 16f),
            Mathf.Max(scrollRect.height, rowCount * entrySpacing));
        Widgets.BeginScrollView(scrollRect, ref statCategoryScroll, viewRect);

        float y = 0f;
        if (DrawFilterEntry(new Rect(0f, y, viewRect.width, entryHeight),
            "LillyClothes_AllCategories".Translate() + " (" +
            CountStatsForCategory(AllFilterKey) + ")",
            selectedStatCategory == AllFilterKey))
        {
            selectedStatCategory = AllFilterKey;
            statScroll = Vector2.zero;
        }
        y += entrySpacing;

        foreach (StatCategoryDef category in categories)
        {
            bool selected = selectedStatCategory == category.defName;
            string label = category.LabelCap + " (" + CountStatsForCategory(category.defName) + ")";
            if (DrawFilterEntry(new Rect(0f, y, viewRect.width, entryHeight), label, selected))
            {
                selectedStatCategory = category.defName;
                statScroll = Vector2.zero;
            }
            y += entrySpacing;
        }

        if (hasUncategorized)
        {
            bool selected = selectedStatCategory == UncategorizedFilterKey;
            string label = "LillyClothes_Uncategorized".Translate() + " (" +
                CountStatsForCategory(UncategorizedFilterKey) + ")";
            if (DrawFilterEntry(new Rect(0f, y, viewRect.width, entryHeight), label, selected))
            {
                selectedStatCategory = UncategorizedFilterKey;
                statScroll = Vector2.zero;
            }
        }

        Widgets.EndScrollView();
    }

    private void DrawModFilterPanel(Rect rect)
    {
        Widgets.DrawMenuSection(rect);
        Widgets.Label(new Rect(rect.x + 7f, rect.y + 4f, rect.width - 14f, 24f),
            "LillyClothes_StatModColumn".Translate());

        Rect scrollRect = new(rect.x + 4f, rect.y + 29f,
            Mathf.Max(0f, rect.width - 8f), Mathf.Max(0f, rect.height - 33f));
        List<ModContentPack> mods = GetAvailableStatMods();
        bool hasUnknownMod = GetAvailableStats().Any(stat => stat.modContentPack == null);
        const float entryHeight = 32f;
        const float entrySpacing = 34f;
        int rowCount = 1 + mods.Count + (hasUnknownMod ? 1 : 0);
        Rect viewRect = new(0f, 0f, Mathf.Max(0f, scrollRect.width - 16f),
            Mathf.Max(scrollRect.height, rowCount * entrySpacing));
        Widgets.BeginScrollView(scrollRect, ref statModScroll, viewRect);

        float y = 0f;
        bool allSelected = selectedStatMod == null && !selectedUnknownStatMod;
        if (DrawFilterEntry(new Rect(0f, y, viewRect.width, entryHeight),
            "LillyClothes_AllMods".Translate() + " (" + CountStatsForAllMods() + ")",
            allSelected))
        {
            selectedStatMod = null;
            selectedUnknownStatMod = false;
            statScroll = Vector2.zero;
        }
        y += entrySpacing;

        foreach (ModContentPack modContentPack in mods)
        {
            bool selected = selectedStatMod == modContentPack && !selectedUnknownStatMod;
            string label = modContentPack.Name + " (" + CountStatsForMod(modContentPack) + ")";
            if (DrawFilterEntry(new Rect(0f, y, viewRect.width, entryHeight), label, selected))
            {
                selectedStatMod = modContentPack;
                selectedUnknownStatMod = false;
                statScroll = Vector2.zero;
            }
            y += entrySpacing;
        }

        if (hasUnknownMod)
        {
            bool selected = selectedUnknownStatMod;
            string label = "LillyClothes_UnknownMod".Translate() + " (" +
                CountStatsForUnknownMod() + ")";
            if (DrawFilterEntry(new Rect(0f, y, viewRect.width, entryHeight), label, selected))
            {
                selectedStatMod = null;
                selectedUnknownStatMod = true;
                statScroll = Vector2.zero;
            }
        }

        Widgets.EndScrollView();
    }

    private void DrawStatsEditorPanel(Rect rect, List<StatDef> visibleStats)
    {
        Widgets.DrawMenuSection(rect);
        Widgets.Label(new Rect(rect.x + 7f, rect.y + 4f, rect.width - 14f, 24f),
            "LillyClothes_StatEditorColumn".Translate());

        Rect tableArea = new(rect.x + 4f, rect.y + 30f,
            Mathf.Max(0f, rect.width - 8f), Mathf.Max(0f, rect.height - 34f));
        float contentWidth = Mathf.Max(0f, tableArea.width - 16f);
        float labelWidth = Mathf.Min(245f, Mathf.Max(130f, contentWidth * 0.37f));
        float groupWidth = Mathf.Max(1f, (contentWidth - labelWidth) / 3f);

        Rect headerRect = new(0f, 0f, contentWidth, 27f);
        Widgets.DrawLightHighlight(headerRect);
        Widgets.Label(new Rect(headerRect.x + 4f, headerRect.y, labelWidth - 4f, 27f),
            "LillyClothes_StatNameHeader".Translate());
        Widgets.Label(new Rect(headerRect.x + labelWidth, headerRect.y, groupWidth, 27f),
            "LillyClothes_StatBaseHeader".Translate());
        Widgets.Label(new Rect(headerRect.x + labelWidth + groupWidth, headerRect.y, groupWidth, 27f),
            "LillyClothes_StatFactorHeader".Translate());
        Widgets.Label(new Rect(headerRect.x + labelWidth + groupWidth * 2f, headerRect.y, groupWidth, 27f),
            "LillyClothes_StatOffsetHeader".Translate());

        Rect scrollRect = new(tableArea.x, tableArea.y + 27f,
            tableArea.width, Mathf.Max(0f, tableArea.height - 27f));
        Rect viewRect = new(0f, 0f, contentWidth,
            Mathf.Max(scrollRect.height, visibleStats.Count * 31f));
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

    private static bool DrawFilterEntry(Rect rect, string label, bool selected)
    {
        if (selected)
        {
            Widgets.DrawRectFast(rect, new Color(0.30f, 0.43f, 0.60f, 0.35f));
        }
        else if (Mouse.IsOver(rect))
        {
            Widgets.DrawRectFast(rect, new Color(0.50f, 0.50f, 0.50f, 0.14f));
        }

        bool clicked = Widgets.ButtonInvisible(rect, false);
        Widgets.Label(rect.ContractedBy(5f), label);
        return clicked;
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
        ApparelStatValueSetting entry = entries.FirstOrDefault(
            item => item != null && item.StatDefName == stat.defName);
        if (entry == null)
        {
            return;
        }

        Rect checkboxRect = new(columnX + 4f, y + 4f, 20f, 20f);
        Widgets.Checkbox(checkboxRect.position, ref entry.Enabled);

        Rect valueRect = new(columnX + 29f, y + 2f,
            Mathf.Max(55f, columnWidth - 34f), 24f);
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
            if (float.TryParse(changed, NumberStyles.Float,
                CultureInfo.InvariantCulture, out float value))
            {
                entry.Value = value;
            }
        }

        TooltipHandler.TipRegion(valueRect, tooltipKey.Translate());
    }

    private void DrawCostEntry(float width, ref float y, ApparelCostSetting entry)
    {
        ThingDef material = DefDatabase<ThingDef>.GetNamedSilentFail(entry.ThingDefName);
        string label = material != null
            ? material.LabelCap
            : "Unknown material [" + entry.ThingDefName + "]";

        float removeWidth = 28f;
        float countWidth = 72f;
        float materialWidth = Mathf.Max(80f, width - removeWidth - countWidth - 12f);
        Rect materialRect = new(0f, y, materialWidth, 26f);
        Rect countRect = new(materialRect.xMax + 4f, y, countWidth, 26f);
        Rect removeRect = new(countRect.xMax + 4f, y, removeWidth, 26f);

        Widgets.Label(materialRect, label);
        TooltipHandler.TipRegion(materialRect,
            entry.ThingDefName + (material == null ? string.Empty : "\n" + material.LabelCap));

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
            if (int.TryParse(changed, NumberStyles.Integer,
                CultureInfo.InvariantCulture, out int count) && count > 0)
            {
                entry.Count = count;
            }
        }

        if (Widgets.ButtonText(removeRect, "X"))
        {
            settings.CustomCostMaterials.Remove(entry);
            materialCountBuffers.Remove(key);
            GUI.FocusControl(null);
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
        Rect inputRect = new(200f, y,
            Mathf.Min(160f, Mathf.Max(80f, width - 204f)), 25f);
        if (string.IsNullOrEmpty(buffer))
        {
            buffer = currentValue.ToString(CultureInfo.InvariantCulture);
        }

        GUI.SetNextControlName("LillyClothes_" + key);
        string changed = Widgets.TextField(inputRect, buffer);
        if (changed != buffer)
        {
            buffer = changed;
            if (int.TryParse(changed, NumberStyles.Integer,
                CultureInfo.InvariantCulture, out int value))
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

    private bool IsRecipeApparelVisible(ThingDef apparelDef)
    {
        if (string.IsNullOrWhiteSpace(recipeSearch))
        {
            return true;
        }

        return (apparelDef.label?.IndexOf(recipeSearch, StringComparison.OrdinalIgnoreCase) ?? -1) >= 0
            || apparelDef.defName.IndexOf(recipeSearch, StringComparison.OrdinalIgnoreCase) >= 0;
    }

    private List<StatDef> GetFilteredStats()
    {
        return GetAvailableStats()
            .Where(stat => IsStatVisible(stat)
                && MatchesSelectedCategory(stat)
                && MatchesSelectedMod(stat))
            .ToList();
    }

    private int CountStatsForCategory(string categoryKey)
    {
        return GetAvailableStats().Count(stat =>
            IsStatVisible(stat)
            && MatchesSelectedMod(stat)
            && MatchesCategory(stat, categoryKey));
    }

    private int CountStatsForAllMods()
    {
        return GetAvailableStats().Count(stat =>
            IsStatVisible(stat) && MatchesSelectedCategory(stat));
    }

    private int CountStatsForMod(ModContentPack modContentPack)
    {
        return GetAvailableStats().Count(stat =>
            IsStatVisible(stat)
            && MatchesSelectedCategory(stat)
            && stat.modContentPack == modContentPack);
    }

    private int CountStatsForUnknownMod()
    {
        return GetAvailableStats().Count(stat =>
            IsStatVisible(stat)
            && MatchesSelectedCategory(stat)
            && stat.modContentPack == null);
    }

    private bool MatchesSelectedCategory(StatDef stat)
    {
        return MatchesCategory(stat, selectedStatCategory);
    }

    private static bool MatchesCategory(StatDef stat, string categoryKey)
    {
        if (categoryKey == AllFilterKey)
        {
            return true;
        }

        if (categoryKey == UncategorizedFilterKey)
        {
            return stat.category == null;
        }

        return stat.category != null && stat.category.defName == categoryKey;
    }

    private bool MatchesSelectedMod(StatDef stat)
    {
        if (selectedUnknownStatMod)
        {
            return stat.modContentPack == null;
        }

        return selectedStatMod == null || stat.modContentPack == selectedStatMod;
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

    private List<StatCategoryDef> GetAvailableStatCategories()
    {
        availableStatCategories ??= GetAvailableStats()
            .Where(stat => stat.category != null)
            .Select(stat => stat.category)
            .Distinct()
            .OrderBy(category => category.displayOrder)
            .ThenBy(category => category.label ?? category.defName, StringComparer.OrdinalIgnoreCase)
            .ThenBy(category => category.defName, StringComparer.Ordinal)
            .ToList();
        return availableStatCategories;
    }

    private List<ModContentPack> GetAvailableStatMods()
    {
        availableStatMods ??= GetAvailableStats()
            .Where(stat => stat.modContentPack != null)
            .Select(stat => stat.modContentPack)
            .Distinct()
            .OrderBy(contentPack => contentPack.Name, StringComparer.OrdinalIgnoreCase)
            .ToList();
        return availableStatMods;
    }

    private List<ThingDef> GetAvailableRecipeApparel()
    {
        availableRecipeApparel ??= DefDatabase<ThingDef>.AllDefsListForReading
            .Where(def => def != null
                && def.apparel != null
                && def.recipeMaker != null
                && def.modContentPack == mod.Content)
            .OrderBy(def => def.label ?? def.defName, StringComparer.OrdinalIgnoreCase)
            .ThenBy(def => def.defName, StringComparer.Ordinal)
            .ToList();
        return availableRecipeApparel;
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

    private void DrawFixedMaterialSelector(float width, ref float y)
    {
        const float panelHeight = 292f;
        const float gap = 8f;
        float availableWidth = Mathf.Max(0f, width - gap);
        float leftWidth = availableWidth * 0.56f;
        float rightWidth = availableWidth - leftWidth;

        Rect availableRect = new(0f, y, leftWidth, panelHeight);
        Rect selectedRect = new(leftWidth + gap, y, rightWidth, panelHeight);
        DrawAvailableMaterialPanel(availableRect);
        DrawSelectedMaterialPanel(selectedRect);
        y += panelHeight + 8f;
    }

    private void DrawAvailableMaterialPanel(Rect rect)
    {
        Widgets.DrawMenuSection(rect);
        Widgets.Label(new Rect(rect.x + 7f, rect.y + 4f, rect.width - 14f, 22f),
            "LillyClothes_AvailableMaterials".Translate());

        float searchY = rect.y + 29f;
        Widgets.Label(new Rect(rect.x + 7f, searchY, 48f, 24f),
            "LillyClothes_SearchLabel".Translate());
        Rect searchRect = new(rect.x + 58f, searchY, Mathf.Max(80f, rect.width - 65f), 24f);
        GUI.SetNextControlName("LillyClothes_MaterialSearch");
        materialSearch = Widgets.TextField(searchRect, materialSearch);

        float filterY = searchY + 28f;
        float filterGap = 5f;
        float filterWidth = (rect.width - 18f - filterGap) / 2f;
        Rect categoryFilterRect = new(rect.x + 7f, filterY, filterWidth, 25f);
        Rect modFilterRect = new(categoryFilterRect.xMax + filterGap, filterY, filterWidth, 25f);
        if (Widgets.ButtonText(categoryFilterRect, GetMaterialCategoryFilterLabel()))
        {
            ShowMaterialCategoryMenu();
        }
        if (Widgets.ButtonText(modFilterRect, GetMaterialModFilterLabel()))
        {
            ShowMaterialModMenu();
        }

        Rect addRect = new(rect.x + 7f, rect.yMax - 32f, rect.width - 14f, 25f);
        Rect listRect = new(rect.x + 6f, filterY + 29f, rect.width - 12f,
            Mathf.Max(0f, addRect.y - filterY - 33f));

        List<ThingDef> visibleMaterials = GetFilteredAvailableMaterials();
        Rect viewRect = new(0f, 0f, Mathf.Max(0f, listRect.width - 16f),
            Mathf.Max(listRect.height, visibleMaterials.Count * 27f));
        Widgets.BeginScrollView(listRect, ref materialCandidateScroll, viewRect);

        float rowY = 0f;
        if (visibleMaterials.Count == 0)
        {
            Widgets.Label(new Rect(5f, rowY, viewRect.width - 10f, 25f),
                "LillyClothes_NoMatchingMaterials".Translate());
        }
        else
        {
            foreach (ThingDef material in visibleMaterials)
            {
                bool selected = pendingMaterialDefNames.Contains(material.defName);
                Rect checkboxRect = new(0f, rowY, Mathf.Max(60f, viewRect.width - 116f), 25f);
                Widgets.CheckboxLabeled(checkboxRect, material.LabelCap, ref selected);
                if (selected)
                {
                    pendingMaterialDefNames.Add(material.defName);
                }
                else
                {
                    pendingMaterialDefNames.Remove(material.defName);
                }

                string sourceName = material.modContentPack?.Name ?? "LillyClothes_UnknownMaterialMod".Translate();
                Rect sourceRect = new(checkboxRect.xMax + 2f, rowY, 112f, 25f);
                Color previousColor = GUI.color;
                GUI.color = new Color(0.72f, 0.72f, 0.72f, 1f);
                Widgets.Label(sourceRect, sourceName);
                GUI.color = previousColor;

                TooltipHandler.TipRegion(new Rect(0f, rowY, viewRect.width, 25f),
                    material.defName + "\n" + sourceName);
                rowY += 27f;
            }
        }

        Widgets.EndScrollView();

        if (Widgets.ButtonText(addRect,
            "LillyClothes_AddSelectedMaterials".Translate(pendingMaterialDefNames.Count)))
        {
            if (pendingMaterialDefNames.Count > 0)
            {
                HashSet<string> existing = new(settings.CustomCostMaterials
                    .Where(entry => entry != null)
                    .Select(entry => entry.ThingDefName), StringComparer.Ordinal);

                foreach (string defName in pendingMaterialDefNames.OrderBy(name => name, StringComparer.Ordinal))
                {
                    if (existing.Add(defName))
                    {
                        settings.CustomCostMaterials.Add(new ApparelCostSetting(defName, 1));
                    }
                }

                pendingMaterialDefNames.Clear();
                materialCountBuffers.Clear();
            }
        }
    }

    private void DrawSelectedMaterialPanel(Rect rect)
    {
        Widgets.DrawMenuSection(rect);
        Widgets.Label(new Rect(rect.x + 7f, rect.y + 4f, rect.width - 112f, 22f),
            "LillyClothes_SelectedFixedMaterials".Translate());
        Widgets.Label(new Rect(rect.x + 7f, rect.y + 25f, rect.width - 112f, 18f),
            "LillyClothes_MaterialKindCount".Translate(settings.CustomCostMaterials.Count));

        Rect clearRect = new(rect.xMax - 91f, rect.y + 5f, 84f, 25f);
        if (Widgets.ButtonText(clearRect, "LillyClothes_ClearFixedMaterials".Translate()))
        {
            settings.CustomCostMaterials.Clear();
            materialCountBuffers.Clear();
            GUI.FocusControl(null);
        }

        Rect listRect = new(rect.x + 6f, rect.y + 48f, rect.width - 12f,
            Mathf.Max(0f, rect.height - 54f));
        List<ApparelCostSetting> entries = settings.CustomCostMaterials
            .Where(entry => entry != null)
            .ToList();
        Rect viewRect = new(0f, 0f, Mathf.Max(0f, listRect.width - 16f),
            Mathf.Max(listRect.height, entries.Count * 30f));
        Widgets.BeginScrollView(listRect, ref selectedMaterialScroll, viewRect);

        float rowY = 0f;
        if (entries.Count == 0)
        {
            Widgets.Label(new Rect(5f, rowY, viewRect.width - 10f, 42f),
                "LillyClothes_NoFixedMaterials".Translate());
        }
        else
        {
            foreach (ApparelCostSetting entry in entries)
            {
                if (settings.CustomCostMaterials.Contains(entry))
                {
                    DrawCostEntry(viewRect.width, ref rowY, entry);
                }
            }
        }

        Widgets.EndScrollView();
    }

    private List<ThingDef> GetFilteredAvailableMaterials()
    {
        HashSet<string> selectedNames = new(settings.CustomCostMaterials
            .Where(entry => entry != null)
            .Select(entry => entry.ThingDefName), StringComparer.Ordinal);

        IEnumerable<ThingDef> materials = GetAvailableMaterials()
            .Where(material => !selectedNames.Contains(material.defName));

        if (!string.IsNullOrWhiteSpace(materialSearch))
        {
            materials = materials.Where(material =>
                (material.label ?? material.defName).IndexOf(
                    materialSearch, StringComparison.OrdinalIgnoreCase) >= 0
                || material.defName.IndexOf(materialSearch, StringComparison.OrdinalIgnoreCase) >= 0
                || (material.modContentPack?.Name ?? string.Empty).IndexOf(
                    materialSearch, StringComparison.OrdinalIgnoreCase) >= 0);
        }

        if (selectedMaterialCategory == UncategorizedFilterKey)
        {
            materials = materials.Where(material =>
                material.thingCategories == null || material.thingCategories.Count == 0);
        }
        else if (selectedMaterialCategory != AllFilterKey)
        {
            materials = materials.Where(material => material.thingCategories != null
                && material.thingCategories.Any(category =>
                    category != null && category.defName == selectedMaterialCategory));
        }

        if (selectedUnknownMaterialMod)
        {
            materials = materials.Where(material => material.modContentPack == null);
        }
        else if (selectedMaterialMod != null)
        {
            materials = materials.Where(material => material.modContentPack == selectedMaterialMod);
        }

        return materials.ToList();
    }

    private List<ThingCategoryDef> GetAvailableMaterialCategories()
    {
        availableMaterialCategories ??= GetAvailableMaterials()
            .Where(material => material.thingCategories != null)
            .SelectMany(material => material.thingCategories)
            .Where(category => category != null)
            .Distinct()
            .OrderBy(category => category.label ?? category.defName, StringComparer.OrdinalIgnoreCase)
            .ThenBy(category => category.defName, StringComparer.Ordinal)
            .ToList();
        return availableMaterialCategories;
    }

    private List<ModContentPack> GetAvailableMaterialMods()
    {
        availableMaterialMods ??= GetAvailableMaterials()
            .Where(material => material.modContentPack != null)
            .Select(material => material.modContentPack)
            .Distinct()
            .OrderBy(content => content.Name, StringComparer.OrdinalIgnoreCase)
            .ToList();
        return availableMaterialMods;
    }

    private string GetMaterialCategoryFilterLabel()
    {
        if (selectedMaterialCategory == AllFilterKey)
        {
            return "LillyClothes_AllMaterialCategories".Translate();
        }
        if (selectedMaterialCategory == UncategorizedFilterKey)
        {
            return "LillyClothes_UncategorizedMaterial".Translate();
        }

        ThingCategoryDef category = DefDatabase<ThingCategoryDef>.GetNamedSilentFail(selectedMaterialCategory);
        return category?.LabelCap ?? selectedMaterialCategory;
    }

    private string GetMaterialModFilterLabel()
    {
        if (selectedUnknownMaterialMod)
        {
            return "LillyClothes_UnknownMaterialMod".Translate();
        }
        return selectedMaterialMod?.Name ?? "LillyClothes_AllMaterialMods".Translate();
    }

    private void ShowMaterialCategoryMenu()
    {
        List<FloatMenuOption> options = new()
        {
            new FloatMenuOption("LillyClothes_AllMaterialCategories".Translate(),
                () => selectedMaterialCategory = AllFilterKey)
        };

        foreach (ThingCategoryDef category in GetAvailableMaterialCategories())
        {
            options.Add(new FloatMenuOption(category.LabelCap,
                () => selectedMaterialCategory = category.defName));
        }

        if (GetAvailableMaterials().Any(material =>
            material.thingCategories == null || material.thingCategories.Count == 0))
        {
            options.Add(new FloatMenuOption("LillyClothes_UncategorizedMaterial".Translate(),
                () => selectedMaterialCategory = UncategorizedFilterKey));
        }

        Find.WindowStack.Add(new FloatMenu(options));
    }

    private void ShowMaterialModMenu()
    {
        List<FloatMenuOption> options = new()
        {
            new FloatMenuOption("LillyClothes_AllMaterialMods".Translate(), () =>
            {
                selectedMaterialMod = null;
                selectedUnknownMaterialMod = false;
            })
        };

        foreach (ModContentPack content in GetAvailableMaterialMods())
        {
            options.Add(new FloatMenuOption(content.Name, () =>
            {
                selectedMaterialMod = content;
                selectedUnknownMaterialMod = false;
            }));
        }

        if (GetAvailableMaterials().Any(material => material.modContentPack == null))
        {
            options.Add(new FloatMenuOption("LillyClothes_UnknownMaterialMod".Translate(), () =>
            {
                selectedMaterialMod = null;
                selectedUnknownMaterialMod = true;
            }));
        }

        Find.WindowStack.Add(new FloatMenu(options));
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
