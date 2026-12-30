using System;
using HarmonyLib;
using RimWorld;
using UnityEngine;
using Verse;

namespace Lilly.Clothes.Patches;

[HarmonyPatch(typeof(ApparelGraphicRecordGetter), nameof(ApparelGraphicRecordGetter.TryGetGraphicApparel))]
internal static class ApparelGraphicRecordGetterBodyTypeSuffixPatch
{
    private const string TargetLayerDefName = "LillyClothes_Layer_Overhead";

    [HarmonyPrefix]
    private static bool Prefix(
        Apparel apparel,
        BodyTypeDef bodyType,
        bool forStatue,
        ref ApparelGraphicRecord rec,
        ref bool __result)
    {
        // Keep the vanilla method for every other apparel layer.
        if (!string.Equals(
                apparel?.def?.apparel?.LastLayer?.defName,
                TargetLayerDefName,
                StringComparison.Ordinal))
        {
            return true;
        }

        // Mirror the vanilla method's null-body fallback and missing-graphic behavior.
        if (bodyType == null)
        {
            Log.Error("Getting apparel graphic with undefined body type.");
            bodyType = BodyTypeDefOf.Male;
        }

        string path = apparel.WornGraphicPath;
        if (path.NullOrEmpty())
        {
            rec = new ApparelGraphicRecord(null, null);
            __result = false;
            return false;
        }

        // The custom overhead layer uses the authored base path directly, without "_<BodyType>".
        // Preserve vanilla style shader and worn-mask selection for normal pawns and statues.
        Shader shader = ShaderDatabase.Cutout;
        if (!forStatue)
        {
            ThingStyleDef styleDef = apparel.StyleDef;
            if (styleDef?.graphicData?.shaderType != null)
            {
                shader = styleDef.graphicData.shaderType.Shader;
            }
            else if ((styleDef == null && apparel.def.apparel.useWornGraphicMask)
                || (styleDef != null && styleDef.UseWornGraphicMask))
            {
                shader = ShaderDatabase.CutoutComplex;
            }
        }

        Graphic graphic = GraphicDatabase.Get<Graphic_Multi>(
            path,
            shader,
            apparel.def.graphicData.drawSize,
            apparel.DrawColor);
        rec = new ApparelGraphicRecord(graphic, apparel);
        __result = true;
        return false;
    }
}
