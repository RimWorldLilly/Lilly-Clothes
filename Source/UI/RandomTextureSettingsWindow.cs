using System;
using System.Collections.Generic;
using System.Linq;
using Lilly.Clothes.Patches;
using RimWorld;
using UnityEngine;
using Verse;

namespace Lilly.Clothes;

public sealed class RandomTextureSettingsWindow : Window
{
    private const float ModPaneWidth = 220f;
    private const float TileGap = 6f;
    private const float TileHeight = 142f;
    private const float MinimumTileWidth = 118f;

    private readonly LillyClothesMod mod;
    private readonly LillyClothesSettings settings;
    private Vector2 modScroll;
    private Vector2 apparelScroll;
    private string modSearch = string.Empty;
    private string apparelSearch = string.Empty;
    private string selectedModName = string.Empty;
    private Rot4 previewDirection = Rot4.South;

    public RandomTextureSettingsWindow(LillyClothesMod mod)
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
        new(Mathf.Clamp(global::Verse.UI.screenWidth * 0.84f, 1000f, 1500f),
            Mathf.Clamp(global::Verse.UI.screenHeight * 0.84f, 680f, 1000f));

    protected override float Margin => 0f;

    public override void DoWindowContents(Rect inRect)
    {
        Widgets.DrawMenuSection(inRect);
        Rect content = inRect.ContractedBy(12f);

        Widgets.Label(new Rect(content.x, content.y, content.width, 28f),
            "LillyClothes_RandomTextureWindowTitle".Translate());
        Widgets.Label(new Rect(content.x, content.y + 30f, content.width, 48f),
            "LillyClothes_RandomTextureWindowDescription".Translate());

        float bodyY = content.y + 82f;
        Rect modRect = new(content.x, bodyY, ModPaneWidth, content.yMax - bodyY);
        Rect apparelRect = new(
            modRect.xMax + 8f,
            bodyY,
            content.width - ModPaneWidth - 8f,
            content.yMax - bodyY);

        DrawModPane(modRect);
        DrawApparelPane(apparelRect);
    }

    private void DrawModPane(Rect rect)
    {
        Widgets.DrawMenuSection(rect);
        Rect content = rect.ContractedBy(8f);
        Widgets.Label(new Rect(content.x, content.y, content.width, 24f),
            "LillyClothes_RandomTextureModSearch".Translate());
        modSearch = Widgets.TextField(
            new Rect(content.x, content.y + 25f, content.width, 26f),
            modSearch ?? string.Empty);

        List<string> modNames = GetAllApparel()
            .Select(GetModName)
            .Distinct(StringComparer.OrdinalIgnoreCase)
            .OrderBy(name => name, StringComparer.OrdinalIgnoreCase)
            .ToList();
        List<string> visibleMods = modNames
            .Where(name => string.IsNullOrWhiteSpace(modSearch)
                || name.IndexOf(modSearch, StringComparison.OrdinalIgnoreCase) >= 0)
            .ToList();

        Rect listRect = new(
            content.x,
            content.y + 58f,
            content.width,
            content.height - 58f);
        const float rowHeight = 32f;
        Rect viewRect = new(0f, 0f, listRect.width - 16f,
            Mathf.Max(listRect.height, (visibleMods.Count + 1) * rowHeight));
        Widgets.BeginScrollView(listRect, ref modScroll, viewRect);

        Rect allModsRect = new(0f, 0f, viewRect.width, rowHeight - 2f);
        DrawModEntry(allModsRect, string.Empty,
            "LillyClothes_RandomTextureAllMods".Translate());

        for (int i = 0; i < visibleMods.Count; i++)
        {
            Rect entryRect = new(0f, (i + 1) * rowHeight,
                viewRect.width, rowHeight - 2f);
            DrawModEntry(entryRect, visibleMods[i], visibleMods[i]);
        }

        Widgets.EndScrollView();
    }

    private void DrawModEntry(Rect rect, string modName, string label)
    {
        bool selected = string.Equals(selectedModName, modName, StringComparison.OrdinalIgnoreCase);
        if (selected)
            Widgets.DrawHighlightSelected(rect);

        Widgets.Label(new Rect(rect.x + 6f, rect.y, rect.width - 12f, rect.height), label);
        if (Widgets.ButtonInvisible(rect))
        {
            selectedModName = modName;
            apparelScroll = Vector2.zero;
        }
    }

