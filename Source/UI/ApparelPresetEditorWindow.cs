using System;
using System.Collections.Generic;
using System.Globalization;
using System.Linq;
using RimWorld;
using UnityEngine;
using Verse;

namespace Lilly.Clothes;

public sealed class ApparelPresetEditorWindow : Window
{
    private enum EditorTab
    {
        General,
        Stats,
        ThingCategories,
        TradeTags,
        CraftingMaterials,
        CraftingOptions,
        RecipeWorktables,
        ApparelTags,
        BodyParts,
        ApparelLayers,
        ApplyTargets
    }

    private sealed class TagGroup
    {
        public string Key;
        public string Label;
        public List<string> Values = new();
    }

    private static string copiedListType;
    private static List<string> copiedListValues;
    private static EditorTab? copiedTabType;
    private static LillyClothesApparelPreset copiedTabSnapshot;
    private static LillyClothesCommonStatPreset copiedCommonStats;

    private readonly LillyClothesMod mod;
    private readonly LillyClothesSettings settings;
    private readonly Dictionary<EditorTab, Vector2> tabScroll = new();
    private Vector2 presetListScroll;
    private readonly HashSet<string> collapsedPresetCategories = new(StringComparer.Ordinal);
    private readonly HashSet<string> collapsedPickerGroups = new(StringComparer.Ordinal);
    private readonly Dictionary<string, string> numberBuffers = new(StringComparer.Ordinal);
    private string selectedCategoryId;
    private string selectedPresetId;
    private EditorTab selectedTab = EditorTab.General;
    private string presetSearch = string.Empty;
    private string categoryNameBuffer = string.Empty;
    private string editingCategoryId = string.Empty;
    private string editingCategoryName = string.Empty;
    private string targetSearch = string.Empty;
    private string pickerSearch = string.Empty;
    private string tagSearch = string.Empty;
    private string statSearch = string.Empty;
    private string materialSearch = string.Empty;
    private string comparisonDefName;
    private string customLayerDefName = "LillyClothes_CustomLayer";
    private string customLayerLabel = "커스텀 의류 레이어";
    private string customLayerDrawOrder = "0";
    private string optionListName = string.Empty;
    private string tabTemplateName = string.Empty;
    private string commonStatPresetName = string.Empty;
    private string backupName = "기본 설정";
    private string selectedBackup;

    private const float TileSize = 106f;
    private const float TileGap = 5f;

    public ApparelPresetEditorWindow(LillyClothesMod mod)
    {
        this.mod = mod;
        settings = LillyClothesMod.Settings;
        settings.EnsureDefaults();
        settings.EnsureTargetAssignments(mod.ContentPack);

        selectedCategoryId = settings.GetDefaultPreset()?.CategoryId;
        selectedPresetId = settings.GetDefaultPreset()?.Id;

        forcePause = false;
        absorbInputAroundWindow = true;
        closeOnClickedOutside = false;
        doCloseX = true;
        doCloseButton = false;
        draggable = false;
        resizeable = true;
        preventCameraMotion = true;
    }

    public override Vector2 InitialSize =>
        new(Mathf.Max(1120f, Verse.UI.screenWidth * 0.94f),
            Mathf.Max(720f, Verse.UI.screenHeight * 0.90f));

    protected override float Margin => 0f;

    public override void DoWindowContents(Rect inRect)
    {
        Widgets.DrawMenuSection(inRect);
        Rect content = inRect.ContractedBy(8f);
        DrawHeader(new Rect(content.x, content.y, content.width, 30f));
        Rect main = new(content.x, content.y + 35f, content.width, content.height - 70f);
        DrawPresetManager(main);
        Rect footer = new(content.x, content.yMax - 29f, content.width, 26f);
        DrawFooter(footer);
    }

    public override void PreClose()
    {
        base.PreClose();
        mod.WriteSettings();
    }

    private LillyClothesApparelPreset CurrentPreset =>
        settings.ApparelPresets.FirstOrDefault(item => item.Id == selectedPresetId)
        ?? settings.GetDefaultPreset();

    private void DrawHeader(Rect rect)
    {
        LillyClothesApparelPreset preset = CurrentPreset;
        const float gap = 5f;
        const float backupSaveWidth = 74f;
        const float backupLoadWidth = 74f;
        const float backupNameWidth = 150f;
        const float saveWidth = 62f;
        float rightWidth = backupNameWidth + backupSaveWidth + backupLoadWidth
            + saveWidth + gap * 3f;
        Rect title = new(rect.x, rect.y, Mathf.Max(150f, rect.width - rightWidth - gap), rect.height);
        Widgets.Label(title, "Lilly-Clothes · 의류 Def 프리셋 편집");
        TooltipHandler.TipRegion(title,
            "Lilly-Clothes가 소유한 의류·헤드웨어 Def를 직접 수정합니다. 새 ThingDef나 복제 Def는 생성하지 않습니다.");

        float x = title.xMax + gap;
        Rect backupNameRect = new(x, rect.y, backupNameWidth, rect.height);
        backupName = Widgets.TextField(backupNameRect, backupName ?? string.Empty);
        TooltipHandler.TipRegion(backupNameRect, "전체 설정 백업 파일 이름");

        x = backupNameRect.xMax + gap;
        Rect saveBackup = new(x, rect.y, backupSaveWidth, rect.height);
        if (Widgets.ButtonText(saveBackup, "백업 저장"))
            SaveBackup();

        x = saveBackup.xMax + gap;
        Rect loadBackup = new(x, rect.y, backupLoadWidth, rect.height);
        List<string> backups = ApparelPresetBackupManager.GetBackupNames();
        if (Widgets.ButtonText(loadBackup, "백업 불러오기") && backups.Count > 0)
        {
            Find.WindowStack.Add(new FloatMenu(backups.Select(name =>
                new FloatMenuOption(name, () => selectedBackup = name)).ToList()));
        }
        TooltipHandler.TipRegion(loadBackup,
            string.IsNullOrWhiteSpace(selectedBackup) ? "저장된 백업을 먼저 선택하세요." : "선택된 백업: " + selectedBackup);

        x = loadBackup.xMax + gap;
        Rect loadSelected = new(x, rect.y, backupLoadWidth, rect.height);
        bool canLoad = !string.IsNullOrWhiteSpace(selectedBackup)
            && backups.Contains(selectedBackup, StringComparer.OrdinalIgnoreCase);
        if (!canLoad) GUI.color = Color.gray;
        if (Widgets.ButtonText(loadSelected, "복원") && canLoad)
        {
            Find.WindowStack.Add(Dialog_MessageBox.CreateConfirmation(
                "'" + selectedBackup + "' 백업으로 Lilly-Clothes 전체 설정을 교체할까요?",
                () => RestoreBackup(selectedBackup),
                true,
                "설정 백업 복원"));
        }
        GUI.color = Color.white;
    }

    private void DrawPresetManager(Rect rect)
    {
        const float gap = 7f;
        float leftWidth = Mathf.Clamp(rect.width * 0.23f, 245f, 330f);
        Rect left = new(rect.x, rect.y, leftWidth, rect.height);
        Rect right = new(left.xMax + gap, rect.y, rect.xMax - left.xMax - gap, rect.height);
        DrawPresetList(left);
        DrawPresetEditor(right);
    }

