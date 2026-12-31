using System;
using System.Collections.Generic;
using System.Linq;
using Lilly.Framework;
using Lilly.Framework.Application;
using Lilly.Framework.Integration;
using Lilly.Framework.Settings;
using Lilly.Framework.UI;
using Verse;

namespace Lilly.Clothes;

internal sealed class LillyClothesFrameworkSettingsHost : EquipmentSettingsPresetHostBase
{
    private readonly LillyClothesMod mod;
    private readonly Dictionary<ThingDef, List<CompProperties>> originalColorableComponents = new();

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
            def != null && def.apparel != null && def.modContentPack == Content);

    public override void ApplyTargets(IReadOnlyList<ThingDef> targets)
    {
        List<ThingDef> selected = (targets ?? new List<ThingDef>())
            .Where(def => def != null && def.apparel != null && def.modContentPack == Content)
            .Distinct().ToList();

        foreach (ThingDef def in selected)
            CaptureOriginalColorableComponents(def);

        // Keep the per-Def dye allow-list as a post-processing override without
        // mutating the user's saved Framework appearance profile.
        PresetLibrary.EnsureDefaults();
        base.ApplyTargets(selected);

        foreach (ThingDef def in selected)
            ApplyColorableComponentSetting(def);

        // 상위 카테고리를 직접 붙이지 않고, 레이어 기준 하위 카테고리
        // (의류/악세사리)만 유지한다. XML 지정이 있어도 런타임에
        // 상위/반대 하위 카테고리가 섞였으면 정리한다.
        foreach (ThingDef def in selected)
            ApplySubcategory(def);

        EquipmentSettingsApplier.RefreshSharedCaches(selected);
    }

    /// <summary>
    /// Updates only the per-apparel dye component allow-list. This deliberately avoids
    /// EquipmentSettingsHostBase.ApplyTargets, which restores targets omitted from a
    /// partial target list to their original Def snapshots.
    /// </summary>
    public void ApplyColorableSettings(IReadOnlyList<ThingDef> targets)
    {
        List<ThingDef> selected = (targets ?? new List<ThingDef>())
            .Where(def => def != null && def.apparel != null && def.modContentPack == Content)
            .Distinct().ToList();

        foreach (ThingDef def in selected)
        {
            CaptureOriginalColorableComponents(def);
            ApplyColorableComponentSetting(def);
        }

        EquipmentSettingsApplier.RefreshSharedCaches(selected);
    }

    private static void ApplySubcategory(ThingDef def)
    {
        ThingCategoryDef parent =
            DefDatabase<ThingCategoryDef>.GetNamedSilentFail("LillyClothes_PresetCategory");
        ThingCategoryDef clothing =
            DefDatabase<ThingCategoryDef>.GetNamedSilentFail("LillyClothes_PresetCategory_Clothing");
        ThingCategoryDef accessory =
            DefDatabase<ThingCategoryDef>.GetNamedSilentFail("LillyClothes_PresetCategory_Accessory");
        if (clothing == null || accessory == null)
        {
            Log.Error("[Lilly-Clothes] 저장고 하위 카테고리를 찾을 수 없습니다: "
                + "LillyClothes_PresetCategory_Clothing / _Accessory");
            return;
        }

        ThingCategoryDef wanted = IsAccessory(def) ? accessory : clothing;
        ThingCategoryDef other = IsAccessory(def) ? clothing : accessory;
        def.thingCategories ??= new List<ThingCategoryDef>();
        if (parent != null)
            def.thingCategories.Remove(parent);
        def.thingCategories.Remove(other);
        if (!def.thingCategories.Contains(wanted))
            def.thingCategories.Add(wanted);
    }

    private static bool IsAccessory(ThingDef def)
    {
        // 모자·머리 장식(Overhead / LillyClothes_Layer_Overhead), 안경·마스크·귀걸이(EyeCover),
        // 옷 장식품(Layer_Belt)은 악세사리, 그 외(Outer/Top/Bottom)는 의류.
        return def.apparel?.layers != null && def.apparel.layers.Any(layer =>
            layer != null && (layer.defName == "Overhead"
                || layer.defName == "LillyClothes_Layer_Overhead"
                || layer.defName == "EyeCover"
                || layer.defName == "LillyClothes_Layer_Belt"));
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
