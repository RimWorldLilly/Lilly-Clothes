using System;
using System.Collections.Generic;
using System.Linq;
using Lilly.Framework.Settings;
using Lilly.Framework.UI;
using System.Reflection;
using HarmonyLib;
using RimWorld;
using Verse;
using UnityEngine;

namespace Lilly.Clothes;

public sealed class LillyClothesMod : Mod
{
    public const string PackageId = "Lilly.Clothes";
    public static LillyClothesMod Instance { get; private set; }
    public static LillyClothesSettings Settings { get; private set; }
    public ModContentPack ContentPack => Content;

    private string bulkRecipeBillCountBuffer;
    private bool textureReloadQueued;
    private readonly LillyClothesFrameworkSettingsHost frameworkSettingsHost;

    private static readonly MethodInfo ResolveThingDefIconMethod =
        AccessTools.Method(typeof(ThingDef), "ResolveIcon");

    public void RestoreSettings(LillyClothesSettings source)
    {
        Settings.CopyFrom(source);
        Settings.EnsureDefaults();
        Settings.EnsureColorableApparelDefaults(Content);
        LillyClothesFrameworkPresetMigration.MigrateIfNeeded(Settings, Content);
        frameworkSettingsHost.ApplyTargets(frameworkSettingsHost.GetTargets().ToList());
        WriteSettings();
    }

    public LillyClothesMod(ModContentPack content) : base(content)
    {
        Instance = this;
        Settings = GetSettings<LillyClothesSettings>();
        Settings.EnsureDefaults();
        bulkRecipeBillCountBuffer = Settings.BulkRecipeBillCount.ToString();
        frameworkSettingsHost = new LillyClothesFrameworkSettingsHost(this);
        new Harmony(PackageId).PatchAll(Assembly.GetExecutingAssembly());

        LongEventHandler.ExecuteWhenFinished(() =>
        {
            Settings.EnsureDefaults();
            bool colorSettingsMigrated = Settings.EnsureColorableApparelDefaults(Content);
            bool migrated = LillyClothesFrameworkPresetMigration.MigrateIfNeeded(Settings, Content);
            List<ThingDef> apparel = frameworkSettingsHost.GetTargets().ToList();
            frameworkSettingsHost.ApplyTargets(apparel);
            if (colorSettingsMigrated || migrated || apparel.Count > 0)
                WriteSettings();
        });
    }

    public override string SettingsCategory() => Content.Name;

