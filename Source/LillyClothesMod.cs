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

    public void RestoreSettings(LillyClothesSettings source)
    {
        Settings.CopyFrom(source);
        WriteSettings();
    }

    public LillyClothesMod(ModContentPack content) : base(content)
    {
        Instance = this;
        Settings = GetSettings<LillyClothesSettings>();
        Settings.EnsureDefaults();
        new Harmony(PackageId).PatchAll(Assembly.GetExecutingAssembly());

        LongEventHandler.ExecuteWhenFinished(() =>
        {
            Settings.EnsureDefaults();
            int updatedRecipes;
            LillyClothesApparelSettingsApplier.Apply(Settings, Content, out updatedRecipes);
        });
    }

    public override string SettingsCategory() => Content.Name;

    public override void DoSettingsWindowContents(UnityEngine.Rect inRect)
    {
        const float actionButtonHeight = 28f;
        const float actionButtonGap = 6f;
        float reservedHeight = actionButtonHeight * 2f + actionButtonGap + 4f;

        var listing = new Listing_Standard();
        listing.Begin(new UnityEngine.Rect(
            inRect.x,
            inRect.y,
            inRect.width,
            UnityEngine.Mathf.Max(0f, inRect.height - reservedHeight)));
        listing.CheckboxLabeled(
            "LillyClothes_HideBaseBodyWhenWearingLillyClothes".Translate(),
            ref Settings.HideBaseBodyWhenWearingLillyClothes);
        listing.Label("LillyClothes_HideBaseBodyWhenWearingLillyClothes_Description".Translate());
        listing.CheckboxLabeled(
            "LillyClothes_HideBaseBodyForAllApparel".Translate(),
            ref Settings.HideBaseBodyForAllApparel);
        listing.Label("LillyClothes_HideBaseBodyForAllApparel_Description".Translate());

        bool removeCompColorableBefore = Settings.RemoveCompColorable;
        listing.CheckboxLabeled(
            "LillyClothes_RemoveCompColorable".Translate(),
            ref Settings.RemoveCompColorable);
        listing.Label("LillyClothes_RemoveCompColorable_Description".Translate());
        bool previousGeneralLogs = Settings.EnableGeneralLogs;
        listing.CheckboxLabeled(
            "LillyClothes_EnableGeneralLogs".Translate(),
            ref Settings.EnableGeneralLogs);
        listing.End();
        if (previousGeneralLogs != Settings.EnableGeneralLogs)
            WriteSettings();

        if (removeCompColorableBefore != Settings.RemoveCompColorable)
        {
            WriteSettings();
            int updatedRecipes;
            LillyClothesApparelSettingsApplier.Apply(Settings, Content, out updatedRecipes);
            Messages.Message(
                "LillyClothes_ApparelColorSettingApplied".Translate(),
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

        UnityEngine.Rect settingsButtonRect = new(
            inRect.x,
            registerAllRect.yMax + actionButtonGap,
            inRect.width,
            actionButtonHeight);
        if (Widgets.ButtonText(
            settingsButtonRect,
            "LillyClothes_OpenApparelSettings".Translate()))
        {
            Find.WindowStack.Add(new ApparelSettingsWindow(this));
        }
    }

    private void RegisterAllCurrentModRecipes()
    {
        int updatedRecipeCount =
            LillyClothesApparelSettingsApplier.RegisterAllApparelRecipes(Settings, Content);
        WriteSettings();

        if (updatedRecipeCount > 0)
        {
            Messages.Message(
                "LillyClothes_AllCurrentModRecipesRegistered".Translate(updatedRecipeCount),
                MessageTypeDefOf.PositiveEvent,
                false);
        }
        else
        {
            Messages.Message(
                "LillyClothes_NoCurrentModRecipesFound".Translate(),
                MessageTypeDefOf.RejectInput,
                false);
        }
    }
}