    private void DrawApparelPane(Rect rect)
    {
        Widgets.DrawMenuSection(rect);
        Rect content = rect.ContractedBy(8f);

        float controlY = content.y;
        Widgets.Label(new Rect(content.x, controlY, 58f, 26f),
            "LillyClothes_SearchLabel".Translate());
        float directionWidth = 58f;
        float directionGap = 4f;
        float directionGroupWidth = directionWidth * 4f + directionGap * 3f;
        float searchWidth = Mathf.Max(120f,
            content.width - directionGroupWidth - 76f);
        apparelSearch = Widgets.TextField(
            new Rect(content.x + 62f, controlY, searchWidth, 26f),
            apparelSearch ?? string.Empty);

        Rect directionLabelRect = new(
            content.x + 66f + searchWidth,
            controlY,
            content.width - searchWidth - 66f,
            26f);
        TooltipHandler.TipRegion(directionLabelRect,
            "LillyClothes_RandomTextureDirection".Translate());

        float directionY = controlY + 31f;
        float directionButtonWidth = (content.width - directionGap * 3f) / 4f;
        Rot4[] directions = { Rot4.North, Rot4.East, Rot4.South, Rot4.West };
        string[] labels =
        {
            "LillyClothes_RandomTextureNorth".Translate(),
            "LillyClothes_RandomTextureEast".Translate(),
            "LillyClothes_RandomTextureSouth".Translate(),
            "LillyClothes_RandomTextureWest".Translate()
        };
        for (int i = 0; i < directions.Length; i++)
        {
            Rect buttonRect = new(
                content.x + i * (directionButtonWidth + directionGap),
                directionY,
                directionButtonWidth,
                27f);
            if (previewDirection == directions[i])
                Widgets.DrawHighlightSelected(buttonRect);
            if (Widgets.ButtonText(buttonRect, labels[i]))
                previewDirection = directions[i];
        }

        List<ThingDef> visible = GetApparelForSelectedMod()
            .Where(def => MatchesSearch(def, apparelSearch))
            .ToList();
        int poolCount = settings.RandomTextureSourceDefNames?.Count ?? 0;
        float infoY = directionY + 31f;
        Widgets.Label(new Rect(content.x, infoY, content.width, 22f),
            "LillyClothes_RandomTexturePoolCount".Translate(poolCount, visible.Count));

        float bulkY = infoY + 23f;
        float bulkGap = 6f;
        float bulkWidth = (content.width - bulkGap) * 0.5f;
        Rect addRect = new(content.x, bulkY, bulkWidth, 27f);
        Rect removeRect = new(content.x + bulkWidth + bulkGap, bulkY, bulkWidth, 27f);
        if (Widgets.ButtonText(addRect, "LillyClothes_RandomTextureAddVisible".Translate()))
            ChangeVisiblePool(visible, true);
        if (Widgets.ButtonText(removeRect, "LillyClothes_RandomTextureRemoveVisible".Translate()))
            ChangeVisiblePool(visible, false);

        Rect listRect = new(
            content.x,
            bulkY + 32f,
            content.width,
            content.yMax - (bulkY + 32f));
        if (visible.Count == 0)
        {
            Widgets.Label(new Rect(listRect.x, listRect.y + 8f, listRect.width, 30f),
                "LillyClothes_RandomTextureNoApparel".Translate());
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

        int firstRow = Mathf.Max(0, Mathf.FloorToInt(apparelScroll.y / rowStride) - 1);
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

                bool inPool = settings.RandomTextureSourceDefNames.Contains(def.defName);
                if (Widgets.ButtonInvisible(tile))
                {
                    if (inPool)
                        settings.RandomTextureSourceDefNames.RemoveAll(name => name == def.defName);
                    else if (!settings.RandomTextureSourceDefNames.Contains(def.defName))
                        settings.RandomTextureSourceDefNames.Add(def.defName);
                    inPool = !inPool;
                    mod.SaveRandomTextureSettings();
                }

                Widgets.DrawMenuSection(tile);
                if (inPool)
                    Widgets.DrawHighlightSelected(tile);
                DrawDirectionalPreview(def, new Rect(
                    tile.x + 4f, tile.y + 4f, tile.width - 8f, 92f));

                TextAnchor previousAnchor = Text.Anchor;
                bool previousWordWrap = Text.WordWrap;
                Text.Anchor = TextAnchor.MiddleCenter;
                Text.WordWrap = false;
                Rect itemNameRect = new(tile.x + 4f, tile.y + 98f,
                    tile.width - 8f, 20f);
                Widgets.Label(itemNameRect,
                    Text.ClampTextWithEllipsis(itemNameRect, def.LabelCap.ToString()));
                string status = inPool
                    ? "LillyClothes_RandomTexturePoolEnabled".Translate()
                    : "LillyClothes_RandomTexturePoolDisabled".Translate();
                Rect statusRect = new(tile.x + 4f, tile.y + 118f,
                    tile.width - 8f, 20f);
                Widgets.Label(statusRect,
                    Text.ClampTextWithEllipsis(statusRect, status));
                Text.Anchor = previousAnchor;
                Text.WordWrap = previousWordWrap;

                TooltipHandler.TipRegion(tile,
                    def.LabelCap + "\n" + def.defName
                    + "\n" + GetModName(def)
                    + "\n" + status);
            }
        }