    private void DrawPresetList(Rect rect)
    {
        Widgets.DrawMenuSection(rect);
        Rect inner = rect.ContractedBy(6f);
        float y = inner.y;
        Widgets.Label(new Rect(inner.x, y, inner.width, 23f), "분류 및 프리셋");
        y += 24f;

        const float rowHeight = 23f;
        const float searchLabelWidth = 48f;
        Widgets.Label(new Rect(inner.x, y, searchLabelWidth, rowHeight), "검색 :");
        presetSearch = Widgets.TextField(
            new Rect(inner.x + searchLabelWidth, y, inner.width - searchLabelWidth, rowHeight),
            presetSearch ?? string.Empty);
        y += 26f;

        const float categoryLabelWidth = 55f;
        const float addWidth = 70f;
        Widgets.Label(new Rect(inner.x, y, categoryLabelWidth, rowHeight), "새 분류");
        Rect categoryField = new(inner.x + categoryLabelWidth, y,
            Mathf.Max(50f, inner.width - categoryLabelWidth - addWidth - 4f), rowHeight);
        categoryNameBuffer = Widgets.TextField(categoryField, categoryNameBuffer ?? string.Empty);
        Rect addCategory = new(categoryField.xMax + 4f, y, addWidth, rowHeight);
        if (Widgets.ButtonText(addCategory, "분류 추가"))
            AddCategory();
        y += 27f;

        float halfWidth = (inner.width - 4f) * 0.5f;
        if (Widgets.ButtonText(new Rect(inner.x, y, halfWidth, 24f), "+ 새 프리셋"))
            CreatePreset();
        if (Widgets.ButtonText(new Rect(inner.x + halfWidth + 4f, y, halfWidth, 24f), "선택 복제"))
            DuplicatePreset();
        y += 28f;

        Rect listRect = new(inner.x, y, inner.width, Mathf.Max(0f, inner.yMax - y));
        string query = (presetSearch ?? string.Empty).Trim();
        float contentHeight = 0f;
        foreach (LillyClothesApparelPresetCategory category in settings.PresetCategories
            .OrderBy(item => item.Name, StringComparer.OrdinalIgnoreCase))
        {
            List<LillyClothesApparelPreset> visible = settings.ApparelPresets
                .Where(item => item.CategoryId == category.Id)
                .Where(item => query.Length == 0
                    || category.Name.IndexOf(query, StringComparison.OrdinalIgnoreCase) >= 0
                    || item.Name.IndexOf(query, StringComparison.OrdinalIgnoreCase) >= 0)
                .ToList();
            if (visible.Count == 0 && query.Length > 0)
                continue;
            contentHeight += 28f;
            if (query.Length > 0 || !collapsedPresetCategories.Contains(category.Id))
                contentHeight += visible.Count * 48f;
        }

        Rect view = new(0f, 0f, Mathf.Max(0f, listRect.width - 16f),
            Mathf.Max(listRect.height, contentHeight + 4f));
        Vector2 scroll = presetListScroll;
        Widgets.BeginScrollView(listRect, ref scroll, view);
        float rowY = 0f;
        foreach (LillyClothesApparelPresetCategory category in settings.PresetCategories
            .OrderBy(item => item.Name, StringComparer.OrdinalIgnoreCase))
        {
            List<LillyClothesApparelPreset> visible = settings.ApparelPresets
                .Where(item => item.CategoryId == category.Id)
                .Where(item => query.Length == 0
                    || category.Name.IndexOf(query, StringComparison.OrdinalIgnoreCase) >= 0
                    || item.Name.IndexOf(query, StringComparison.OrdinalIgnoreCase) >= 0)
                .OrderBy(item => item.Name, StringComparer.OrdinalIgnoreCase).ToList();
            if (visible.Count == 0 && query.Length > 0)
                continue;

            bool collapsed = query.Length == 0 && collapsedPresetCategories.Contains(category.Id);
            Rect header = new(0f, rowY, view.width - 3f, 25f);
            if (category.Id == selectedCategoryId)
                Widgets.DrawHighlightSelected(header);
            else
                Widgets.DrawBoxSolid(header, new Color(0.12f, 0.14f, 0.17f, 0.75f));

            float actionWidth = 38f;
            float labelWidth = Mathf.Max(60f, header.width - actionWidth * 2f - 10f);
            Rect labelRect = new(header.x + 4f, header.y, labelWidth, header.height);
            if (Widgets.ButtonInvisible(labelRect))
            {
                selectedCategoryId = category.Id;
                if (collapsed) collapsedPresetCategories.Remove(category.Id);
                else collapsedPresetCategories.Add(category.Id);
            }
            Widgets.Label(labelRect,
                (collapsed ? "▶ " : "▼ ") + category.Name + " (" + settings.ApparelPresets.Count(item => item.CategoryId == category.Id) + ")");

            Rect renameRect = new(labelRect.xMax + 2f, rowY + 1f, actionWidth, 23f);
            if (Widgets.ButtonText(renameRect, "이름"))
            {
                editingCategoryId = category.Id;
                editingCategoryName = category.Name;
            }
            Rect deleteRect = new(renameRect.xMax + 2f, rowY + 1f, actionWidth, 23f);
            bool canDelete = settings.PresetCategories.Count > 1;
            if (!canDelete) GUI.color = Color.gray;
            if (Widgets.ButtonText(deleteRect, "삭제") && canDelete)
                DeleteCategory(category);
            GUI.color = Color.white;
            rowY += 28f;

            if (editingCategoryId == category.Id)
            {
                Rect editField = new(8f, rowY, Mathf.Max(40f, view.width - 90f), 23f);
                editingCategoryName = Widgets.TextField(editField, editingCategoryName ?? category.Name);
                if (Widgets.ButtonText(new Rect(editField.xMax + 3f, rowY, 38f, 23f), "저장"))
                {
                    if (!string.IsNullOrWhiteSpace(editingCategoryName))
                        category.Name = editingCategoryName.Trim();
                    editingCategoryId = string.Empty;
                    mod.WriteSettings();
                }
                if (Widgets.ButtonText(new Rect(editField.xMax + 43f, rowY, 38f, 23f), "취소"))
                    editingCategoryId = string.Empty;
                rowY += 26f;
            }

            if (!collapsed)
            {
                foreach (LillyClothesApparelPreset preset in visible)
                {
                    Rect presetRect = new(8f, rowY, view.width - 11f, 44f);
                    if (preset.Id == selectedPresetId) Widgets.DrawHighlightSelected(presetRect);
                    else if (Mouse.IsOver(presetRect)) Widgets.DrawHighlight(presetRect);
                    if (Widgets.ButtonInvisible(presetRect))
                    {
                        selectedPresetId = preset.Id;
                        selectedCategoryId = preset.CategoryId;
                    }

                    Rect nameRect = new(presetRect.x + 5f, presetRect.y + 2f,
                        presetRect.width - 10f, 19f);
                    Widgets.Label(nameRect, (preset.IsDefault ? "★ " : string.Empty) + preset.Name);
                    int assigned = GetOwnApparelDefs().Count(def =>
                settings.GetAssignedPresetId(def.defName) == preset.Id);
                    Rect summary = new(presetRect.x + 5f, presetRect.y + 21f,
                        presetRect.width - 10f, 18f);
                    Widgets.Label(summary, "적용대상 " + assigned + "개");
                    rowY += 47f;
                }
            }
        }
        Widgets.EndScrollView();
        presetListScroll = scroll;
    }

    private void DrawPresetEditor(Rect rect)
    {
        Widgets.DrawMenuSection(rect);
        LillyClothesApparelPreset preset = CurrentPreset;
        if (preset == null)
        {
            Widgets.Label(rect.ContractedBy(10f), "프리셋을 선택하거나 새 프리셋을 만드세요.");
            return;
        }

        Rect inner = rect.ContractedBy(7f);
        Rect nameLabel = new(inner.x, inner.y, 76f, 25f);
        Widgets.Label(nameLabel, "프리셋 이름");
        Rect nameField = new(nameLabel.xMax + 3f, inner.y,
            Mathf.Min(260f, inner.width * 0.33f), 25f);
        preset.Name = Widgets.TextField(nameField, preset.Name ?? string.Empty);

        float rightX = nameField.xMax + 6f;
        Rect categoryRect = new(rightX, inner.y,
            Mathf.Min(170f, inner.width * 0.22f), 25f);
        if (Widgets.ButtonText(categoryRect,
            settings.PresetCategories.FirstOrDefault(item => item.Id == preset.CategoryId)?.Name ?? "분류 선택"))
        {
            Find.WindowStack.Add(new FloatMenu(settings.PresetCategories.Select(category =>
                new FloatMenuOption(category.Name, () => preset.CategoryId = category.Id)).ToList()));
        }

        rightX = categoryRect.xMax + 4f;
        Rect defaultRect = new(rightX, inner.y, 86f, 25f);
        if (Widgets.ButtonText(defaultRect, preset.IsDefault ? "기본 프리셋" : "기본 지정"))
            SetDefaultPreset(preset);

        rightX = defaultRect.xMax + 4f;
        Rect deleteRect = new(rightX, inner.y, 72f, 25f);
        bool canDelete = !preset.IsDefault && settings.ApparelPresets.Count > 1;
        if (!canDelete) GUI.color = Color.gray;
        if (Widgets.ButtonText(deleteRect, "프리셋 삭제") && canDelete)
            Find.WindowStack.Add(Dialog_MessageBox.CreateConfirmation(
                "'" + preset.Name + "' 프리셋을 삭제할까요? 해당 적용대상은 기본 프리셋으로 돌아갑니다.",
                () => DeletePreset(preset), true, "프리셋 삭제"));
        GUI.color = Color.white;

        Rect tabsRect = new(inner.x, inner.y + 30f, inner.width, 53f);
        DrawTabs(tabsRect);
        Rect actionBar = new(inner.x, tabsRect.yMax + 4f, inner.width, 25f);
        DrawTabActionBar(actionBar, preset);

        Rect content = new(inner.x, actionBar.yMax + 4f, inner.width,
            Mathf.Max(60f, inner.yMax - actionBar.yMax - 4f));
        DrawSelectedTab(content, preset);
    }

    private void DrawTabs(Rect rect)
    {
        string[] labels =
        {
            "기본", "스탯", "ThingCategory", "거래 태그", "제작 재료",
            "제작 옵션", "레시피 제작대", "Apparel Tags", "Body Parts",
            "Apparel Layers", "적용대상"
        };
        EditorTab[] tabs = (EditorTab[])Enum.GetValues(typeof(EditorTab));
        float width = (rect.width - (tabs.Length - 1) * 3f) / tabs.Length;
        for (int i = 0; i < tabs.Length; i++)
        {
            Rect tabRect = new(rect.x + i * (width + 3f), rect.y, width, rect.height);
            bool selected = selectedTab == tabs[i];
            if (selected)
                Widgets.DrawBoxSolidWithOutline(tabRect,
                    new Color(0.18f, 0.34f, 0.49f, 1f),
                    new Color(0.70f, 0.82f, 0.95f, 1f), 2);
            else if (Mouse.IsOver(tabRect))
                Widgets.DrawBoxSolidWithOutline(tabRect,
                    new Color(0.24f, 0.29f, 0.35f, 1f),
                    new Color(0.62f, 0.69f, 0.77f, 1f));
            else
                Widgets.DrawBoxSolidWithOutline(tabRect,
                    new Color(0.13f, 0.15f, 0.18f, 1f),
                    new Color(0.34f, 0.38f, 0.43f, 1f));

            TextAnchor oldAnchor = Text.Anchor;
            Color oldColor = GUI.color;
            Text.Anchor = TextAnchor.MiddleCenter;
            GUI.color = selected ? Color.white : new Color(0.83f, 0.86f, 0.89f, 1f);
            Widgets.Label(tabRect.ContractedBy(2f), labels[i]);
            GUI.color = oldColor;
            Text.Anchor = oldAnchor;
            if (Widgets.ButtonInvisible(tabRect))
            {
                selectedTab = tabs[i];
                pickerSearch = string.Empty;
                tagSearch = string.Empty;
            }
        }
    }

    private void DrawTabActionBar(Rect rect, LillyClothesApparelPreset preset)
    {
        const float gap = 4f;
        float width = (rect.width - 4f * gap) / 5f;
        Rect save = new(rect.x, rect.y, width, rect.height);
        if (Widgets.ButtonText(save, "탭 설정 저장"))
        {
            tabTemplateName = string.IsNullOrWhiteSpace(tabTemplateName)
                ? selectedTab + " 설정"
                : tabTemplateName;
            string name = tabTemplateName.Trim();
            settings.PresetTabTemplates.Add(new LillyClothesPresetTabTemplate
            {
                TabType = selectedTab.ToString(),
                Name = name,
                Snapshot = ClonePreset(preset)
            });
            mod.WriteSettings();
        }
        Rect templateName = new(save.xMax + gap, rect.y, width, rect.height);
        tabTemplateName = Widgets.TextField(templateName, tabTemplateName ?? string.Empty);

        Rect load = new(templateName.xMax + gap, rect.y, width, rect.height);
        List<LillyClothesPresetTabTemplate> templates = settings.PresetTabTemplates
            .Where(item => item.TabType == selectedTab.ToString()).ToList();
        if (Widgets.ButtonText(load, "탭 불러오기") && templates.Count > 0)
        {
            Find.WindowStack.Add(new FloatMenu(templates.Select(item =>
                new FloatMenuOption(item.Name, () =>
                {
                    CopyTabFields(item.Snapshot, preset, selectedTab);
                    mod.WriteSettings();
                })).ToList()));
        }

        Rect copy = new(load.xMax + gap, rect.y, width, rect.height);
        if (Widgets.ButtonText(copy, "탭 복사"))
        {
            copiedTabType = selectedTab;
            copiedTabSnapshot = ClonePreset(preset);
        }

        Rect paste = new(copy.xMax + gap, rect.y, width, rect.height);
        bool canPaste = copiedTabSnapshot != null && copiedTabType == selectedTab;
        if (!canPaste) GUI.color = Color.gray;
        if (Widgets.ButtonText(paste, "탭 붙여넣기") && canPaste)
        {
            CopyTabFields(copiedTabSnapshot, preset, selectedTab);
            mod.WriteSettings();
        }
        GUI.color = Color.white;
    }

