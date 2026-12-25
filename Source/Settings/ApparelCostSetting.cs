using Verse;

namespace Lilly.Clothes;

public sealed class ApparelCostSetting : IExposable
{
    public string ThingDefName;
    public int Count = 1;

    public ApparelCostSetting()
    {
    }

    public ApparelCostSetting(string thingDefName, int count)
    {
        ThingDefName = thingDefName;
        Count = count > 0 ? count : 1;
    }

    public void ExposeData()
    {
        Scribe_Values.Look(ref ThingDefName, "thingDefName");
        Scribe_Values.Look(ref Count, "count", 1);
    }
}
