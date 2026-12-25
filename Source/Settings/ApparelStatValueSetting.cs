using Verse;

namespace Lilly.Clothes;

public sealed class ApparelStatValueSetting : IExposable
{
    public string StatDefName;
    public bool Enabled;
    public float Value;

    public ApparelStatValueSetting()
    {
    }

    public ApparelStatValueSetting(string statDefName, float value)
    {
        StatDefName = statDefName;
        Value = value;
        Enabled = false;
    }

    public void ExposeData()
    {
        Scribe_Values.Look(ref StatDefName, "statDefName");
        Scribe_Values.Look(ref Enabled, "enabled", false);
        Scribe_Values.Look(ref Value, "value", 0f);
    }
}