    private void DrawSelectedTab(Rect rect, LillyClothesApparelPreset preset)
    {
        Vector2 scroll = tabScroll.TryGetValue(selectedTab, out Vector2 value) ? value : Vector2.zero;
        float height = GetTabContentHeight(preset);
        Rect view = new(0f, 0f, Mathf.Max(0f, rect.width - 18f), Mathf.Max(rect.height, height));
        Widgets.BeginScrollView(rect, ref scroll, view);
        Rect area = new(0f, 0f, view.width, view.height);

        switch (selectedTab)
        {
            case EditorTab.General:
                DrawGeneralTab(area, preset);
                break;
            case EditorTab.Stats:
                DrawStatsTab(area, preset);
                break;
            case EditorTab.ThingCategories:
                DrawThingCategoryTab(area, preset);
                break;
            case EditorTab.TradeTags:
                DrawTagListTab(area, preset, false);
                break;
            case EditorTab.CraftingMaterials:
                DrawCraftingMaterialsTab(area, preset);
                break;
            case EditorTab.CraftingOptions:
                DrawCraftingOptionsTab(area, preset);
                break;
            case EditorTab.RecipeWorktables:
                DrawRecipeWorktablesTab(area, preset);
                break;
            case EditorTab.ApparelTags:
                DrawTagListTab(area, preset, true);
                break;
            case EditorTab.BodyParts:
                DrawListTabWithToggle(area, preset, "BodyPartGroups",
                    DefDatabase<BodyPartGroupDef>.AllDefsListForReading.Cast<Def>().ToList(),
                    preset.BodyPartGroupDefNames, "BodyPartGroupDef",
                    "선택한 BodyPartGroup 목록으로 교체", ref preset.ReplaceBodyPartGroups);
                break;
            case EditorTab.ApparelLayers:
                DrawApparelLayersTab(area, preset);
                break;
            case EditorTab.ApplyTargets:
                DrawApplyTargetsTab(area, preset);
                break;
        }

        Widgets.EndScrollView();
        tabScroll[selectedTab] = scroll;
    }

    private float GetTabContentHeight(LillyClothesApparelPreset preset)
    {
        return selectedTab switch
        {
            EditorTab.General => 390f,
            EditorTab.Stats => Mathf.Max(500f, DefDatabase<StatDef>.AllDefsListForReading.Count * 43f + 210f),
            EditorTab.ThingCategories => GetDefPickerHeight(DefDatabase<ThingCategoryDef>.AllDefsListForReading.Count,
                DefDatabase<ThingCategoryDef>.AllDefsListForReading.Select(def => def.modContentPack?.PackageId).Distinct().Count()),
            EditorTab.TradeTags => BuildTagGroups(false, preset).Sum(group => group.Values.Count * 23f + 30f) + 160f,
            EditorTab.CraftingMaterials => GetCraftingMaterials().Count * 30f + 200f,
            EditorTab.CraftingOptions => 280f + DefDatabase<StuffCategoryDef>.AllDefsListForReading.Count * 23f,
            EditorTab.RecipeWorktables => GetDefPickerHeight(
                DefDatabase<ThingDef>.AllDefsListForReading.Count(item => item != null && item.IsWorkTable),
                DefDatabase<ThingDef>.AllDefsListForReading.Where(item => item != null && item.IsWorkTable)
                    .Select(def => def.modContentPack?.PackageId).Distinct().Count()),
            EditorTab.ApparelTags => BuildTagGroups(true, preset).Sum(group => group.Values.Count * 23f + 30f) + 160f,
            EditorTab.BodyParts => GetDefPickerHeight(DefDatabase<BodyPartGroupDef>.AllDefsListForReading.Count,
                DefDatabase<BodyPartGroupDef>.AllDefsListForReading.Select(def => def.modContentPack?.PackageId).Distinct().Count()),
            EditorTab.ApparelLayers => DefDatabase<ApparelLayerDef>.AllDefsListForReading.Count * 50f + 260f,
            EditorTab.ApplyTargets => GetOwnApparelDefs().Count * 116f + 180f,
            _ => 300f
        };
    }

    private static float GetDefPickerHeight(int definitionCount, int groupCount)
    {
        return definitionCount * 24f + groupCount * 31f + 190f;
    }

    private void DrawGeneralTab(Rect rect, LillyClothesApparelPreset preset)
    {
        float y = 0f;
        DrawSection(rect.width, ref y, "일반 속성");
        DrawToggle(rect.width, ref y, "설명 직접 지정", ref preset.OverrideDescription);
        if (preset.OverrideDescription)
        {
            Widgets.Label(new Rect(0f, y, 130f, 23f), "설명");
            preset.CustomDescription = Widgets.TextArea(
                new Rect(134f, y, rect.width - 138f, 66f),
                preset.CustomDescription ?? string.Empty);
            y += 72f;
        }

        DrawToggle(rect.width, ref y, "표시 이름 접미사 추가", ref preset.AppendLabelSuffix);
        if (preset.AppendLabelSuffix)
            DrawTextInput(rect.width, ref y, "라벨 접미사", ref preset.LabelSuffix);

        DrawToggle(rect.width, ref y, "최대 중첩 수 직접 설정", ref preset.OverrideStackLimit);
        if (preset.OverrideStackLimit)
            DrawIntInput(rect.width, ref y, "최대 중첩 수", ref preset.StackLimit, 1);

        DrawHint(rect.width, ref y,
            "DefName 접두사는 원본 ThingDef를 복제할 때만 의미가 있으므로, 기존 Lilly-Clothes 의류 직접 수정에서는 사용하지 않습니다.");
        DrawToggle(rect.width, ref y, "기존 스탯 전체 제거 후 지정값만 적용", ref preset.ClearOriginalStats);
        DrawHint(rect.width, ref y,
            "기본 프리셋을 제외한 프리셋도 선택된 적용대상에만 적용됩니다. 적용하지 않은 속성은 원본 Def 값을 유지합니다.");
    }

    private void DrawStatsTab(Rect rect, LillyClothesApparelPreset preset)
    {
        float y = 0f;
        DrawSection(rect.width, ref y, "스탯 오버라이드");
        DrawHint(rect.width, ref y,
            "Base는 의류 ThingDef 자체, Factor와 Offset은 착용 중인 폰의 스탯에 적용됩니다. 각 항목은 원본 유지 / 값 지정 / 원본 제거로 개별 제어합니다.");

        Rect comparisonButton = new(0f, y, 130f, 25f);
        if (Widgets.ButtonText(comparisonButton,
            comparisonDefName == null ? "비교 Def 선택" : "비교 Def 변경"))
        {
            List<ThingDef> defs = GetOwnApparelDefs();
            Find.WindowStack.Add(new FloatMenu(defs.Select(def =>
                new FloatMenuOption(def.LabelCap + " [" + def.defName + "]",
                    () => comparisonDefName = def.defName)).ToList()));
        }
        ThingDef comparison = string.IsNullOrWhiteSpace(comparisonDefName)
            ? null : DefDatabase<ThingDef>.GetNamedSilentFail(comparisonDefName);
        Widgets.Label(new Rect(138f, y, rect.width - 140f, 25f),
            comparison == null ? "비교 Def 없음" : "비교: " + comparison.LabelCap.ToString() + " [" + comparison.defName + "]");
        y += 30f;

        float toolsWidth = 94f;
        Rect saveCommon = new(0f, y, toolsWidth, 24f);
        if (Widgets.ButtonText(saveCommon, "스탯 저장"))
            SaveCommonStatPreset(preset);
        Rect commonName = new(saveCommon.xMax + 4f, y, 150f, 24f);
        commonStatPresetName = Widgets.TextField(commonName, commonStatPresetName ?? string.Empty);
        Rect loadCommon = new(commonName.xMax + 4f, y, 100f, 24f);
        List<LillyClothesCommonStatPreset> commonPresets = settings.CommonStatPresets;
        if (Widgets.ButtonText(loadCommon, "스탯 불러오기") && commonPresets.Count > 0)
        {
            Find.WindowStack.Add(new FloatMenu(commonPresets.Select(item =>
                new FloatMenuOption(item.Name, () => ApplyCommonStatPreset(item, preset))).ToList()));
        }
        Rect copyCommon = new(loadCommon.xMax + 4f, y, 74f, 24f);
        if (Widgets.ButtonText(copyCommon, "복사"))
            copiedCommonStats = ToCommonStatPreset(preset);
        Rect pasteCommon = new(copyCommon.xMax + 4f, y, 74f, 24f);
        bool canPaste = copiedCommonStats != null;
        if (!canPaste) GUI.color = Color.gray;
        if (Widgets.ButtonText(pasteCommon, "붙여넣기") && canPaste)
            ApplyCommonStatPreset(copiedCommonStats, preset);
        GUI.color = Color.white;
        y += 30f;

        Widgets.Label(new Rect(0f, y, rect.width, 24f),
            "StatDef | Base | Factor | Offset | 비교 원본값");
        y += 25f;

        string query = (statSearch ?? string.Empty).Trim();
        Rect searchLabel = new(0f, y, 50f, 23f);
        Widgets.Label(searchLabel, "검색 :");
        Rect search = new(52f, y, Mathf.Min(300f, rect.width - 56f), 23f);
        statSearch = Widgets.TextField(search, statSearch ?? string.Empty);
        y += 27f;

        foreach (StatDef stat in DefDatabase<StatDef>.AllDefsListForReading
            .Where(item => query.Length == 0
                || item.LabelCap.ToString().IndexOf(query, StringComparison.OrdinalIgnoreCase) >= 0
                || item.defName.IndexOf(query, StringComparison.OrdinalIgnoreCase) >= 0)
            .OrderBy(item => item.category?.LabelCap.ToString(), StringComparer.OrdinalIgnoreCase)
            .ThenBy(item => item.LabelCap.ToString(), StringComparer.OrdinalIgnoreCase))
        {
            ApparelPresetStatSetting baseSetting = GetStatSetting(preset.StatBaseSettings, stat, 0f);
            ApparelPresetStatSetting factorSetting = GetStatSetting(preset.StatFactorSettings, stat, 1f);
            ApparelPresetStatSetting offsetSetting = GetStatSetting(preset.StatOffsetSettings, stat, 0f);

            Rect row = new(0f, y, rect.width, 42f);
            Widgets.DrawBoxSolid(row, new Color(0f, 0f, 0f, 0.12f));
            float labelWidth = Mathf.Min(210f, rect.width * 0.23f);
            Widgets.Label(new Rect(row.x + 4f, row.y + 2f, labelWidth, 38f),
                stat.LabelCap + "\n" + stat.defName);

            float cellWidth = Mathf.Max(190f, (rect.width - labelWidth - 150f) / 3f);
            float x = labelWidth + 4f;
            DrawStatCell(new Rect(x, row.y + 2f, cellWidth, 38f), baseSetting, "B");
            x += cellWidth;
            DrawStatCell(new Rect(x, row.y + 2f, cellWidth, 38f), factorSetting, "F");
            x += cellWidth;
            DrawStatCell(new Rect(x, row.y + 2f, cellWidth, 38f), offsetSetting, "O");
            x += cellWidth;

            if (comparison != null)
            {
                string compare = FormatStatValue(comparison, stat);
                Widgets.Label(new Rect(x, row.y + 2f, Mathf.Max(120f, row.xMax - x - 2f), 38f), compare);
            }

            TooltipHandler.TipRegion(row, "StatDef: " + stat.defName
                + "\nB=Base, F=Factor, O=Offset. 각 항목에서 적용 모드와 수치를 지정합니다.");
            y += 44f;
        }
    }

