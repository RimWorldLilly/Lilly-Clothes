using System.Collections.Generic;
using System.Linq;
using Lilly.Framework.Settings;
using Lilly.Framework.UI;
using System.Reflection;
using HarmonyLib;
using RimWorld;
using Verse;

namespace Lilly.Clothes;

public sealed class LillyClothesMod : Mod
{
    public const string PackageId = "Lilly.Clothes";
    public static LillyClothesMod Instance { get; private set; }
    public static LillyClothesSettings Settings { get; private set; }
    public ModContentPack ContentPack => Content;

    private string bulkRecipeBillCountBuffer;
    private readonly LillyClothesFrameworkSettingsHost frameworkSettingsHost;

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
        const float actionButtonHeight = 28f;
        const float actionButtonGap = 6f;
        const float columnGap = 10f;
        float reservedHeight = actionButtonHeight * 2f + actionButtonGap + 4f;
        float settingsHeight = UnityEngine.Mathf.Max(0f, inRect.height - reservedHeight);
        float columnWidth = UnityEngine.Mathf.Max(0f, (inRect.width - columnGap) * 0.5f);

        bool previousGeneralLogs = Settings.EnableGeneralLogs;
        LillyClothesBulkRecipeBillMode previousBulkRecipeBillMode = Settings.BulkRecipeBillMode;
        int previousBulkRecipeBillCount = Settings.BulkRecipeBillCount;
        bool previousBulkRecipeBillIncludeEquipped = Settings.BulkRecipeBillIncludeEquipped;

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
        appearanceListing.Label("LillyClothes_ColorSettingsDescription".Translate());
        appearanceListing.CheckboxLabeled(
            "LillyClothes_EnableGeneralLogs".Translate(),
            ref Settings.EnableGeneralLogs);
        appearanceListing.End();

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

        // Synchronize this vanilla Bill flag on both existing and newly created Bills.
        billListing.CheckboxLabeled(
            "LillyClothes_BulkBillIncludeEquipped".Translate(),
            ref Settings.BulkRecipeBillIncludeEquipped);
        billListing.Label("LillyClothes_BulkBillIncludeEquippedDescription".Translate());
        billListing.Label("LillyClothes_BulkBillPolicyDescription".Translate());
        billListing.End();

        bool equippedSettingChanged =
            previousBulkRecipeBillIncludeEquipped != Settings.BulkRecipeBillIncludeEquipped;
        int updatedEquippedBills = equippedSettingChanged
            ? LillyClothesApparelSettingsApplier.ApplyBulkRecipeBillIncludeEquippedToExistingBills(
                Settings, Content)
            : 0;

        if (previousGeneralLogs != Settings.EnableGeneralLogs
            || previousBulkRecipeBillMode != Settings.BulkRecipeBillMode
            || previousBulkRecipeBillCount != Settings.BulkRecipeBillCount
            || equippedSettingChanged)
        {
            WriteSettings();
        }

        if (equippedSettingChanged && Current.Game?.Maps != null)
        {
            Messages.Message(
                "LillyClothes_EquippedItemSettingApplied".Translate(updatedEquippedBills),
                MessageTypeDefOf.PositiveEvent,
                false);
        }

        UnityEngine.Rect registerAllRect = new(
            inRect.x,
            inRect.yMax - reservedHeight + 2f,
            inRect.width,
            actionButtonHeight);
        TooltipHandler.TipRegion(
            registerAllRect,
            "LillyClothes_RegisterAllCurrentModRecipesTooltip".Translate());
        if (Widgets.ButtonText(
            registerAllRect,
            "LillyClothes_RegisterAllCurrentModRecipes".Translate()))
        {
            RegisterAllCurrentModRecipes();
        }

        float halfButtonWidth = (inRect.width - actionButtonGap) / 2f;
        UnityEngine.Rect settingsButtonRect = new(
            inRect.x,
            registerAllRect.yMax + actionButtonGap,
            halfButtonWidth,
            actionButtonHeight);
        if (Widgets.ButtonText(
            settingsButtonRect,
            "LillyClothes_OpenApparelSettings".Translate()))
        {
            Find.WindowStack.Add(new EquipmentSettingsWindow(frameworkSettingsHost));
        }

        UnityEngine.Rect colorSettingsButtonRect = new(
            settingsButtonRect.xMax + actionButtonGap,
            settingsButtonRect.y,
            halfButtonWidth,
            actionButtonHeight);
        if (Widgets.ButtonText(
            colorSettingsButtonRect,
            "LillyClothes_OpenColorSettings".Translate()))
        {
            Find.WindowStack.Add(new ApparelColorSettingsWindow(this));
        }
    }

    internal void ApplyApparelColorSettings(IEnumerable<ThingDef> apparelDefs)
    {
        List<ThingDef> targets = (apparelDefs ?? Enumerable.Empty<ThingDef>())
            .Where(def => def != null && def.apparel != null && def.modContentPack == Content)
            .Distinct().ToList();
        if (targets.Count == 0)
            return;

        frameworkSettingsHost.ApplyTargets(targets);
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

}