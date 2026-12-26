using HarmonyLib;
using RimWorld;
using UnityEngine;
using Verse;

namespace Lilly.Clothes.Patches;

// Only the opt-in component is affected. The selected path is saved per item.
[HarmonyPatch(typeof(ApparelGraphicRecordGetter), nameof(ApparelGraphicRecordGetter.TryGetGraphicApparel))]
internal static class RandomTextureApparelPatch
{
    private static bool Prefix(Apparel apparel, BodyTypeDef bodyType,
        ref ApparelGraphicRecord rec, ref bool __result)
    {
        var comp = apparel.TryGetComp<RandomTextureComp>();
        string path = comp?.SelectedPath;
        if (string.IsNullOrEmpty(path))
            return true;

        bodyType ??= BodyTypeDefOf.Male;
        if (apparel.def.apparel.LastLayer != ApparelLayerDefOf.Overhead)
            path += "_" + bodyType.defName;

        Graphic graphic = GraphicDatabase.Get<Graphic_Multi>(path, ShaderDatabase.Cutout,
            apparel.def.graphicData.drawSize, apparel.DrawColor);
        rec = new ApparelGraphicRecord(graphic, apparel);
        __result = true;
        return false;
    }
}

// Ground and inventory graphic, without changing the shared ThingDef.
[HarmonyPatch(typeof(Thing), nameof(Thing.Graphic), MethodType.Getter)]
internal static class RandomTextureThingGraphicPatch
{
    private static void Postfix(Thing __instance, ref Graphic __result)
    {
        if (__instance is not Apparel apparel)
            return;
        var comp = apparel.TryGetComp<RandomTextureComp>();
        string path = comp?.SelectedPath;
        if (string.IsNullOrEmpty(path))
            return;
        __result = GraphicDatabase.Get<Graphic_Multi>(path, ShaderDatabase.Cutout,
            apparel.def.graphicData.drawSize, apparel.DrawColor);
    }
}