    public override void DoSettingsWindowContents(UnityEngine.Rect inRect)
    {
        const float actionButtonHeight = 30f;
        const float actionButtonGap = 8f;
        const float columnGap = 8f;
        float footerHeight = actionButtonHeight + 6f;
        float settingsHeight = UnityEngine.Mathf.Max(0f, inRect.height - footerHeight);
        float columnWidth = UnityEngine.Mathf.Max(0f, (inRect.width - columnGap * 2f) / 3f);

        bool previousGeneralLogs = Settings.EnableGeneralLogs;
        LillyClothesBulkRecipeBillMode previousBulkRecipeBillMode = Settings.BulkRecipeBillMode;
        int previousBulkRecipeBillCount = Settings.BulkRecipeBillCount;
        bool previousBulkRecipeBillIncludeEquipped = Settings.BulkRecipeBillIncludeEquipped;

        // Column 1: general appearance settings.
        UnityEngine.Rect appearanceRect = new(
            inRect.x, inRect.y, columnWidth, settingsHeight);
        Widgets.DrawMenuSection(appearanceRect);
        var appearanceListing = new Listing_Standard();
        appearanceListing.Begin(appearanceRect.ContractedBy(8f));
        appearanceListing.Label("LillyClothes_MainAppearanceSettingsHeader".Translate());
        appearanceListing.CheckboxLabeled(
            "LillyClothes_HideBaseBodyWhenWearingLillyClothes".Translate(),
            ref Settings.HideBaseBodyWhenWearingLillyClothes);
        appearanceListing.Label("LillyClothes_HideBaseBodyWhenWearingLillyClothes_Description".Translate());
        appearanceListing.CheckboxLabeled(
            "LillyClothes_HideBaseBodyForAllApparel".Translate(),
            ref Settings.HideBaseBodyForAllApparel);
        appearanceListing.Label("LillyClothes_HideBaseBodyForAllApparel_Description".Translate());
        appearanceListing.CheckboxLabeled(
            "LillyClothes_EnableGeneralLogs".Translate(),
            ref Settings.EnableGeneralLogs);
        appearanceListing.End();

        // Column 2: default Bill policy.
        UnityEngine.Rect billRect = new(
            appearanceRect.xMax + columnGap,
            inRect.y,
            columnWidth,
            settingsHeight);
        Widgets.DrawMenuSection(billRect);
        var billListing = new Listing_Standard();
        billListing.Begin(billRect.ContractedBy(8f));
        billListing.Label("LillyClothes_MainBillSettingsHeader".Translate());
        billListing.Label("LillyClothes_BulkBillPolicyHeader".Translate());
        if (billListing.ButtonTextLabeled(
            "LillyClothes_BulkBillRepeatMode".Translate(),
            GetBulkRecipeBillModeLabel()))
        {
            Find.WindowStack.Add(new FloatMenu(new List<FloatMenuOption>
            {
                new(BillRepeatModeDefOf.TargetCount.LabelCap.ToString(),
                    () => SetBulkRecipeBillMode(LillyClothesBulkRecipeBillMode.TargetCount)),
                new(BillRepeatModeDefOf.RepeatCount.LabelCap.ToString(),
                    () => SetBulkRecipeBillMode(LillyClothesBulkRecipeBillMode.RepeatCount)),
                new(BillRepeatModeDefOf.Forever.LabelCap.ToString(),
                    () => SetBulkRecipeBillMode(LillyClothesBulkRecipeBillMode.Forever))
            }));
        }

        if (Settings.BulkRecipeBillMode == LillyClothesBulkRecipeBillMode.TargetCount)
        {
            billListing.TextFieldNumericLabeled(
                "LillyClothes_BulkBillTargetCount".Translate(),
                ref Settings.BulkRecipeBillCount,
                ref bulkRecipeBillCountBuffer,
                1f,
                999999f);
        }
        else if (Settings.BulkRecipeBillMode == LillyClothesBulkRecipeBillMode.RepeatCount)
        {
            billListing.TextFieldNumericLabeled(
                "LillyClothes_BulkBillRepeatCount".Translate(),
                ref Settings.BulkRecipeBillCount,
                ref bulkRecipeBillCountBuffer,
                1f,
                999999f);
        }
        else
        {
            billListing.Label("LillyClothes_BulkBillForeverDescription".Translate());
        }

        billListing.CheckboxLabeled(
            "LillyClothes_BulkBillIncludeEquipped".Translate(),
            ref Settings.BulkRecipeBillIncludeEquipped);
        billListing.Label("LillyClothes_BulkBillIncludeEquippedDescription".Translate());
        billListing.Label("LillyClothes_BulkBillPolicyDescription".Translate());
        billListing.End();

        bool equippedSettingChanged =
            previousBulkRecipeBillIncludeEquipped != Settings.BulkRecipeBillIncludeEquipped;
        if (previousGeneralLogs != Settings.EnableGeneralLogs
            || previousBulkRecipeBillMode != Settings.BulkRecipeBillMode
            || previousBulkRecipeBillCount != Settings.BulkRecipeBillCount
            || equippedSettingChanged)
        {
            WriteSettings();
        }

        // Column 3: independent management tools, visually separate from both settings columns.
        UnityEngine.Rect toolsRect = new(
            billRect.xMax + columnGap,
            inRect.y,
            columnWidth,
            settingsHeight);
        Widgets.DrawMenuSection(toolsRect);
        UnityEngine.Rect toolsContent = toolsRect.ContractedBy(8f);
        Widgets.Label(new UnityEngine.Rect(toolsContent.x, toolsContent.y,
                toolsContent.width, 28f),
            "LillyClothes_ManagementToolsHeader".Translate());

        float toolButtonY = toolsContent.y + 36f;
        const float toolButtonHeight = 38f;
        const float toolButtonGap = 10f;

        UnityEngine.Rect presetButtonRect = new(
            toolsContent.x, toolButtonY, toolsContent.width, toolButtonHeight);
        TooltipHandler.TipRegion(presetButtonRect,
            "LillyClothes_OpenApparelSettingsTooltip".Translate());
        if (Widgets.ButtonText(presetButtonRect,
            "LillyClothes_OpenApparelSettings".Translate()))
        {
            Find.WindowStack.Add(new EquipmentSettingsWindow(frameworkSettingsHost));
        }

        toolButtonY += toolButtonHeight + toolButtonGap;
        UnityEngine.Rect colorButtonRect = new(
            toolsContent.x, toolButtonY, toolsContent.width, toolButtonHeight);
        TooltipHandler.TipRegion(colorButtonRect,
            "LillyClothes_OpenColorSettingsTooltip".Translate());
        if (Widgets.ButtonText(colorButtonRect,
            "LillyClothes_OpenColorSettings".Translate()))
        {
            Find.WindowStack.Add(new ApparelColorSettingsWindow(this));
        }

        toolButtonY += toolButtonHeight + toolButtonGap;
        UnityEngine.Rect reloadTexturesButtonRect = new(
            toolsContent.x, toolButtonY, toolsContent.width, toolButtonHeight);
        TooltipHandler.TipRegion(reloadTexturesButtonRect,
            "LillyClothes_ReloadTexturesTooltip".Translate());
        if (Widgets.ButtonText(reloadTexturesButtonRect,
            "LillyClothes_ReloadTextures".Translate()))
        {
            QueueTextureReload();
        }

        // Global actions are outside the three columns and span the full settings width.
        float footerY = inRect.yMax - actionButtonHeight;
        float halfButtonWidth = (inRect.width - actionButtonGap) * 0.5f;
        UnityEngine.Rect registerAllRect = new(
            inRect.x, footerY, halfButtonWidth, actionButtonHeight);
        TooltipHandler.TipRegion(registerAllRect,
            "LillyClothes_RegisterAllCurrentModRecipesTooltip".Translate());
        if (Widgets.ButtonText(registerAllRect,
            "LillyClothes_RegisterAllCurrentModRecipes".Translate()))
        {
            RegisterAllCurrentModRecipes();
        }

        UnityEngine.Rect removeAllRect = new(
            registerAllRect.xMax + actionButtonGap,
            footerY,
            halfButtonWidth,
            actionButtonHeight);
        TooltipHandler.TipRegion(removeAllRect,
            "LillyClothes_RemoveAllCurrentModRecipesTooltip".Translate());
        if (Widgets.ButtonText(removeAllRect,
            "LillyClothes_RemoveAllCurrentModRecipes".Translate()))
        {
            Find.WindowStack.Add(Dialog_MessageBox.CreateConfirmation(
                "LillyClothes_ConfirmRemoveAllCurrentModRecipes".Translate(),
                RemoveAllCurrentModRecipes,
                true));
        }
    }

