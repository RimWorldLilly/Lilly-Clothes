using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using Verse;

namespace Lilly.Clothes;

public sealed class ApparelColorSettingsWindow : Window
{
    private const float RowHeight = 27f;

    private readonly LillyClothesMod mod;
    private readonly LillyClothesSettings settings;
    private Vector2 apparelScroll;
    private string searchText = string.Empty;

    public ApparelColorSettingsWindow(LillyClothesMod mod)
    {
        this.mod = mod ?? throw new ArgumentNullException(nameof(mod));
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
        new(Mathf.Max(760f, global::Verse.UI.screenWidth * 0.72f),
            Mathf.Max(560f, global::Verse.UI.screenHeight * 0.78f));

    protected override float Margin => 0f;

    public override void DoWindowContents(Rect inRect)
    {
        Widgets.DrawMenuSection(inRect);
        Rect content = inRect.ContractedBy(12f);

        Widgets.Label(new Rect(content.x, content.y, content.width, 28f),
            "LillyClothes_ColorSettingsTitle".Translate());
        Widgets.Label(new Rect(content.x, content.y + 29f, content.width, 40f),
            "LillyClothes_ColorSettingsDescription".Translate());

        float controlsY = content.y + 73f;
        Widgets.Label(new Rect(content.x, controlsY, 55f, 26f),
            "LillyClothes_SearchLabel".Translate());
        searchText = Widgets.TextField(
            new Rect(content.x + 58f, controlsY, Mathf.Min(430f, content.width - 58f), 26f),
            searchText ?? string.Empty);

        List<ThingDef> apparel = GetApparelDefs();
        int enabledCount = apparel.Count(def => settings.IsApparelColorable(def.defName));
        Widgets.Label(new Rect(content.x, controlsY + 31f, content.width, 24f),
            "LillyClothes_ColorSettingsCount".Translate(enabledCount, apparel.Count));

        float buttonY = controlsY + 59f;
        float buttonGap = 6f;
        float buttonWidth = (content.width - buttonGap) / 2f;
        if (Widgets.ButtonText(new Rect(content.x, buttonY, buttonWidth, 27f),
            "LillyClothes_EnableAllColoring".Translate()))
        {
            SetAllColoring(apparel, true);
        }
        if (Widgets.ButtonText(new Rect(content.x + buttonWidth + buttonGap, buttonY,
            buttonWidth, 27f), "LillyClothes_DisableAllColoring".Translate()))
        {
            SetAllColoring(apparel, false);
        }

        Rect listRect = new(
            content.x,
            buttonY + 33f,
            content.width,
            Mathf.Max(0f, content.yMax - (buttonY + 33f)));
        List<ThingDef> visible = apparel.Where(def => MatchesSearch(def, searchText)).ToList();

        if (visible.Count == 0)
        {
            Widgets.Label(new Rect(listRect.x, listRect.y + 8f, listRect.width, 28f),
                "LillyClothes_NoMatchingColorApparel".Translate());
            return;
        }

        Rect viewRect = new(0f, 0f, listRect.width - 18f,
            Mathf.Max(listRect.height, visible.Count * RowHeight + 8f));
        Widgets.BeginScrollView(listRect, ref apparelScroll, viewRect);
        float y = 4f;
        foreach (ThingDef def in visible)
        {
            Rect row = new(0f, y, viewRect.width, RowHeight);
            bool enabled = settings.IsApparelColorable(def.defName);
            Widgets.CheckboxLabeled(
                row,
                (def.LabelCap.ToString() ?? def.defName) + "  [" + def.defName + "]",
                ref enabled);
            TooltipHandler.TipRegion(row, def.defName);

            if (enabled != settings.IsApparelColorable(def.defName))
            {
                settings.SetApparelColorable(def.defName, enabled);
                mod.ApplyApparelColorSettings(new[] { def });
            }

            y += RowHeight;
        }
        Widgets.EndScrollView();
    }

    private List<ThingDef> GetApparelDefs()
    {
        return DefDatabase<ThingDef>.AllDefsListForReading
            .Where(def => def != null && def.apparel != null && def.modContentPack == mod.ContentPack)
            .OrderBy(def => def.label ?? def.defName, StringComparer.OrdinalIgnoreCase)
            .ThenBy(def => def.defName, StringComparer.Ordinal)
            .ToList();
    }

    private static bool MatchesSearch(ThingDef def, string search)
    {
        if (string.IsNullOrWhiteSpace(search))
            return true;

        return (def.label ?? string.Empty).IndexOf(search, StringComparison.OrdinalIgnoreCase) >= 0
            || def.defName.IndexOf(search, StringComparison.OrdinalIgnoreCase) >= 0;
    }

    private void SetAllColoring(List<ThingDef> apparel, bool enabled)
    {
        foreach (ThingDef def in apparel)
            settings.SetApparelColorable(def.defName, enabled);

        mod.ApplyApparelColorSettings(apparel);
    }
}
