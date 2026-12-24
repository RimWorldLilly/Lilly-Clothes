using Verse;

namespace Lilly.Clothes;

public sealed class LillyClothesSettings : ModSettings
{
    public bool HideBaseBodyWhenWearingLillyClothes;

    public override void ExposeData()
    {
        base.ExposeData();
        Scribe_Values.Look(
            ref HideBaseBodyWhenWearingLillyClothes,
            "hideBaseBodyWhenWearingLillyClothes",
            false);
    }
}