    internal void ApplyApparelColorSettings(IEnumerable<ThingDef> apparelDefs)
    {
        List<ThingDef> targets = (apparelDefs ?? Enumerable.Empty<ThingDef>())
            .Where(def => def != null && def.apparel != null && def.modContentPack == Content)
            .Distinct().ToList();
        if (targets.Count == 0)
            return;

        frameworkSettingsHost.ApplyColorableSettings(targets);
        WriteSettings();
    }

    private static string GetBulkRecipeBillModeLabel()
    {
        return Settings.BulkRecipeBillMode switch
        {
            LillyClothesBulkRecipeBillMode.Forever => BillRepeatModeDefOf.Forever.LabelCap.ToString(),
            LillyClothesBulkRecipeBillMode.RepeatCount => BillRepeatModeDefOf.RepeatCount.LabelCap.ToString(),
            _ => BillRepeatModeDefOf.TargetCount.LabelCap.ToString()
        };
    }

    private void SetBulkRecipeBillMode(LillyClothesBulkRecipeBillMode mode)
    {
        Settings.BulkRecipeBillMode = mode;
        WriteSettings();
    }

    private void RemoveAllCurrentModRecipes()
    {
        LillyClothesApparelSettingsApplier.RemoveAllApparelRecipesFromWorkbenches(
            Settings, Content,
            out int disabledRecipeCount,
            out int removedBillCount,
            out int workbenchCount);
        WriteSettings();
        Messages.Message(
            "LillyClothes_AllCurrentModRecipesRemoved".Translate(
                disabledRecipeCount, workbenchCount, removedBillCount),
            MessageTypeDefOf.PositiveEvent,
            false);
    }

    private void RegisterAllCurrentModRecipes()
    {
        int recipeCount = LillyClothesApparelSettingsApplier.RegisterAllApparelRecipes(
            Settings, Content,
            out int addedBillCount, out int workbenchCount, out int existingBillCount,
            out int repeatFallbackBillCount, out int skippedBillCount);
        WriteSettings();
        if (recipeCount > 0)
        {
            Messages.Message(
                "LillyClothes_AllCurrentModRecipesRegistered".Translate(
                    recipeCount, addedBillCount, workbenchCount,
                    existingBillCount, repeatFallbackBillCount, skippedBillCount),
                MessageTypeDefOf.PositiveEvent, false);
        }
        else
        {
            Messages.Message("LillyClothes_NoCurrentModRecipesFound".Translate(),
                MessageTypeDefOf.RejectInput, false);
        }
    }


