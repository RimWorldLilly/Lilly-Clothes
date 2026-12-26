using System;
using System.Collections.Generic;
using System.Linq;
using Verse;

namespace Lilly.Clothes;

internal static class LillyClothesCustomApparelLayerManager
{
    private static readonly Dictionary<string, ApparelLayerDef> RegisteredLayers =
        new(StringComparer.Ordinal);

    public static int RegisterAll(
        IEnumerable<LillyClothesCustomApparelLayerDefinition> definitions,
        ModContentPack content)
    {
        if (definitions == null || content == null)
            return 0;

        int registered = 0;
        foreach (LillyClothesCustomApparelLayerDefinition definition in definitions)
        {
            if (TryRegister(definition, content, out _, out string error))
            {
                registered++;
            }
            else
            {
                Log.Warning("[Lilly-Clothes] 커스텀 ApparelLayerDef 등록을 건너뜁니다: "
                    + (definition?.DefName ?? "(null)") + " / " + error);
            }
        }
        return registered;
    }

    public static bool IsValidDefName(string value)
    {
        if (string.IsNullOrWhiteSpace(value))
            return false;

        char first = value[0];
        if (!IsAsciiLetter(first))
            return false;

        for (int i = 1; i < value.Length; i++)
        {
            char character = value[i];
            if (!IsAsciiLetter(character)
                && !(character >= '0' && character <= '9')
                && character != '_')
                return false;
        }
        return true;
    }

    public static bool TryRegister(
        LillyClothesCustomApparelLayerDefinition definition,
        ModContentPack content,
        out ApparelLayerDef layer,
        out string error)
    {
        layer = null;
        error = string.Empty;

        if (definition == null)
        {
            error = "설정이 비어 있습니다.";
            return false;
        }

        definition.EnsureDefaults();
        if (!IsValidDefName(definition.DefName))
        {
            error = "DefName은 영문자로 시작하고 영문자·숫자·밑줄만 사용할 수 있습니다.";
            return false;
        }
        if (string.IsNullOrWhiteSpace(definition.Label))
        {
            error = "표시 이름이 비어 있습니다.";
            return false;
        }
        if (content == null)
        {
            error = "현재 모드의 ContentPack을 확인할 수 없습니다.";
            return false;
        }

        ApparelLayerDef existing =
            DefDatabase<ApparelLayerDef>.GetNamedSilentFail(definition.DefName);
        if (existing != null)
        {
            if (RegisteredLayers.TryGetValue(definition.DefName, out ApparelLayerDef owned)
                && ReferenceEquals(existing, owned))
            {
                existing.label = definition.Label;
                existing.drawOrder = definition.DrawOrder;
                existing.ClearCachedData();
                layer = existing;
                return true;
            }

            error = "같은 DefName을 사용하는 레이어가 이미 있습니다. 기존 Def는 변경하지 않습니다.";
            return false;
        }

        var created = new ApparelLayerDef
        {
            defName = definition.DefName,
            label = definition.Label,
            drawOrder = definition.DrawOrder,
            modContentPack = content,
            generated = true
        };
        created.ResolveDefNameHash();
        created.shortHash = CreateUniqueShortHash(created.defName);
        DefDatabase<ApparelLayerDef>.Add(created);
        DefDatabase<ApparelLayerDef>.InitializeShortHashDictionary();

        RegisteredLayers.Add(created.defName, created);
        layer = created;
        return true;
    }

    private static ushort CreateUniqueShortHash(string defName)
    {
        var used = new HashSet<ushort>(
            DefDatabase<ApparelLayerDef>.AllDefsListForReading
                .Where(item => item != null && item.shortHash != 0)
                .Select(item => item.shortHash));

        uint stableHash = unchecked((uint)GenText.StableStringHash(defName));
        ushort candidate = (ushort)(stableHash % 65535u);
        for (int attempt = 0; attempt < 65535; attempt++)
        {
            if (candidate != 0 && !used.Contains(candidate))
                return candidate;

            candidate++;
            if (candidate == 0)
                candidate = 1;
        }

        throw new InvalidOperationException(
            "ApparelLayerDef shortHash를 할당할 수 없습니다: " + defName);
    }

    private static bool IsAsciiLetter(char value)
    {
        return (value >= 'A' && value <= 'Z') || (value >= 'a' && value <= 'z');
    }
}
