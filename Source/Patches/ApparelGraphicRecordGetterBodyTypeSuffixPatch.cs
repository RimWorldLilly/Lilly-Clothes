using System;
using HarmonyLib;
using Lilly.Framework.Application;
using RimWorld;
using UnityEngine;
using Verse;

namespace Lilly.Clothes.Patches;

[HarmonyPatch(typeof(ApparelGraphicRecordGetter), nameof(ApparelGraphicRecordGetter.TryGetGraphicApparel))]
internal static class ApparelGraphicRecordGetterBodyTypeSuffixPatch
{
    [HarmonyPrefix]
    private static bool Prefix(
        Apparel apparel,
        BodyTypeDef bodyType,
        bool forStatue,
        ref ApparelGraphicRecord rec,
        ref bool __result)
    {
        // Keep the vanilla method for vanilla Overhead/EyeCover and every non-head layer.
        // Only custom layers ending in Overhead/EyeCover need the base path without "_<BodyType>".
        ApparelLayerDef lastLayer = apparel?.def?.apparel?.LastLayer;
        if (lastLayer == null
            || lastLayer == ApparelLayerDefOf.Overhead
            || lastLayer == ApparelLayerDefOf.EyeCover
            || !EquipmentApparelLayerUtility.IsHeadAttachedLayer(lastLayer))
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