        Widgets.EndScrollView();
    }

    private void DrawDirectionalPreview(ThingDef def, Rect rect)
    {
        string path = RandomTextureGraphicUtility.GetWornTexturePath(def, BodyTypeDefOf.Thin);
        if (!string.IsNullOrWhiteSpace(path))
        {
            try
            {
                Graphic graphic = GraphicDatabase.Get<Graphic_Multi>(
                    path, ShaderDatabase.Cutout, def.graphicData.drawSize, Color.white);
                Material material = graphic.MatAt(previewDirection);
                Texture texture = material?.mainTexture;
                if (texture != null)
                {
                    Widgets.DrawTextureFitted(rect, texture, 1f);
                    return;
                }
            }
            catch (Exception)
            {
                // Fall back to the Def icon when a mod uses a non-standard apparel graphic.
            }
        }

        Widgets.DefIcon(rect, def, null, 1f, null, true);
    }

    private void ChangeVisiblePool(List<ThingDef> visible, bool include)
    {
        settings.RandomTextureSourceDefNames ??= new List<string>();
        foreach (ThingDef def in visible)
        {
            if (include)
            {
                if (!settings.RandomTextureSourceDefNames.Contains(def.defName))
                    settings.RandomTextureSourceDefNames.Add(def.defName);
            }
            else
            {
                settings.RandomTextureSourceDefNames.RemoveAll(name => name == def.defName);
            }
        }
        mod.SaveRandomTextureSettings();
    }

    private List<ThingDef> GetApparelForSelectedMod()
    {
        return GetAllApparel()
            .Where(def => string.IsNullOrEmpty(selectedModName)
                || string.Equals(GetModName(def), selectedModName,
                    StringComparison.OrdinalIgnoreCase))
            .Where(def => MatchesSearch(def, apparelSearch))
            .ToList();
    }

    private static List<ThingDef> GetAllApparel()
    {
        return DefDatabase<ThingDef>.AllDefsListForReading
            .Where(RandomTextureComp.IsCompatibleSource)
            .OrderBy(def => GetModName(def), StringComparer.OrdinalIgnoreCase)
            .ThenBy(def => def.label ?? def.defName, StringComparer.OrdinalIgnoreCase)
            .ThenBy(def => def.defName, StringComparer.Ordinal)
            .ToList();
    }

    private static string GetModName(ThingDef def) =>
        def?.modContentPack?.Name ?? "Core";

    private static bool MatchesSearch(ThingDef def, string search)
    {
        if (string.IsNullOrWhiteSpace(search))
            return true;
        return (def.label ?? string.Empty).IndexOf(search, StringComparison.OrdinalIgnoreCase) >= 0
            || def.defName.IndexOf(search, StringComparison.OrdinalIgnoreCase) >= 0;
    }
}