    private static string FormatStatValue(ThingDef def, StatDef stat)
    {
        float? baseValue = def.statBases?.FirstOrDefault(item => item?.stat == stat)?.value;
        float? offsetValue = def.equippedStatOffsets?.FirstOrDefault(item => item?.stat == stat)?.value;
        float? factorValue = def.GetModExtension<LillyClothesApparelStatFactorsExtension>()?
            .statFactors?.FirstOrDefault(item => item?.stat == stat)?.value;
        return "원본 B:" + (baseValue?.ToString("0.##", CultureInfo.InvariantCulture) ?? "-")
            + " F:" + (factorValue?.ToString("0.##", CultureInfo.InvariantCulture) ?? "-")
            + " O:" + (offsetValue?.ToString("0.##", CultureInfo.InvariantCulture) ?? "-");
    }

    private void DrawStatCell(Rect rect, ApparelPresetStatSetting setting, string prefix)
    {
        const float buttonGap = 2f;
        float buttonWidth = 42f;
        string[] labels = { "유지", "지정", "제거" };
        LillyClothesPresetStatMode[] modes =
        {
            LillyClothesPresetStatMode.KeepOriginal,
            LillyClothesPresetStatMode.SetValue,
            LillyClothesPresetStatMode.RemoveOriginal
        };
        for (int i = 0; i < modes.Length; i++)
        {
            Rect button = new(rect.x + i * (buttonWidth + buttonGap), rect.y,
                buttonWidth, 19f);
            if (setting.Mode == modes[i])
                Widgets.DrawHighlightSelected(button);
            if (Widgets.ButtonText(button, labels[i]))
                setting.Mode = modes[i];
        }

        Rect valueRect = new(rect.x, rect.y + 20f, rect.width, 18f);
        if (setting.Mode != LillyClothesPresetStatMode.SetValue)
            GUI.color = Color.gray;
        string key = "stat:" + prefix + ":" + setting.StatDefName;
        string text = GetNumberBuffer(key, setting.Value);
        text = Widgets.TextField(valueRect, text);
        SetNumberBuffer(key, text);
        if (setting.Mode == LillyClothesPresetStatMode.SetValue
            && float.TryParse(text, NumberStyles.Float, CultureInfo.InvariantCulture, out float parsed))
            setting.Value = parsed;
        GUI.color = Color.white;
    }

    private static ApparelPresetStatSetting GetStatSetting(
        List<ApparelPresetStatSetting> list,
        StatDef stat,
        float defaultValue)
    {
        list ??= new List<ApparelPresetStatSetting>();
        ApparelPresetStatSetting setting = list.FirstOrDefault(item => item.StatDefName == stat.defName);
        if (setting == null)
        {
            setting = new ApparelPresetStatSetting(stat.defName, defaultValue);
            list.Add(setting);
        }
        return setting;
    }

    private void DrawListTabWithToggle(
        Rect rect,
        LillyClothesApparelPreset preset,
        string listType,
        List<Def> definitions,
        List<string> selected,
        string title,
        string toggleLabel,
        ref bool enabled)
    {
        float y = 0f;
        DrawSection(rect.width, ref y, title + " 선택");
        DrawToggle(rect.width, ref y, toggleLabel, ref enabled);
        DrawListActions(rect.width, ref y, listType, selected);
        DrawDefPicker(rect, ref y, definitions, selected, listType);
    }

    private void DrawDefListTab(
        Rect rect,
        LillyClothesApparelPreset preset,
        string listType,
        List<Def> definitions,
        List<string> selected,
        string title)
    {
        float y = 0f;
        DrawSection(rect.width, ref y, title + " 선택");
        DrawListActions(rect.width, ref y, listType, selected);
        DrawDefPicker(rect, ref y, definitions, selected, listType);
    }

    private void DrawCraftingMaterialsTab(Rect rect, LillyClothesApparelPreset preset)
    {
        float y = 0f;
        DrawSection(rect.width, ref y, "고정 제작 재료");
        DrawToggle(rect.width, ref y, "기존 고정 재료와 Stuff 요구사항을 사용자 지정 구성으로 교체",
            ref preset.UseCustomCost);
        if (!preset.UseCustomCost)
        {
            DrawHint(rect.width, ref y, "현재 의류 Def의 원래 제작 재료 설정을 유지합니다.");
            return;
        }

        DrawListActions(rect.width, ref y, "CraftingMaterials",
            preset.CustomCostMaterials.Select(item => item.ThingDefName).ToList(),
            values =>
            {
                Dictionary<string, int> counts = preset.CustomCostMaterials
                    .Where(item => item != null)
                    .GroupBy(item => item.ThingDefName)
                    .ToDictionary(group => group.Key, group => group.First().Count, StringComparer.Ordinal);
                preset.CustomCostMaterials = values.Select(name =>
                    new ApparelCostSetting(name, counts.TryGetValue(name, out int count) ? count : 1)).ToList();
            });

        DrawHint(rect.width, ref y,
            "고정 재료는 선택 목록을 완전히 대체합니다. 비어 있으면 고정 재료를 요구하지 않습니다. Stuff 요구사항은 제작 옵션 탭에서 따로 설정합니다.");
        string query = (materialSearch ?? string.Empty).Trim();
        Rect searchLabel = new(0f, y, 52f, 23f);
        Widgets.Label(searchLabel, "검색 :");
        Rect search = new(55f, y, Mathf.Min(320f, rect.width - 60f), 23f);
        materialSearch = Widgets.TextField(search, materialSearch ?? string.Empty);
        y += 27f;

        List<ThingDef> materials = GetCraftingMaterials()
            .Where(item => query.Length == 0
                || item.LabelCap.ToString().IndexOf(query, StringComparison.OrdinalIgnoreCase) >= 0
                || item.defName.IndexOf(query, StringComparison.OrdinalIgnoreCase) >= 0
                || (item.modContentPack?.Name ?? string.Empty).IndexOf(query, StringComparison.OrdinalIgnoreCase) >= 0)
            .ToList();

        int selectedCount = preset.CustomCostMaterials.Count;
        Widgets.Label(new Rect(0f, y, rect.width, 22f),
            "선택 재료 " + selectedCount + "개 / 검색 결과 " + materials.Count + "개");
        y += 24f;

        float rowHeight = 29f;
        float labelWidth = Mathf.Min(480f, rect.width * 0.64f);
        foreach (ThingDef material in materials.OrderBy(item => item.modContentPack?.Name, StringComparer.OrdinalIgnoreCase)
            .ThenBy(item => item.LabelCap.ToString(), StringComparer.OrdinalIgnoreCase))
        {
            ApparelCostSetting existing = preset.CustomCostMaterials
                .FirstOrDefault(item => item.ThingDefName == material.defName);
            bool selected = existing != null;
            Rect row = new(0f, y, rect.width, rowHeight);
            Widgets.CheckboxLabeled(new Rect(row.x, row.y, labelWidth, row.height),
                material.LabelCap + " [" + (material.modContentPack?.Name ?? "Core") + "]", ref selected);
            if (selected && existing == null)
                preset.CustomCostMaterials.Add(new ApparelCostSetting(material.defName, 1));
            else if (!selected && existing != null)
                preset.CustomCostMaterials.Remove(existing);

            if (selected)
            {
                existing ??= preset.CustomCostMaterials.FirstOrDefault(item => item.ThingDefName == material.defName);
                Rect countRect = new(row.x + labelWidth + 4f, row.y + 3f,
                    Mathf.Max(55f, rect.width - labelWidth - 8f), 22f);
                string key = "cost:" + material.defName;
                string text = GetNumberBuffer(key, existing.Count);
                text = Widgets.TextField(countRect, text);
                SetNumberBuffer(key, text);
                if (int.TryParse(text, out int count))
                    existing.Count = Math.Max(1, count);
            }
            y += rowHeight;
        }
    }

    private void DrawCraftingOptionsTab(Rect rect, LillyClothesApparelPreset preset)
    {
        float y = 0f;
        DrawSection(rect.width, ref y, "제작 수량 및 작업량");
        DrawToggle(rect.width, ref y, "제작 결과 수량 직접 지정", ref preset.UseCustomProductCount);
        if (preset.UseCustomProductCount)
            DrawIntInput(rect.width, ref y, "결과 수량", ref preset.CustomProductCount, 1);
        DrawToggle(rect.width, ref y, "제작 작업량 직접 지정", ref preset.UseCustomWorkAmount);
        if (preset.UseCustomWorkAmount)
            DrawIntInput(rect.width, ref y, "작업량", ref preset.CustomWorkAmount, 1);

        DrawDivider(rect.width, ref y);
        DrawSection(rect.width, ref y, "Stuff 재료");
        DrawToggle(rect.width, ref y, "Stuff 재료 요구", ref preset.UseStuffIngredient);
        if (preset.UseStuffIngredient)
        {
            DrawIntInput(rect.width, ref y, "Stuff 수량", ref preset.CustomCostStuffCount, 0);
            DrawListActions(rect.width, ref y, "StuffCategories", preset.CustomStuffCategoryDefNames);
            DrawDefPicker(rect, ref y,
                DefDatabase<StuffCategoryDef>.AllDefsListForReading.Cast<Def>().ToList(),
                preset.CustomStuffCategoryDefNames, "StuffCategories");
        }
    }

