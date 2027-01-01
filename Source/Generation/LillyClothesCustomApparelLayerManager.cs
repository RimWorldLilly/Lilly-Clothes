using System.Collections.Generic;
using System.Linq;
using Lilly.Framework.Application;
using Lilly.Framework.Settings;
using Verse;

namespace Lilly.Clothes;

/// <summary>
/// Compatibility adapter for the persisted Lilly-Clothes layer settings.
/// Actual Def registration and collision handling are centralized in Lilly Framework.
/// </summary>
internal static class LillyClothesCustomApparelLayerManager
{
    public static int RegisterAll(
        IEnumerable<LillyClothesCustomApparelLayerDefinition> definitions,
        ModContentPack content)
    {
        if (definitions == null || content == null)
            return 0;

        IEnumerable<EquipmentCustomApparelLayer> sharedDefinitions = definitions
            .Where(item => item != null)
            .Select(item => new EquipmentCustomApparelLayer
            {
                DefName = item.DefName,
                Label = item.Label,
                DrawOrder = item.DrawOrder
            });

        return EquipmentApparelLayerManager.RegisterAll(sharedDefinitions, content);
    }

    public static bool IsValidDefName(string value)
    {
        return EquipmentApparelLayerManager.IsValidDefName(value);
    }
}