    private void QueueTextureReload()
    {
        if (textureReloadQueued)
            return;

        textureReloadQueued = true;
        int refreshedThingDefCount = 0;
        int refreshedPawnCount = 0;
        int failedThingDefCount = 0;

        LongEventHandler.QueueLongEvent(
            () =>
            {
                if (ResolveThingDefIconMethod == null)
                    throw new MissingMethodException(typeof(ThingDef).FullName, "ResolveIcon");

                // Reload only this mod's Texture2D assets. Do not call
                // ModContentPack.ReloadContent(), which also reloads assemblies.
                ModContentHolder<Texture2D> textureHolder = Content.GetContentHolder<Texture2D>();
                textureHolder.ClearDestroy();
                textureHolder.ReloadAll();

                // Graphic requests are shared globally, so clear the lookup cache
                // after this mod's texture holder has been repopulated.
                GraphicDatabase.Clear();

                refreshedThingDefCount = RefreshOwnedThingDefGraphics(out failedThingDefCount);
                refreshedPawnCount = RefreshLoadedPawnGraphics();
            },
            "LillyClothes_ReloadingTextures",
            false,
            exception =>
            {
                textureReloadQueued = false;
                Log.Error($"[{PackageId}] Texture reload failed: {exception}");
                Messages.Message(
                    "LillyClothes_TextureReloadFailed".Translate(),
                    MessageTypeDefOf.RejectInput,
                    false);
            },
            true,
            false,
            () =>
            {
                textureReloadQueued = false;
                Messages.Message(
                    "LillyClothes_TexturesReloaded".Translate(
                        refreshedThingDefCount, refreshedPawnCount, failedThingDefCount),
                    MessageTypeDefOf.PositiveEvent,
                    false);
            });
    }

    private int RefreshOwnedThingDefGraphics(out int failureCount)
    {
        int refreshedCount = 0;
        failureCount = 0;
        var visitedGraphicData = new HashSet<GraphicData>();

        foreach (ThingDef def in DefDatabase<ThingDef>.AllDefsListForReading)
        {
            if (def == null || def.modContentPack != Content)
                continue;

            try
            {
                ClearGraphicDataCache(def.graphicData, visitedGraphicData);
                if (def.graphicData != null)
                    def.graphic = def.graphicData.Graphic;

                // BuildableDef stores icon textures and materials after Def loading.
                // Recreate those cached fields from the reloaded texture resources.
                def.uiIcon = BaseContent.BadTex;
                def.uiIconMaterial = null;
                def.stuffUiIcons = null;
                def.uiIconAngle = 0f;

                if (!def.uiIconPath.NullOrEmpty())
                {
                    def.uiIcon = ContentFinder<Texture2D>.Get(def.uiIconPath, true);
                }
                else
                {
                    ResolveThingDefIconMethod.Invoke(def, null);
                }

                if (def.uiIconPathsStuff != null)
                {
                    def.stuffUiIcons = new Dictionary<StuffAppearanceDef, Texture2D>();
                    foreach (IconForStuffAppearance icon in def.uiIconPathsStuff)
                    {
                        def.stuffUiIcons.Add(
                            icon.Appearance,
                            ContentFinder<Texture2D>.Get(icon.IconPath, true));
                    }
                }

                refreshedCount++;
            }
            catch (Exception exception)
            {
                failureCount++;
                Log.Error(
                    $"[{PackageId}] Failed to refresh graphics for ThingDef '{def.defName}': {exception}");
            }
        }

        return refreshedCount;
    }

    private static void ClearGraphicDataCache(
        GraphicData graphicData,
        HashSet<GraphicData> visited)
    {
        if (graphicData == null || !visited.Add(graphicData))
            return;

        if (graphicData.attachments != null)
        {
            foreach (GraphicData attachment in graphicData.attachments)
                ClearGraphicDataCache(attachment, visited);
        }

        // CopyFrom resets GraphicData's private cached Graphic without reflection.
        graphicData.CopyFrom(graphicData);
    }

    private static int RefreshLoadedPawnGraphics()
    {
        int refreshedCount = 0;
        foreach (Map map in Find.Maps)
        {
            if (map?.mapPawns == null)
                continue;

            IReadOnlyList<Pawn> pawns = map.mapPawns.AllPawnsSpawned;
            for (int i = 0; i < pawns.Count; i++)
            {
                PawnRenderer renderer = pawns[i]?.Drawer?.renderer;
                if (renderer == null)
                    continue;

                renderer.SetAllGraphicsDirty();
                refreshedCount++;
            }
        }

        return refreshedCount;
    }

}