using System.Reflection;
using HarmonyLib;
using Verse;

namespace Lilly.Clothes;

public sealed class LillyClothesMod : Mod
{
    public const string PackageId = "Lilly.Clothes";
    public static LillyClothesMod Instance { get; private set; }
    public static LillyClothesSettings Settings { get; private set; }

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
        var listing = new Listing_Standard();
        listing.Begin(inRect);
        listing.CheckboxLabeled(
            "LillyClothes_HideBaseBodyWhenWearingLillyClothes".Translate(),
            ref Settings.HideBaseBodyWhenWearingLillyClothes);
        listing.Label("LillyClothes_HideBaseBodyWhenWearingLillyClothes_Description".Translate());
        listing.CheckboxLabeled(
            "LillyClothes_HideBaseBodyForAllApparel".Translate(),
            ref Settings.HideBaseBodyForAllApparel);
        listing.Label("LillyClothes_HideBaseBodyForAllApparel_Description".Translate());
        listing.End();

        UnityEngine.Rect buttonRect = new(
            inRect.x,
            inRect.yMax - 34f,
            inRect.width,
            28f);
        if (Widgets.ButtonText(buttonRect, "LillyClothes_OpenApparelSettings".Translate()))
        {
            Find.WindowStack.Add(new ApparelSettingsWindow(this));
        }
    }
}
