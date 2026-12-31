using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using Verse;

namespace Lilly.Clothes;

public sealed class ApparelColorSettingsWindow : Window
{
    private const float TileGap = 5f;
    private const float TileHeight = 108f;
    private const float MinimumTileWidth = 88f;

    private readonly LillyClothesMod mod;
    private readonly LillyClothesSettings settings;
    private List<ThingDef> cachedApparelDefs;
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

        float viewWidth = Mathf.Max(0f, listRect.width - 16f);
        int columns = Mathf.Max(1,
            Mathf.FloorToInt((viewWidth + TileGap) / (MinimumTileWidth + TileGap)));
        float tileWidth = Mathf.Max(0f,
            (viewWidth - (columns - 1) * TileGap) / columns);
        int rows = Mathf.CeilToInt(visible.Count / (float)columns);
        float rowStride = TileHeight + TileGap;
        float contentHeight = rows > 0
            ? rows * TileHeight + (rows - 1) * TileGap
            : 0f;
        Rect viewRect = new(0f, 0f, viewWidth,
            Mathf.Max(listRect.height, contentHeight));
        Widgets.BeginScrollView(listRect, ref apparelScroll, viewRect);

        int firstRow = Mathf.Max(0,
            Mathf.FloorToInt(apparelScroll.y / rowStride) - 1);
        int lastRow = Mathf.Min(rows,
            Mathf.CeilToInt((apparelScroll.y + listRect.height) / rowStride) + 1);

        for (int rowIndex = firstRow; rowIndex < lastRow; rowIndex++)
        {
            int firstIndex = rowIndex * columns;
            int lastIndex = Mathf.Min(visible.Count, firstIndex + columns);
            for (int index = firstIndex; index < lastIndex; index++)
            {
                ThingDef def = visible[index];
                int column = index - firstIndex;
                Rect tile = new(
                    column * (tileWidth + TileGap),
                    rowIndex * rowStride,
                    tileWidth,
                    TileHeight);

                Widgets.DrawMenuSection(tile);
                bool enabled = settings.IsApparelColorable(def.defName);
                if (enabled)
                    Widgets.DrawHighlightSelected(tile);

                // Clicking anywhere on the apparel tile toggles its dye permission.
                if (Widgets.ButtonInvisible(tile))
                {
                    enabled = !enabled;
                    settings.SetApparelColorable(def.defName, enabled);
                    mod.ApplyApparelColorSettings(new[] { def });
                }

                if (enabled)
                    Widgets.DrawHighlightSelected(tile);

                float iconSize = Mathf.Clamp(Mathf.Min(tileWidth - 12f, 64f), 40f, 64f);
                Rect iconRect = new(
                    tile.x + (tile.width - iconSize) * 0.5f,
                    tile.y + 3f,
                    iconSize,
                    iconSize);
                Widgets.DefIcon(iconRect, def, null, 1f, null, true);

                TextAnchor previousAnchor = Text.Anchor;
                bool previousWordWrap = Text.WordWrap;
                Text.Anchor = TextAnchor.MiddleCenter;
                Text.WordWrap = false;
                Rect tileLabelRect = new(tile.x + 3f, tile.y + 70f,
                    tile.width - 6f, 30f);
                string stateLabel = enabled
                    ? "LillyClothes_ColorTileEnabled".Translate()
                    : "LillyClothes_ColorTileDisabled".Translate();
                Widgets.Label(tileLabelRect,
                    Text.ClampTextWithEllipsis(tileLabelRect, def.LabelCap.ToString())
                    + "\\n" + stateLabel);
                Text.Anchor = previousAnchor;
                Text.WordWrap = previousWordWrap;

                TooltipHandler.TipRegion(tile,
                    def.LabelCap + "\n" + def.defName
                    + "\n" + (def.modContentPack?.Name ?? "Core"));
            }
        }
        Widgets.EndScrollView();
    }

    private List<ThingDef> GetApparelDefs()
    {
        // ThingDefs are fixed after startup. Cache this sorted catalog for the lifetime
        // of the window instead of scanning and sorting it again on every GUI frame.
        if (cachedApparelDefs == null)
        {
            cachedApparelDefs = DefDatabase<ThingDef>.AllDefsListForReading
                .Where(def => def != null && def.apparel != null && def.modContentPack == mod.ContentPack)
                .OrderBy(def => def.label ?? def.defName, StringComparer.OrdinalIgnoreCase)
                .ThenBy(def => def.defName, StringComparer.Ordinal)
                .ToList();
        }

        return cachedApparelDefs;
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
