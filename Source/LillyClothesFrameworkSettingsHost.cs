using System;
using System.Collections.Generic;
using System.Linq;
using System.Reflection;
using Lilly.Framework;
using Lilly.Framework.Application;
using Lilly.Framework.Integration;
using Lilly.Framework.Settings;
using Lilly.Framework.UI;
using Verse;

namespace Lilly.Clothes;

internal sealed class LillyClothesFrameworkSettingsHost : EquipmentSettingsPresetHostBase,
    IEquipmentSettingsWorktableFilter
{
    private readonly LillyClothesMod mod;
    private readonly Dictionary<ThingDef, List<CompProperties>> originalColorableComponents = new();
    private static bool customTabsLoaded;
    private static List<EquipmentSettingsTab> randomApparelTabs = new();

    public LillyClothesFrameworkSettingsHost(LillyClothesMod mod)
    {
        this.mod = mod;
    }

    public override string WindowTitle => "LillyClothes_ApparelSettingsTitle".Translate();
    public override ModContentPack Content => mod.Content;
    public override EquipmentPresetLibrary PresetLibrary => LillyClothesMod.Settings.FrameworkPresetLibrary;

    // Dyeing is controlled by a dedicated per-Def allow-list, not by a preset-wide Framework flag.
    public override EquipmentSettingsFeatures EnabledFeatures =>
        EquipmentSettingsFeatures.Apparel | EquipmentSettingsFeatures.ApparelAppearance;

    public override IEnumerable<ThingDef> GetTargets() =>
        DefDatabase<ThingDef>.AllDefsListForReading.Where(def =>
            def != null && def.apparel != null && def.modContentPack == Content
                && !IsRandomApparelDef(def));

    public bool IsWorktableAllowed(ThingDef worktable)
    {
        return worktable != null
            && !string.Equals(worktable.defName, "LillyRandomApparel_TailoringBench",
                StringComparison.Ordinal)
            && !string.Equals(worktable.modContentPack?.PackageId, "Lilly.RandomApparel",
                StringComparison.OrdinalIgnoreCase);
    }

    private static bool IsRandomApparelDef(ThingDef def)
    {
        return def != null
            && (string.Equals(def.defName, "LillyClothes_RandomTextureApparel",
                    StringComparison.Ordinal)
                || string.Equals(def.modContentPack?.PackageId, "Lilly.RandomApparel",
                    StringComparison.OrdinalIgnoreCase));
    }

    private bool RemoveForeignWorktablesFromPresets()
    {
        PresetLibrary.EnsureDefaults();
        bool changed = false;
        foreach (EquipmentPresetDefinition preset in PresetLibrary.Presets)
        {
            List<string> names = preset?.Profile?.RecipeUserDefNames;
            if (names == null)
                continue;

            int removed = names.RemoveAll(name =>
            {
                if (string.Equals(name, "LillyRandomApparel_TailoringBench",
                    StringComparison.Ordinal))
                    return true;
                ThingDef table = DefDatabase<ThingDef>.GetNamedSilentFail(name);
                return table != null
                    && string.Equals(table.modContentPack?.PackageId, "Lilly.RandomApparel",
                        StringComparison.OrdinalIgnoreCase);
            });
            changed |= removed > 0;
        }
        return changed;
    }

    public override IEnumerable<EquipmentSettingsTab> GetCustomTabs()
    {
        if (!customTabsLoaded)
        {
            customTabsLoaded = true;
            try
            {
                Type providerType = AppDomain.CurrentDomain.GetAssemblies()
                    .Select(assembly => assembly.GetType(
                        "Lilly.RandomApparel.RandomApparelSettingsTabProvider", false))
                    .FirstOrDefault(type => type != null);
                MethodInfo drawPanel = providerType?.GetMethod(
                    "DrawPanel", BindingFlags.Public | BindingFlags.Static);
                if (drawPanel != null)
                {
                    randomApparelTabs = new List<EquipmentSettingsTab>
                    {
                        new EquipmentSettingsTab(
                            "LillyRandomApparel_TexturePool",
                            "LillyRandomApparel_TabTitle".Translate(),
                            (rect, context) => drawPanel.Invoke(null, new object[] { rect }),
                            EquipmentSettingsTabPlacement.After,
                            EquipmentSettingsTabIds.ApparelAppearance,
                            1)
                    };
                }
            }
            catch (Exception exception)
            {
                Log.Warning("[Lilly-Clothes] Could not load the optional Lilly Random Apparel tab: " + exception);
            }
        }

        return randomApparelTabs;
    }

    public override void ApplyTargets(IReadOnlyList<ThingDef> targets)
    {
        List<ThingDef> selected = (targets ?? new List<ThingDef>())
            .Where(def => def != null && def.apparel != null && def.modContentPack == Content
                && !IsRandomApparelDef(def))
            .Distinct().ToList();

        bool removedForeignWorktables = RemoveForeignWorktablesFromPresets();

        foreach (ThingDef def in selected)
            CaptureOriginalColorableComponents(def);

        // Keep the per-Def dye allow-list as a post-processing override without
        // mutating the user's saved Framework appearance profile.
        PresetLibrary.EnsureDefaults();
        base.ApplyTargets(selected);

        foreach (ThingDef def in selected)
            ApplyColorableComponentSetting(def);

        ThingCategoryDef category =
            DefDatabase<ThingCategoryDef>.GetNamedSilentFail("LillyClothes_PresetCategory");
        if (category == null)
        {
            Log.Error("[Lilly-Clothes] 저장고 카테고리를 찾을 수 없습니다: LillyClothes_PresetCategory");
            return;
        }

        foreach (ThingDef def in selected)
        {
            def.thingCategories ??= new List<ThingCategoryDef>();
            if (!def.thingCategories.Contains(category))
                def.thingCategories.Add(category);
        }

        EquipmentSettingsApplier.RefreshSharedCaches(selected);
        if (removedForeignWorktables)
            mod.WriteSettings();
    }

    private void CaptureOriginalColorableComponents(ThingDef def)
    {
        if (originalColorableComponents.ContainsKey(def))
            return;

        List<CompProperties> original = (def.comps ?? new List<CompProperties>())
            .Where(IsColorableComponent)
            .ToList();
        originalColorableComponents.Add(def, original);
    }

    private void ApplyColorableComponentSetting(ThingDef def)
    {
        LillyClothesSettings settings = LillyClothesMod.Settings;
        if (def == null || settings == null)
            return;

        if (!settings.IsApparelColorable(def.defName))
        {
            def.comps?.RemoveAll(IsColorableComponent);
            def.ClearCachedData();
            return;
        }

        if (!originalColorableComponents.TryGetValue(def, out List<CompProperties> original)
            || original.Count == 0)
        {
            Log.Warning("[Lilly-Clothes] 염색 허용 설정을 적용했지만 원본 CompColorable을 찾지 못했습니다: "
                + def.defName);
            return;
        }

        def.comps ??= new List<CompProperties>();
        if (!def.comps.Any(IsColorableComponent))
            def.comps.AddRange(original);

        def.ClearCachedData();
    }

    private static bool IsColorableComponent(CompProperties comp)
    {
        return comp?.compClass != null
            && typeof(CompColorable).IsAssignableFrom(comp.compClass);
    }

    public override void WriteSettings() => mod.WriteSettings();
}