    private void DrawRecipeWorktablesTab(Rect rect, LillyClothesApparelPreset preset)
    {
        float y = 0f;
        DrawSection(rect.width, ref y, "레시피 제작대");
        DrawHint(rect.width, ref y,
            "레시피 제작대 허용 목록을 원본 유지, 선택 제작대 추가, 선택 제작대로 교체 또는 자동 레시피 없음으로 설정합니다.");
        string[] labels = { "원본 유지", "선택 제작대 추가", "선택 제작대로 교체", "레시피 없음" };
        LillyClothesPresetRecipeUserMode[] values =
        {
            LillyClothesPresetRecipeUserMode.KeepOriginal,
            LillyClothesPresetRecipeUserMode.Add,
            LillyClothesPresetRecipeUserMode.Replace,
            LillyClothesPresetRecipeUserMode.None
        };
        float buttonWidth = (rect.width - 9f) / 4f;
        for (int i = 0; i < values.Length; i++)
        {
            Rect button = new(i * (buttonWidth + 3f), y, buttonWidth, 27f);
            if (preset.RecipeUserMode == values[i])
                Widgets.DrawHighlightSelected(button);
            if (Widgets.ButtonText(button, labels[i]))
                preset.RecipeUserMode = values[i];
        }
        y += 32f;
        if (preset.RecipeUserMode == LillyClothesPresetRecipeUserMode.Add
            || preset.RecipeUserMode == LillyClothesPresetRecipeUserMode.Replace)
        {
            DrawListActions(rect.width, ref y, "RecipeWorktables", preset.RecipeUserDefNames);
            DrawDefPicker(rect, ref y,
                DefDatabase<ThingDef>.AllDefsListForReading.Where(def => def != null && def.IsWorkTable)
                    .Cast<Def>().ToList(),
                preset.RecipeUserDefNames, "RecipeWorktables");
        }
    }

    private void DrawThingCategoryTab(Rect rect, LillyClothesApparelPreset preset)
    {
        float y = 0f;
        DrawSection(rect.width, ref y, "저장고 ThingCategory");
        DrawHint(rect.width, ref y,
            "원본 분류를 유지하거나, 선택한 분류로 교체하거나, 물건 > 의류 아래의 Lilly-Clothes 전용 분류를 사용할 수 있습니다.");

        string[] labels =
        {
            "원본 ThingCategory 유지",
            "선택한 ThingCategory로 교체",
            "Lilly-Clothes 전용 분류 사용"
        };
        bool[] selected =
        {
            !preset.OverrideThingCategories && !preset.UseLillyClothesPresetCategory,
            preset.OverrideThingCategories && !preset.UseLillyClothesPresetCategory,
            preset.UseLillyClothesPresetCategory
        };
        float buttonWidth = (rect.width - 8f) / 3f;
        for (int i = 0; i < labels.Length; i++)
        {
            Rect button = new(i * (buttonWidth + 4f), y, buttonWidth, 28f);
            if (selected[i]) Widgets.DrawHighlightSelected(button);
            if (Widgets.ButtonText(button, labels[i]))
            {
                preset.OverrideThingCategories = i == 1;
                preset.UseLillyClothesPresetCategory = i == 2;
            }
        }
        y += 34f;

        if (preset.UseLillyClothesPresetCategory)
        {
            Widgets.Label(new Rect(0f, y, rect.width, 30f),
                "이 분류는 물건 > 의류 > Lilly-Clothes 아래에 표시됩니다.");
            return;
        }
        if (!preset.OverrideThingCategories)
        {
            Widgets.Label(new Rect(0f, y, rect.width, 30f),
                "선택한 프리셋이 ThingCategory를 변경하지 않습니다.");
            return;
        }

        DrawListActions(rect.width, ref y, "ThingCategory", preset.ThingCategoryDefNames);
        DrawDefPicker(rect, ref y,
            DefDatabase<ThingCategoryDef>.AllDefsListForReading.Cast<Def>().ToList(),
            preset.ThingCategoryDefNames, "ThingCategory");
    }

    private void DrawTagListTab(Rect rect, LillyClothesApparelPreset preset, bool apparelTags)
    {
        float y = 0f;
        string listType = apparelTags ? "ApparelTags" : "TradeTags";
        string title = apparelTags ? "Apparel Tags" : "Trade Tags";
        List<string> values = apparelTags ? preset.ApparelTags : preset.TradeTags;
        bool replace = apparelTags ? preset.ReplaceApparelTags : preset.ReplaceTradeTags;
        DrawSection(rect.width, ref y, title);
        DrawToggle(rect.width, ref y, title + " 원본 목록 교체", ref replace);
        if (apparelTags) preset.ReplaceApparelTags = replace;
        else preset.ReplaceTradeTags = replace;
        DrawHint(rect.width, ref y, replace
            ? "켜면 선택된 태그만 남기고 원본 태그를 교체합니다."
            : "끄면 원본 태그를 유지하고 선택한 태그를 중복 없이 추가합니다.");
        DrawListActions(rect.width, ref y, listType, values);

        Rect label = new(0f, y, 52f, 23f);
        Widgets.Label(label, "검색 :");
        Rect search = new(55f, y, Mathf.Min(320f, rect.width - 60f), 23f);
        tagSearch = Widgets.TextField(search, tagSearch ?? string.Empty);
        y += 27f;

        List<TagGroup> groups = BuildTagGroups(apparelTags, preset);
        DrawTagGroups(rect, ref y, groups, values, tagSearch);
    }

    private List<TagGroup> BuildTagGroups(bool apparelTags, LillyClothesApparelPreset preset)
    {
        IEnumerable<ThingDef> defs = DefDatabase<ThingDef>.AllDefsListForReading
            .Where(def => def != null && def.modContentPack != null
                && (apparelTags ? def.apparel != null : true));
        var groups = defs.GroupBy(def =>
        {
            string package = def.modContentPack?.PackageId ?? "Core";
            string name = def.modContentPack?.Name ?? "Core";
            return new { package, name };
        }).Select(group => new TagGroup
        {
            Key = group.Key.package,
            Label = group.Key.name,
            Values = (apparelTags
                    ? group.Where(def => def.apparel?.tags != null).SelectMany(def => def.apparel.tags)
                    : group.Where(def => def.tradeTags != null).SelectMany(def => def.tradeTags))
                .Where(value => !string.IsNullOrWhiteSpace(value))
                .Distinct(StringComparer.Ordinal)
                .OrderBy(value => value, StringComparer.OrdinalIgnoreCase).ToList()
        }).Where(group => group.Values.Count > 0)
            .OrderBy(group => group.Label, StringComparer.OrdinalIgnoreCase).ToList();

        List<string> selected = apparelTags ? preset.ApparelTags : preset.TradeTags;
        List<string> missing = selected.Where(value => !groups.Any(group => group.Values.Contains(value))).ToList();
        if (missing.Count > 0)
            groups.Add(new TagGroup { Key = "__SAVED__", Label = "현재 Def에서 찾을 수 없는 저장 항목", Values = missing });
        return groups;
    }

    private void DrawTagGroups(
        Rect rect,
        ref float y,
        List<TagGroup> groups,
        List<string> selected,
        string searchText)
    {
        string query = (searchText ?? string.Empty).Trim();
        foreach (TagGroup group in groups)
        {
            List<string> visible = group.Values.Where(value => query.Length == 0
                || value.IndexOf(query, StringComparison.OrdinalIgnoreCase) >= 0).ToList();
            if (visible.Count == 0) continue;
            Rect header = new(0f, y, rect.width - 3f, 24f);
            bool collapsed = collapsedPickerGroups.Contains(group.Key);
            if (Widgets.ButtonText(header,
                (collapsed ? "▶ " : "▼ ") + group.Label + " (" + visible.Count + ") · 선택 "
                + visible.Count(value => selected.Contains(value))))
            {
                if (collapsed) collapsedPickerGroups.Remove(group.Key);
                else collapsedPickerGroups.Add(group.Key);
            }
            y += 26f;
            if (collapsed) continue;
            foreach (string value in visible)
            {
                bool isSelected = selected.Contains(value);
                Rect row = new(8f, y, rect.width - 12f, 23f);
                Widgets.CheckboxLabeled(row, value, ref isSelected);
                if (isSelected && !selected.Contains(value)) selected.Add(value);
                else if (!isSelected) selected.Remove(value);
                y += 24f;
            }
            y += 3f;
        }
    }

    private void DrawApparelLayersTab(Rect rect, LillyClothesApparelPreset preset)
    {
        float y = 0f;
        DrawSection(rect.width, ref y, "커스텀 ApparelLayerDef 생성");
        DrawHint(rect.width, ref y,
            "새 레이어는 Lilly-Clothes 설정에 저장하고 DefDatabase에 런타임 등록합니다. 기존 Core 또는 다른 모드 레이어는 덮어쓰지 않습니다.");

        const float gap = 4f;
        float defWidth = Mathf.Max(150f, rect.width * 0.30f);
        float labelWidth = Mathf.Max(130f, rect.width * 0.28f);
        Rect defNameRect = new(0f, y, defWidth, 24f);
        customLayerDefName = Widgets.TextField(defNameRect, customLayerDefName ?? string.Empty);
        Rect label = new(defNameRect.xMax + gap, y, labelWidth, 24f);
        customLayerLabel = Widgets.TextField(label, customLayerLabel ?? string.Empty);
        Rect order = new(label.xMax + gap, y, 65f, 24f);
        customLayerDrawOrder = Widgets.TextField(order, customLayerDrawOrder ?? "0");
        Rect create = new(order.xMax + gap, y, 90f, 24f);
        if (Widgets.ButtonText(create, "레이어 생성"))
            CreateCustomLayer();
        y += 29f;

        foreach (LillyClothesCustomApparelLayerDefinition custom in settings.CustomApparelLayers.ToList())
        {
            Rect row = new(0f, y, rect.width, 24f);
            Widgets.Label(row, custom.Label + " [" + custom.DefName + "] · drawOrder " + custom.DrawOrder);
            Rect delete = new(row.xMax - 72f, y, 70f, 22f);
            if (Widgets.ButtonText(delete, "설정 삭제"))
            {
                settings.CustomApparelLayers.Remove(custom);
                foreach (LillyClothesApparelPreset item in settings.ApparelPresets)
                {
                    item.ApparelLayerDefNames.Remove(custom.DefName);
                    item.ManualApparelLayerDrawOrderOverrides.RemoveAll(entry =>
                        entry.ApparelLayerDefName == custom.DefName);
                }
            }
            y += 26f;
        }

        DrawDivider(rect.width, ref y);
        DrawSection(rect.width, ref y, "ApparelLayerDef 선택 및 정렬 우선순위");
        DrawToggle(rect.width, ref y, "선택한 ApparelLayer 목록으로 교체", ref preset.ReplaceApparelLayers);
        DrawListActions(rect.width, ref y, "ApparelLayers", preset.ApparelLayerDefNames);
        List<Def> layers = DefDatabase<ApparelLayerDef>.AllDefsListForReading.Cast<Def>().ToList();
        DrawDefPicker(rect, ref y, layers, preset.ApparelLayerDefNames, "ApparelLayers");

        DrawDivider(rect.width, ref y);
        DrawSection(rect.width, ref y, "프리셋별 마지막 레이어 drawOrder 재정의");
        DrawHint(rect.width, ref y,
            "선택한 의류의 마지막 ApparelLayerDef에만 개별 drawOrder를 적용합니다. 전역 ApparelLayerDef 값은 변경하지 않습니다.");
        foreach (string defName in preset.ApparelLayerDefNames.ToList())
        {
            ApparelLayerDef layer = DefDatabase<ApparelLayerDef>.GetNamedSilentFail(defName);
            if (layer == null) continue;
            LillyClothesApparelLayerDrawOrderOverride entry =
                preset.ManualApparelLayerDrawOrderOverrides.FirstOrDefault(item => item.ApparelLayerDefName == defName);
            bool enabled = entry != null;
            Rect row = new(0f, y, rect.width, 26f);
            Widgets.CheckboxLabeled(new Rect(row.x, row.y, Mathf.Min(340f, row.width * 0.45f), row.height),
                layer.LabelCap + " [" + layer.defName + "]", ref enabled);
            if (enabled && entry == null)
            {
                entry = new LillyClothesApparelLayerDrawOrderOverride(defName, layer.drawOrder);
                preset.ManualApparelLayerDrawOrderOverrides.Add(entry);
            }
            else if (!enabled && entry != null)
                preset.ManualApparelLayerDrawOrderOverrides.Remove(entry);

            if (enabled && entry != null)
            {
                Rect value = new(row.x + Mathf.Min(345f, row.width * 0.47f), row.y + 2f, 80f, 22f);
                string key = "draw:" + defName;
                string text = GetNumberBuffer(key, entry.DrawOrder);
                text = Widgets.TextField(value, text);
                SetNumberBuffer(key, text);
                if (int.TryParse(text, out int parsed)) entry.DrawOrder = parsed;
                Rect reset = new(value.xMax + 4f, row.y + 2f, 65f, 22f);
                if (Widgets.ButtonText(reset, "원본값"))
                    entry.DrawOrder = layer.drawOrder;
            }
            y += 27f;
        }
    }

