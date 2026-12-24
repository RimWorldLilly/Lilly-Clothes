using System.Reflection;
using HarmonyLib;
using Verse;

namespace Lilly.Clothes;

public sealed class LillyClothesMod : Mod
{
    public const string PackageId = "Lilly.Clothes";
    public static LillyClothesSettings Settings { get; private set; }

    public LillyClothesMod(ModContentPack content) : base(content)
    {
        Settings = GetSettings<LillyClothesSettings>();
        new Harmony(PackageId).PatchAll(Assembly.GetExecutingAssembly());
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
    }
}
