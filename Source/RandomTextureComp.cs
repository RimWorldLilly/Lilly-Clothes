using System.Collections.Generic;
using Verse;

namespace Lilly.Clothes;

public class RandomTextureCompProperties : CompProperties
{
    public List<string> paths = new();

    public RandomTextureCompProperties()
    {
        compClass = typeof(RandomTextureComp);
    }
}

public class RandomTextureComp : ThingComp
{
    private string selectedPath;

    public string SelectedPath
    {
        get
        {
            var paths = ((RandomTextureCompProperties)props).paths;
            if (paths == null || paths.Count == 0)
                return null;
            if (selectedPath == null)
                selectedPath = paths.RandomElement();
            return selectedPath;
        }
    }

    public override void PostPostMake()
    {
        base.PostPostMake();
        _ = SelectedPath;
    }

    public override void PostExposeData()
    {
        base.PostExposeData();
        Scribe_Values.Look(ref selectedPath, "lillyRandomTexturePath");
    }
}