    private void DrawDefPicker(
        Rect rect,
        ref float y,
        List<Def> definitions,
        List<string> selected,
        string listType)
    {
        string query = (pickerSearch ?? string.Empty).Trim();
        Rect searchLabel = new(0f, y, 52f, 23f);
        Widgets.Label(searchLabel, "검색 :");
        Rect search = new(55f, y, Mathf.Min(320f, rect.width - 60f), 23f);
        pickerSearch = Widgets.TextField(search, pickerSearch ?? string.Empty);
        y += 26f;

        List<Def> filtered = definitions.Where(def => def != null
            && (query.Length == 0
                || def.LabelCap.ToString().IndexOf(query, StringComparison.OrdinalIgnoreCase) >= 0
                || def.defName.IndexOf(query, StringComparison.OrdinalIgnoreCase) >= 0
                || (def.modContentPack?.Name ?? string.Empty).IndexOf(query, StringComparison.OrdinalIgnoreCase) >= 0
                || (def.modContentPack?.PackageId ?? string.Empty).IndexOf(query, StringComparison.OrdinalIgnoreCase) >= 0))
            .OrderBy(def => def.modContentPack?.Name, StringComparer.OrdinalIgnoreCase)
            .ThenBy(def => def.LabelCap.ToString(), StringComparer.OrdinalIgnoreCase).ToList();

        Rect buttons = new(0f, y, rect.width, 23f);
        float buttonWidth = 94f;
        Widgets.Label(new Rect(buttons.x, buttons.y, Mathf.Max(110f, rect.width - buttonWidth * 2f - 12f), 23f),
            "선택 " + selected.Count + "개 · " + filtered.Count + "개 표시");
        Rect selectAll = new(rect.width - buttonWidth * 2f - 6f, y, buttonWidth, 23f);
        if (Widgets.ButtonText(selectAll, "검색 결과 선택"))
        {
            foreach (Def item in filtered)
                if (!selected.Contains(item.defName)) selected.Add(item.defName);
        }
        Rect clear = new(rect.width - buttonWidth, y, buttonWidth, 23f);
        if (Widgets.ButtonText(clear, "검색 결과 해제"))
        {
            HashSet<string> visibleNames = new(filtered.Select(item => item.defName), StringComparer.Ordinal);
            selected.RemoveAll(name => visibleNames.Contains(name));
        }
        y += 26f;

        var groups = filtered.GroupBy(def =>
        {
            string key = def.modContentPack?.PackageId ?? "Core";
            string name = def.modContentPack?.Name ?? "Core";
            return new { Key = key, Name = name };
        }).ToList();

        foreach (var group in groups)
        {
            Rect header = new(0f, y, rect.width - 3f, 24f);
            bool collapsed = collapsedPickerGroups.Contains(listType + ":" + group.Key.Key);
            int chosen = group.Count(def => selected.Contains(def.defName));
            if (Widgets.ButtonText(header,
                (collapsed ? "▶ " : "▼ ") + group.Key.Name + " (" + group.Count() + ") · 선택 " + chosen))
            {
                string key = listType + ":" + group.Key.Key;
                if (collapsed) collapsedPickerGroups.Remove(key);
                else collapsedPickerGroups.Add(key);
            }
            y += 26f;
            if (collapsed) continue;

            foreach (Def definition in group)
            {
                Rect row = new(8f, y, rect.width - 12f, 23f);
                bool isSelected = selected.Contains(definition.defName);
                Widgets.CheckboxLabeled(row,
                    definition.LabelCap + " [" + definition.defName + "]", ref isSelected);
                if (isSelected && !selected.Contains(definition.defName))
                    selected.Add(definition.defName);
                else if (!isSelected)
                    selected.Remove(definition.defName);
                y += 24f;
            }
            y += 3f;
        }

        List<string> missing = selected.Where(name => !definitions.Any(def => def?.defName == name)).ToList();
        if (missing.Count > 0)
        {
            Rect header = new(0f, y, rect.width - 3f, 24f);
            Widgets.Label(header, "현재 모드에서 찾을 수 없는 저장 항목 (" + missing.Count + ")");
            y += 25f;
            foreach (string name in missing)
            {
                Rect row = new(8f, y, rect.width - 12f, 23f);
                bool active = true;
                Widgets.CheckboxLabeled(row, name + " [미등록]", ref active);
                if (!active) selected.Remove(name);
                y += 24f;
            }
        }
    }

    private void DrawListActions(
        float width,
        ref float y,
        string listType,
        List<string> values,
        Action<List<string>> replace = null)
    {
        List<string> copyValues = values ?? new List<string>();
        const float gap = 4f;
        float buttonWidth = Mathf.Min(88f, (width - 4f * gap) / 5f);
        Rect copy = new(0f, y, buttonWidth, 23f);
        if (Widgets.ButtonText(copy, "목록 복사"))
        {
            copiedListType = listType;
            copiedListValues = new List<string>(copyValues);
        }
        Rect paste = new(copy.xMax + gap, y, buttonWidth, 23f);
        bool canPaste = copiedListType == listType && copiedListValues != null;
        if (!canPaste) GUI.color = Color.gray;
        if (Widgets.ButtonText(paste, "목록 붙여넣기") && canPaste)
            ReplaceList(replace, values, copiedListValues);
        GUI.color = Color.white;

        Rect name = new(paste.xMax + gap, y, Mathf.Max(80f, width - buttonWidth * 3f - gap * 4f), 23f);
        optionListName = Widgets.TextField(name, optionListName ?? string.Empty);

        Rect save = new(name.xMax + gap, y, buttonWidth, 23f);
        if (Widgets.ButtonText(save, "목록 저장"))
        {
            if (!string.IsNullOrWhiteSpace(optionListName))
            {
                settings.OptionListPresets.Add(new LillyClothesOptionListPreset
                {
                    ListType = listType,
                    Name = optionListName.Trim(),
                    Values = new List<string>(copyValues)
                });
                mod.WriteSettings();
            }
        }

        Rect load = new(save.xMax + gap, y, buttonWidth, 23f);
        List<LillyClothesOptionListPreset> templates = settings.OptionListPresets
            .Where(item => item.ListType == listType).ToList();
        if (Widgets.ButtonText(load, "목록 불러오기") && templates.Count > 0)
        {
            Find.WindowStack.Add(new FloatMenu(templates.Select(item =>
                new FloatMenuOption(item.Name, () =>
                {
                    ReplaceList(replace, values, item.Values);
                    mod.WriteSettings();
                })).ToList()));
        }
        y += 27f;
    }

    private static void ReplaceList(Action<List<string>> replace, List<string> target, List<string> source)
    {
        List<string> values = (source ?? new List<string>())
            .Where(item => !string.IsNullOrWhiteSpace(item))
            .Distinct(StringComparer.Ordinal).ToList();
        if (replace != null)
        {
            replace(values);
            return;
        }
        target.Clear();
        target.AddRange(values);
    }

