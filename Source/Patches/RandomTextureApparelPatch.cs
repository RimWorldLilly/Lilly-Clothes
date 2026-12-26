using HarmonyLib;
using RimWorld;
using UnityEngine;
using Verse;

namespace Lilly.Clothes.Patches;

internal static class RandomTextureGraphicUtility
{
    public static string GetWornTexturePath(ThingDef sourceDef, BodyTypeDef bodyType)
    {
        string path = sourceDef?.apparel?.wornGraphicPath;
        if (string.IsNullOrWhiteSpace(path))
            path = sourceDef?.graphicData?.texPath;
        if (string.IsNullOrWhiteSpace(path))
            return null;

        if (sourceDef.apparel.LastLayer?.defName == "Overhead")
            return path;

        string requestedPath = path + "_" + (bodyType?.defName ?? BodyTypeDefOf.Thin.defName);
        if (HasDirectionalTextures(requestedPath))
            return requestedPath;

        string thinPath = path + "_" + BodyTypeDefOf.Thin.defName;
        if (HasDirectionalTextures(thinPath))
            return thinPath;

        return path;
    }

    public static bool HasDirectionalTextures(string path)
    {
        if (string.IsNullOrWhiteSpace(path))
            return false;

        return ContentFinder<Texture2D>.Get(path + "_north", false) != null
            || ContentFinder<Texture2D>.Get(path + "_east", false) != null
            || ContentFinder<Texture2D>.Get(path + "_south", false) != null;
    }

    public static Graphic GetWornGraphic(Apparel apparel, ThingDef sourceDef, BodyTypeDef bodyType)
    {
        string path = GetWornTexturePath(sourceDef, bodyType);
        if (string.IsNullOrWhiteSpace(path) || sourceDef?.graphicData == null)
            return null;

        return GraphicDatabase.Get<Graphic_Multi>(
            path,
            ShaderDatabase.Cutout,
            sourceDef.graphicData.drawSize,
            apparel.DrawColor);
    }
}

[HarmonyPatch(typeof(ApparelGraphicRecordGetter), nameof(ApparelGraphicRecordGetter.TryGetGraphicApparel))]
internal static class RandomTextureApparelWornGraphicPatch
{
    private static bool Prefix(Apparel apparel, BodyTypeDef bodyType,
        ref ApparelGraphicRecord rec, ref bool __result)
    {
        RandomTextureComp comp = apparel?.TryGetComp<RandomTextureComp>();
        ThingDef sourceDef = comp?.SelectedSourceDef;
        if (!RandomTextureComp.IsCompatibleSource(sourceDef))
            return true;

        Graphic graphic = RandomTextureGraphicUtility.GetWornGraphic(apparel, sourceDef, bodyType);
        if (graphic == null)
            return true;

        rec = new ApparelGraphicRecord(graphic, apparel);
        __result = true;
        return false;
    }
}

[HarmonyPatch(typeof(Thing), nameof(Thing.Graphic), MethodType.Getter)]
internal static class RandomTextureApparelGroundGraphicPatch
{
    private static void Postfix(Thing __instance, ref Graphic __result)
    {
        if (__instance is not Apparel apparel)
            return;

        ThingDef sourceDef = apparel.TryGetComp<RandomTextureComp>()?.SelectedSourceDef;
        if (!RandomTextureComp.IsCompatibleSource(sourceDef) || sourceDef.graphicData == null)
            return;

        string path = sourceDef.graphicData.texPath;
        if (string.IsNullOrWhiteSpace(path))
            path = sourceDef.apparel.wornGraphicPath;
        if (string.IsNullOrWhiteSpace(path))
            return;

        __result = GraphicDatabase.Get<Graphic_Multi>(
            path,
            ShaderDatabase.Cutout,
            sourceDef.graphicData.drawSize,
            apparel.DrawColor);
    }
}