    private void DrawApplyTargetsTab(Rect rect, LillyClothesApparelPreset preset)
    {
        EnsureApplyTargetSelectionInitialized(preset);
        List<string> selectedTargets = preset.ApplyTargetDefNames;

        float y = 0f;
        DrawSection(rect.width, ref y, "Lilly-Clothes 적용대상");
        DrawHint(rect.width, ref y,
            "현재 모드의 ThingDef 중 Apparel이 있는 항목만 표시합니다. HairDef, 다른 모드의 의류, 복제 Def는 적용대상에 포함하지 않습니다.");

        Rect searchLabel = new(0f, y, 52f, 23f);
        Widgets.Label(searchLabel, "검색 :");
        Rect search = new(55f, y, Mathf.Min(320f, rect.width - 60f), 23f);
        targetSearch = Widgets.TextField(search, targetSearch ?? string.Empty);
        y += 27f;

        DrawListActions(rect.width, ref y, "ApplyTargets", selectedTargets.ToList(),
            values =>
            {
                preset.ApplyTargetDefNames.Clear();
                preset.ApplyTargetDefNames.AddRange(values);
                preset.ApplyTargetSelectionInitialized = true;
                mod.WriteSettings();
            });

        List<ThingDef> all = GetOwnApparelDefs();
        string query = (targetSearch ?? string.Empty).Trim();
        List<ThingDef> visible = all.Where(def => query.Length == 0
            || def.LabelCap.ToString().IndexOf(query, StringComparison.OrdinalIgnoreCase) >= 0
            || def.defName.IndexOf(query, StringComparison.OrdinalIgnoreCase) >= 0).ToList();

        const float actionWidth = 112f;
        Rect selectAll = new(0f, y, actionWidth, 24f);
        bool selectionChanged = false;
        if (Widgets.ButtonText(selectAll, "검색 결과 전체 선택"))
        {
            foreach (ThingDef def in visible)
                if (!selectedTargets.Contains(def.defName))
                {
                    selectedTargets.Add(def.defName);
                    selectionChanged = true;
                }
        }
        Rect clear = new(selectAll.xMax + 4f, y, actionWidth, 24f);
        if (Widgets.ButtonText(clear, "검색 결과 전체 해제"))
        {
            foreach (ThingDef def in visible)
                selectionChanged |= selectedTargets.Remove(def.defName);
        }
        Rect assign = new(clear.xMax + 4f, y, actionWidth + 18f, 24f);
        if (Widgets.ButtonText(assign, "현재 프리셋 지정"))
        {
            foreach (string defName in selectedTargets.ToList())
                if (visible.Any(def => def.defName == defName))
                    settings.AssignTarget(defName, preset.Id);
            mod.WriteSettings();
        }
        Rect summary = new(assign.xMax + 8f, y, Mathf.Max(100f, rect.width - assign.xMax - 8f), 24f);
        Widgets.Label(summary, "선택 " + selectedTargets.Count + "개 · 전체 " + all.Count + "개");
        y += 29f;

        int columns = Mathf.Max(1, Mathf.FloorToInt((rect.width + TileGap) / (TileSize + TileGap)));
        float tileWidth = (rect.width - (columns - 1) * TileGap) / columns;
        int rows = Mathf.CeilToInt(visible.Count / (float)columns);
        for (int i = 0; i < visible.Count; i++)
        {
            ThingDef def = visible[i];
            int rowIndex = i / columns;
            int column = i % columns;
            Rect tile = new(column * (tileWidth + TileGap), y + rowIndex * 116f, tileWidth, 110f);
            Widgets.DrawMenuSection(tile);
            bool wasSelected = selectedTargets.Contains(def.defName);
            bool selected = wasSelected;
            if (selected) Widgets.DrawHighlightSelected(tile);

            Rect icon = new(tile.x + (tile.width - 62f) * 0.5f, tile.y + 2f, 62f, 62f);
            Widgets.DefIcon(icon, def, null, 1f, null, true);

            Rect check = new(tile.x + 3f, tile.y + 66f, tile.width - 6f, 20f);
            Widgets.CheckboxLabeled(check, Text.ClampTextWithEllipsis(check, def.LabelCap.ToString()), ref selected);
            if (selected != wasSelected)
            {
                if (selected) selectedTargets.Add(def.defName);
                else selectedTargets.Remove(def.defName);
                selectionChanged = true;
            }

            string assignedId = settings.GetAssignedPresetId(def.defName);
            LillyClothesApparelPreset assigned = settings.ApparelPresets.FirstOrDefault(item => item.Id == assignedId);
            Rect presetLabel = new(tile.x + 3f, tile.y + 87f, tile.width - 6f, 18f);
            Widgets.Label(presetLabel, Text.ClampTextWithEllipsis(presetLabel,
                "프리셋: " + (assigned?.Name ?? "기본")));
            TooltipHandler.TipRegion(tile, def.LabelCap + "\n" + def.defName
                + "\n적용 프리셋: " + (assigned?.Name ?? "기본"));
        }

        if (selectionChanged)
        {
            preset.ApplyTargetDefNames = selectedTargets
                .Distinct(StringComparer.Ordinal)
                .OrderBy(name => name, StringComparer.OrdinalIgnoreCase)
                .ToList();
            preset.ApplyTargetSelectionInitialized = true;
            mod.WriteSettings();
        }
    }

    private void EnsureApplyTargetSelectionInitialized(LillyClothesApparelPreset preset)
    {
        if (preset == null || preset.ApplyTargetSelectionInitialized)
            return;

        preset.ApplyTargetDefNames = GetOwnApparelDefs()
            .Where(def => settings.GetAssignedPresetId(def.defName) == preset.Id)
            .Select(def => def.defName)
            .ToList();
        preset.ApplyTargetSelectionInitialized = true;
        mod.WriteSettings();
    }

    private List<ThingDef> GetOwnApparelDefs()
    {
        return DefDatabase<ThingDef>.AllDefsListForReading
            .Where(def => def != null && def.apparel != null && def.modContentPack == mod.ContentPack)
            .OrderBy(def => def.LabelCap.ToString(), StringComparer.OrdinalIgnoreCase)
            .ThenBy(def => def.defName, StringComparer.Ordinal)
            .ToList();
    }

    private List<ThingDef> GetCraftingMaterials()
    {
        return DefDatabase<ThingDef>.AllDefsListForReading
            .Where(def => def != null
                && (def.IsStuff || (def.thingCategories != null && def.thingCategories.Count > 0))
                && def.category == ThingCategory.Item)
            .OrderBy(def => def.modContentPack?.Name, StringComparer.OrdinalIgnoreCase)
            .ThenBy(def => def.LabelCap.ToString(), StringComparer.OrdinalIgnoreCase)
            .ToList();
    }

    private void DrawFooter(Rect rect)
    {
        LillyClothesApparelPreset preset = CurrentPreset;
        Rect status = new(rect.x, rect.y, rect.width - 186f, rect.height);
        Widgets.Label(status, preset == null
            ? "선택된 프리셋 없음"
            : "선택 프리셋: " + preset.Name
                + " · 이 프리셋 적용대상 " + GetOwnApparelDefs().Count(def =>
                    settings.GetAssignedPresetId(def.defName) == preset.Id) + "개");
        Rect apply = new(rect.xMax - 180f, rect.y, 180f, rect.height);
        if (Widgets.ButtonText(apply, "저장 및 Def 적용"))
            ApplyAllPresets();
    }

    private void ApplyAllPresets()
    {
        settings.EnsureDefaults();
        settings.EnsureTargetAssignments(mod.ContentPack);
        LillyClothesCustomApparelLayerManager.RegisterAll(settings.CustomApparelLayers, mod.ContentPack);
        mod.WriteSettings();
        int recipeCount;
        int changed = LillyClothesApparelSettingsApplier.Apply(settings, mod.ContentPack, out recipeCount);
        Messages.Message(
            "프리셋 적용 완료: 의류 " + changed + "개, 자동 제작 레시피 " + recipeCount + "개",
            MessageTypeDefOf.PositiveEvent, false);
    }

    private void AddCategory()
    {
        if (string.IsNullOrWhiteSpace(categoryNameBuffer))
            return;
        var category = new LillyClothesApparelPresetCategory(categoryNameBuffer.Trim());
        settings.PresetCategories.Add(category);
        selectedCategoryId = category.Id;
        categoryNameBuffer = string.Empty;
    }

    private void DeleteCategory(LillyClothesApparelPresetCategory category)
    {
        LillyClothesApparelPresetCategory destination = settings.PresetCategories
            .FirstOrDefault(item => item.Id != category.Id);
        if (destination == null) return;
        foreach (LillyClothesApparelPreset preset in settings.ApparelPresets
            .Where(item => item.CategoryId == category.Id))
            preset.CategoryId = destination.Id;
        settings.PresetCategories.Remove(category);
        if (selectedCategoryId == category.Id) selectedCategoryId = destination.Id;
    }

    private void CreatePreset()
    {
        LillyClothesApparelPresetCategory category = settings.PresetCategories
            .FirstOrDefault(item => item.Id == selectedCategoryId)
            ?? settings.PresetCategories.First();
        var preset = new LillyClothesApparelPreset(category.Id, "새 프리셋");
        settings.ApparelPresets.Add(preset);
        selectedPresetId = preset.Id;
        selectedCategoryId = category.Id;
    }

    private void DuplicatePreset()
    {
        LillyClothesApparelPreset source = CurrentPreset;
        if (source == null) return;
        LillyClothesApparelPreset clone = ClonePreset(source);
        clone.Id = Guid.NewGuid().ToString("N");
        clone.IsDefault = false;
        clone.Name = source.Name + " - 복사본";
        settings.ApparelPresets.Add(clone);
        selectedPresetId = clone.Id;
        selectedCategoryId = clone.CategoryId;
    }

    private void DeletePreset(LillyClothesApparelPreset preset)
    {
        if (preset == null || preset.IsDefault || settings.ApparelPresets.Count <= 1)
            return;
        LillyClothesApparelPreset fallback = settings.GetDefaultPreset();
        settings.PresetTargetAssignments.RemoveAll(item => item.PresetId == preset.Id);
        settings.ApparelPresets.Remove(preset);
        if (selectedPresetId == preset.Id)
            selectedPresetId = fallback?.Id;
    }

    private void SetDefaultPreset(LillyClothesApparelPreset preset)
    {
        if (preset == null) return;
        foreach (LillyClothesApparelPreset item in settings.ApparelPresets)
            item.IsDefault = item.Id == preset.Id;
        preset.IsDefault = true;
        settings.DefaultPresetId = preset.Id;
    }

    private void DrawSection(float width, ref float y, string title)
    {
        Widgets.DrawBoxSolid(new Rect(0f, y, width, 25f), new Color(0f, 0f, 0f, 0.24f));
        Widgets.Label(new Rect(5f, y + 2f, width - 10f, 21f), title);
        y += 29f;
    }

    private void DrawDivider(float width, ref float y)
    {
        Widgets.DrawLineHorizontal(0f, y + 2f, width);
        y += 8f;
    }

    private void DrawHint(float width, ref float y, string text)
    {
        Widgets.Label(new Rect(2f, y, width - 4f, 38f), text);
        y += 40f;
    }

    private void DrawToggle(float width, ref float y, string label, ref bool value)
    {
        Rect row = new(0f, y, width, 25f);
        Widgets.CheckboxLabeled(row, label, ref value);
        y += 27f;
    }

    private void DrawTextInput(float width, ref float y, string label, ref string value)
    {
        const float labelWidth = 150f;
        Widgets.Label(new Rect(0f, y, labelWidth, 24f), label);
        value = Widgets.TextField(new Rect(labelWidth + 4f, y,
            Mathf.Max(120f, width - labelWidth - 8f), 24f), value ?? string.Empty);
        y += 27f;
    }

    private void DrawIntInput(float width, ref float y, string label, ref int value, int minimum)
    {
        const float labelWidth = 150f;
        Widgets.Label(new Rect(0f, y, labelWidth, 24f), label);
        string key = "int:" + label;
        string text = GetNumberBuffer(key, value);
        text = Widgets.TextField(new Rect(labelWidth + 4f, y,
            Mathf.Min(180f, width - labelWidth - 8f), 24f), text);
        SetNumberBuffer(key, text);
        if (int.TryParse(text, out int parsed))
            value = Math.Max(minimum, parsed);
        y += 27f;
    }

    private string GetNumberBuffer(string key, int value) =>
        numberBuffers.TryGetValue(key, out string text) ? text : value.ToString(CultureInfo.InvariantCulture);

    private string GetNumberBuffer(string key, float value) =>
        numberBuffers.TryGetValue(key, out string text) ? text : value.ToString(CultureInfo.InvariantCulture);

    private void SetNumberBuffer(string key, string value) => numberBuffers[key] = value ?? string.Empty;

    private void SaveBackup()
    {
        try
        {
            selectedBackup = ApparelPresetBackupManager.Save(settings, backupName);
            mod.WriteSettings();
            Messages.Message("전체 설정 백업 저장: " + selectedBackup,
                MessageTypeDefOf.PositiveEvent, false);
        }
        catch (Exception exception)
        {
            Log.Error("[Lilly-Clothes] 설정 백업 저장 실패: " + exception);
            Messages.Message("설정 백업 저장에 실패했습니다. 로그를 확인하세요.",
                MessageTypeDefOf.RejectInput, false);
        }
    }

    private void RestoreBackup(string name)
    {
        try
        {
            LillyClothesSettings loaded = ApparelPresetBackupManager.Load(name);
            mod.RestoreSettings(loaded);
            settings.EnsureDefaults();
            ApplyAllPresets();
            Messages.Message("전체 설정 백업을 복원했습니다: " + name,
                MessageTypeDefOf.PositiveEvent, false);
        }
        catch (Exception exception)
        {
            Log.Error("[Lilly-Clothes] 설정 백업 복원 실패: " + exception);
            Messages.Message("설정 백업 복원에 실패했습니다. 로그를 확인하세요.",
                MessageTypeDefOf.RejectInput, false);
        }
    }

    private void CreateCustomLayer()
    {
        if (!LillyClothesCustomApparelLayerManager.IsValidDefName(customLayerDefName))
        {
            Messages.Message("DefName은 영문자로 시작하고 영문자·숫자·밑줄만 사용할 수 있습니다.",
                MessageTypeDefOf.RejectInput, false);
            return;
        }
        if (string.IsNullOrWhiteSpace(customLayerLabel))
        {
            Messages.Message("표시 이름을 입력하세요.", MessageTypeDefOf.RejectInput, false);
            return;
        }
        if (!int.TryParse(customLayerDrawOrder, out int order))
        {
            Messages.Message("drawOrder는 정수여야 합니다.", MessageTypeDefOf.RejectInput, false);
            return;
        }
        if (settings.CustomApparelLayers.Any(item => item.DefName == customLayerDefName)
            || DefDatabase<ApparelLayerDef>.GetNamedSilentFail(customLayerDefName) != null)
        {
            Messages.Message("이미 같은 DefName의 ApparelLayerDef가 있습니다.",
                MessageTypeDefOf.RejectInput, false);
            return;
        }

        settings.CustomApparelLayers.Add(new LillyClothesCustomApparelLayerDefinition
        {
            DefName = customLayerDefName.Trim(),
            Label = customLayerLabel.Trim(),
            DrawOrder = order
        });
        if (!presetDummyContains(CurrentPreset, customLayerDefName))
            CurrentPreset.ApparelLayerDefNames.Add(customLayerDefName);
        CurrentPreset.ReplaceApparelLayers = true;
        mod.WriteSettings();
        Messages.Message("커스텀 레이어 설정을 저장했습니다. '저장 및 Def 적용'을 눌러 런타임 등록하세요.",
            MessageTypeDefOf.PositiveEvent, false);
    }

    private static bool presetDummyContains(LillyClothesApparelPreset preset, string name) =>
        preset?.ApparelLayerDefNames?.Contains(name) == true;

    private void SaveCommonStatPreset(LillyClothesApparelPreset preset)
    {
        if (string.IsNullOrWhiteSpace(commonStatPresetName))
        {
            Messages.Message("스탯 템플릿 이름을 입력하세요.", MessageTypeDefOf.RejectInput, false);
            return;
        }
        LillyClothesCommonStatPreset template = ToCommonStatPreset(preset);
        template.Name = commonStatPresetName.Trim();
        settings.CommonStatPresets.Add(template);
        mod.WriteSettings();
    }

    private static LillyClothesCommonStatPreset ToCommonStatPreset(LillyClothesApparelPreset preset)
    {
        return new LillyClothesCommonStatPreset
        {
            Name = preset.Name + " 스탯",
            ClearOriginalStats = preset.ClearOriginalStats,
            StatBases = CloneStatSettings(preset.StatBaseSettings),
            StatFactors = CloneStatSettings(preset.StatFactorSettings),
            StatOffsets = CloneStatSettings(preset.StatOffsetSettings)
        };
    }

    private static List<ApparelPresetStatSetting> CloneStatSettings(
        IEnumerable<ApparelPresetStatSetting> source)
    {
        return (source ?? Enumerable.Empty<ApparelPresetStatSetting>())
            .Where(item => item != null)
            .Select(item => new ApparelPresetStatSetting(item.StatDefName, item.Value) { Mode = item.Mode })
            .ToList();
    }

    private static void ApplyCommonStatPreset(
        LillyClothesCommonStatPreset source,
        LillyClothesApparelPreset target)
    {
        target.ClearOriginalStats = source.ClearOriginalStats;
        target.StatBaseSettings = CloneStatSettings(source.StatBases);
        target.StatFactorSettings = CloneStatSettings(source.StatFactors);
        target.StatOffsetSettings = CloneStatSettings(source.StatOffsets);
    }

    private void CopyTabFields(
        LillyClothesApparelPreset source,
        LillyClothesApparelPreset target,
        EditorTab tab)
    {
        switch (tab)
        {
            case EditorTab.General:
                target.OverrideDescription = source.OverrideDescription;
                target.CustomDescription = source.CustomDescription;
                target.AppendLabelSuffix = source.AppendLabelSuffix;
                target.LabelSuffix = source.LabelSuffix;
                target.OverrideStackLimit = source.OverrideStackLimit;
                target.StackLimit = source.StackLimit;
                break;
            case EditorTab.Stats:
                ApplyCommonStatPreset(ToCommonStatPreset(source), target);
                break;
            case EditorTab.ThingCategories:
                target.OverrideThingCategories = source.OverrideThingCategories;
                target.UseLillyClothesPresetCategory = source.UseLillyClothesPresetCategory;
                target.ThingCategoryDefNames = new List<string>(source.ThingCategoryDefNames);
                break;
            case EditorTab.TradeTags:
                target.ReplaceTradeTags = source.ReplaceTradeTags;
                target.TradeTags = new List<string>(source.TradeTags);
                break;
            case EditorTab.CraftingMaterials:
                target.UseCustomCost = source.UseCustomCost;
                target.CustomCostMaterials = source.CustomCostMaterials
                    .Select(item => new ApparelCostSetting(item.ThingDefName, item.Count)).ToList();
                break;
            case EditorTab.CraftingOptions:
                target.UseCustomProductCount = source.UseCustomProductCount;
                target.CustomProductCount = source.CustomProductCount;
                target.UseCustomWorkAmount = source.UseCustomWorkAmount;
                target.CustomWorkAmount = source.CustomWorkAmount;
                target.UseStuffIngredient = source.UseStuffIngredient;
                target.CustomCostStuffCount = source.CustomCostStuffCount;
                target.CustomStuffCategoryDefNames = new List<string>(source.CustomStuffCategoryDefNames);
                break;
            case EditorTab.RecipeWorktables:
                target.RecipeUserMode = source.RecipeUserMode;
                target.RecipeUserDefNames = new List<string>(source.RecipeUserDefNames);
                break;
            case EditorTab.ApparelTags:
                target.ReplaceApparelTags = source.ReplaceApparelTags;
                target.ApparelTags = new List<string>(source.ApparelTags);
                break;
            case EditorTab.BodyParts:
                target.ReplaceBodyPartGroups = source.ReplaceBodyPartGroups;
                target.BodyPartGroupDefNames = new List<string>(source.BodyPartGroupDefNames);
                break;
            case EditorTab.ApplyTargets:
                target.ApplyTargetDefNames = new List<string>(
                    source.ApplyTargetDefNames ?? new List<string>());
                target.ApplyTargetSelectionInitialized = source.ApplyTargetSelectionInitialized;
                break;
            case EditorTab.ApparelLayers:
                target.ReplaceApparelLayers = source.ReplaceApparelLayers;
                target.ApparelLayerDefNames = new List<string>(source.ApparelLayerDefNames);
                target.ManualApparelLayerDrawOrderOverrides =
                    source.ManualApparelLayerDrawOrderOverrides.Select(item =>
                        new LillyClothesApparelLayerDrawOrderOverride(
                            item.ApparelLayerDefName, item.DrawOrder)).ToList();
                break;
        }
    }

    private static LillyClothesApparelPreset ClonePreset(LillyClothesApparelPreset source)
    {
        return new LillyClothesApparelPreset(source.CategoryId, source.Name, source.IsDefault)
        {
            Id = source.Id,
            ApplyTargetDefNames = new List<string>(
                source.ApplyTargetDefNames ?? new List<string>()),
            ApplyTargetSelectionInitialized = source.ApplyTargetSelectionInitialized,
            OverrideDescription = source.OverrideDescription,
            CustomDescription = source.CustomDescription,
            AppendLabelSuffix = source.AppendLabelSuffix,
            LabelSuffix = source.LabelSuffix,
            OverrideStackLimit = source.OverrideStackLimit,
            StackLimit = source.StackLimit,
            UseCustomProductCount = source.UseCustomProductCount,
            CustomProductCount = source.CustomProductCount,
            UseCustomWorkAmount = source.UseCustomWorkAmount,
            CustomWorkAmount = source.CustomWorkAmount,
            UseCustomCost = source.UseCustomCost,
            CustomCostMaterials = source.CustomCostMaterials.Select(item =>
                new ApparelCostSetting(item.ThingDefName, item.Count)).ToList(),
            UseStuffIngredient = source.UseStuffIngredient,
            CustomCostStuffCount = source.CustomCostStuffCount,
            CustomStuffCategoryDefNames = new List<string>(source.CustomStuffCategoryDefNames),
            OverrideThingCategories = source.OverrideThingCategories,
            UseLillyClothesPresetCategory = source.UseLillyClothesPresetCategory,
            ThingCategoryDefNames = new List<string>(source.ThingCategoryDefNames),
            ReplaceTradeTags = source.ReplaceTradeTags,
            TradeTags = new List<string>(source.TradeTags),
            ReplaceApparelTags = source.ReplaceApparelTags,
            ApparelTags = new List<string>(source.ApparelTags),
            ReplaceBodyPartGroups = source.ReplaceBodyPartGroups,
            BodyPartGroupDefNames = new List<string>(source.BodyPartGroupDefNames),
            ReplaceApparelLayers = source.ReplaceApparelLayers,
            ApparelLayerDefNames = new List<string>(source.ApparelLayerDefNames),
            ManualApparelLayerDrawOrderOverrides = source.ManualApparelLayerDrawOrderOverrides.Select(item =>
                new LillyClothesApparelLayerDrawOrderOverride(
                    item.ApparelLayerDefName, item.DrawOrder)).ToList(),
            RecipeUserMode = source.RecipeUserMode,
            RecipeUserDefNames = new List<string>(source.RecipeUserDefNames),
            ClearOriginalStats = source.ClearOriginalStats,
            StatBaseSettings = CloneStatSettings(source.StatBaseSettings),
            StatFactorSettings = CloneStatSettings(source.StatFactorSettings),
            StatOffsetSettings = CloneStatSettings(source.StatOffsetSettings)
        };
    }
}
