# Lilly-Clothes

A modern women's apparel and visual-customization mod for RimWorld 1.7.

## Project goal

The goal is visual customization of pawns through modern women's clothing, not gameplay power. Apparel uses project-specific wear-layer definitions. Optional shared Stat Base, Factor, and Offset settings are available in Mod Settings, but are disabled by default; clothing grants no additional performance bonuses unless the user explicitly enables those settings.

## Pawn body and head reference

The body references for regular apparel alignment are stored in this repository under `docs/body-reference/`:

- `docs/body-reference/Naked_Thin_south.png`
- `docs/body-reference/Naked_Thin_north.png`
- `docs/body-reference/Naked_Thin_east.png`

Inspect the actual PNG dimensions, transparent bounds, and reference coordinates before creating apparel overlays. Do not guess unverified dimensions or offsets, and do not modify or embed the reference pawn textures in apparel assets.

## Current development status

- Targets RimWorld 1.7.
- The main scope is modern women's apparel.
- Item Defs and artwork use XML and textures. Hiding the pawn's base-body render is handled by the Harmony patch in `Source/Patches/PawnRenderNodeWorkerBodyPatch.cs`.
- Regular apparel supports the Thin body type only. Rendering on other body types is not described or assumed until verified.
- Each apparel directional PNG and inventory icon has a fixed canvas size of exactly 256×256 pixels.
- All wearable items inherit `LillyClothes_EquipmentBase`; regular clothing and headwear inherit `LillyClothes_ClothingBase` and `LillyClothes_HeadwearBase`, respectively.
- Pawn body references and head-alignment images are stored in `docs/body-reference/`.
- Apparel and headwear additions and maintenance history are recorded in [CHANGELOG.txt](CHANGELOG.txt). This README does not duplicate dated item-name lists or cumulative counts.
- In-game apparel and Bills UI tests are separate validation steps; tests that have not been run are not marked complete.
## Main Mod Options layout

The main Mod Options screen uses two side-by-side columns. The left column contains base-body visibility and general logging options. The right column contains the default repeat policy and include-equipped option for new Bills. Recipe registration and the settings-window buttons remain below both columns.

## Lilly Framework apparel settings

The shared settings window uses the required [Lilly Framework](https://github.com/RimWorldLilly/Lilly-Framework) `EquipmentSettingsWindow`. **Targets** is a Framework tab rather than a side-by-side panel, so target selection and apparel settings share the full-width window and are switched through tabs. Stats have a dedicated tab, separate from General, Thing Categories, Trade Tags, Crafting Materials, Crafting Options, Recipe Worktables, Apparel Tags, Body Parts, Apparel Layers, and Apparel Appearance. Existing presets, target assignments, categories, stats, and tab/list/common-stat templates are migrated to the Framework preset library on first launch.

Target categories are split into `Apparel > Lilly-Clothes > clothing/accessory`. Clothing, tops, and bottoms are clothing; hats, head ornaments, apparel ornaments, glasses, masks, and earrings are accessories. The subcategory is retained at runtime, followed by a refresh of category children and storage caches.

## Apparel Def presets and apply targets

The **Apparel Preset Manager** in Mod Settings edits existing apparel ThingDefs owned by Lilly-Clothes. It does not create or clone apparel Defs. HairDef hairstyles and apparel from other mods are excluded from the target list.

- **Preset management**: Add, rename, and delete categories; create, rename, describe, duplicate, and delete presets; and choose the default preset. Preset descriptions are searchable in the list.
- **Apply Targets**: Browse Lilly-Clothes apparel Defs as icon tiles, search, multi-select, and assign the current preset to selected items. The selection is stored per preset and remains after reopening the editor. Tab templates also copy and restore the Apply Targets selection. Newly loaded apparel is assigned to the default preset automatically.
- **General settings**: Configure descriptions, label suffixes, and stack limits per preset. DefName prefixes and equipment generation are omitted because this editor modifies existing Defs directly.
- **Stats**: Set each StatDef's Base, Factor, and Offset independently to Keep Original, Set Value, or Remove Original. Optionally clear all original stats before applying explicit values. Supports a comparison Def, common stat templates, and stat copy/paste.
- **ThingCategory and tags**: All Lilly-Clothes apparel and headwear are assigned to `Items > Apparel > Lilly-Clothes > clothing/accessory` by default. Each preset can keep the original categories, replace them with selected categories, or explicitly use the dedicated category. Trade Tags and Apparel Tags are selectable from mod-grouped lists and can replace or extend the original lists.
- **Crafting materials and Stuff**: Configure fixed ingredients and counts, Stuff usage, Stuff count, and allowed StuffCategoryDefs for each preset.
- **Crafting options and worktables**: Configure product count, work amount, and recipe worktable users. Worktable modes are Keep Original, Add Selected, Replace with Selected, and No Recipe.
- **Apparel properties**: Replace BodyPartGroupDef and ApparelLayerDef lists. Register custom ApparelLayerDefs at runtime and override draw order per preset for the selected final apparel layer.
- **Tab and list templates**: Save/load/copy/paste the settings of each editor tab and the selected tag/Def lists. Apply-target selections can also be saved as named lists.
- **Full settings backup**: Save and restore categories, presets, target assignments, list/tab templates, common stat templates, and custom apparel layers as XML files under `Config/LillyClothes/`.

Existing shared crafting, material, and stat settings are migrated once into the **Default Preset** during the upgrade. Applying settings first restores each original Def snapshot, then applies the preset assigned to that apparel item, preventing stale values from a previously selected preset.

The **Register all current mod recipes** action in Mod Options enables every apparel and headwear recipe at the dedicated tailoring bench. Each placed Lilly-Clothes tailoring bench also has a **Refresh apparel recipes on this bench** gizmo: it deletes all Lilly-Clothes Bills on that one bench and recreates Bills for currently enabled recipes. This resets per-Bill ingredient filters, quality/hit-point ranges, storage settings, and repeat policies on that bench only; Bills from other mods and other workbenches are untouched. The Mod Options checkbox **Include equipped items in target counts** sets `includeEquipped` for newly registered Bills, counting Lilly-Clothes products worn, equipped, or directly carried by colonists toward TargetCount. It is a creation-time default only. Existing Bills retain their own `includeEquipped` value and are never overwritten by changing the option or loading a save. The default repeat policy for new Bills can be set to `TargetCount` (default: 10 finished products on that map), `RepeatCount` (the configured number of production runs), or `Forever`. The selected repeat policy is applied when a new apparel Bill is added. Target Count is measured against finished products on that map; production stops at the target and resumes if the count later drops. Copied/pasted Bills do not receive the automatic repeat policy. The bulk registration action creates missing Bills on every currently placed player-owned Lilly-Clothes tailoring bench across all loaded maps; it does not duplicate or alter existing Bills. Lilly-Clothes benches also keep the Add Bill button visible after the vanilla 15-Bill threshold.

- **Ground-item beauty**: The shared `LillyClothes_EquipmentBase` sets `Beauty=0`, so dropped apparel and headwear do not reduce room beauty.

## Apparel color and ground rendering

Apparel and headwear PNGs contain their finished colors and shading. Stuff remains a crafting ingredient, but its color must not overwrite the authored apparel artwork. Ingredient color transfer and manual recoloring are controlled separately.

- **Prevent Stuff color transfer**: The shared `recipeMaker` sets `useIngredientsForColor=false`. RimWorld 1.7 copies this value to the automatically generated `RecipeDef`, preventing ingredient colors from being transferred to crafted products. Stuff requirements, allowed categories, and Stuff gameplay effects remain unchanged.
- **Manual recoloring option**: The Mod Options setting **Preserve authored apparel colors (remove CompColorable)** is enabled by default. When enabled, it removes only `CompColorable` from Lilly-Clothes apparel and headwear, disabling manual recoloring. Turn it off to retain `CompColorable` and allow item recoloring. This option is independent of the Stuff ingredient color-transfer setting.
- **Neutral graphic tint**: The only `ColorGenerator_Options` choice is white (RGBA 1,1,1,1), and shared `graphicData` uses a white color with `Graphic_Multi` / `Cutout`. This prevents additional tinting of the finished PNG artwork.
- The option applies immediately to newly created items. Existing items use the current component setup after the saved game is loaded again. Check both ground-item and worn rendering.

## Abstract Def hierarchy and actual hairstyles

- `LillyClothes_EquipmentBase` is the common abstract ThingDef derived from `ApparelMakeableBase`. The actual `Defs/Apparel/Apparel_Base.xml` values are Cloth 1, `MaxHitPoints=10000`, `WorkToMake=1000`, and `Mass=0.5`; implied recipes use `LillyClothes_TailoringBench`. `useIngredientsForColor=false` prevents ingredient colors from tinting authored textures.
- `LillyClothes_HeadwearBase` covers the entire head with `FullHead` and uses the vanilla `Overhead` layer.
- `LillyClothes_ClothingBase` covers the full pawn from `FullHead` through the neck, torso, shoulders, arms, hands, waist, legs, and feet, using `LillyClothes_Layer_Outer`. Regular garments inherit these `bodyPartGroups`; only narrow-coverage ornaments such as belts or brooches replace the full list with `Inherit="False"`.
- Concrete wearable items inherit one of the apparel category bases and define item-specific identifiers and paths such as `defName`, `label`, `graphicData.texPath`, and `apparel.wornGraphicPath`. Regular clothing inherits the base `bodyPartGroups`; only narrow-coverage ornaments such as belts or brooches override the full list with `Inherit="False"`. Shared materials and crafting values remain in the base unless an item-specific exception is required.
- Actual hairstyles use `HairDef`, not an apparel `ThingDef`. `Defs/Hair/Hair_Base.xml` defines `LillyClothes_HairBase` as a separate abstract `HairDef` base with `styleGender` set to `Any` by default. Each concrete hairstyle Def supplies its `label`, `texPath`, and any required style tags; it can override `styleGender` when needed. Hairstyles are style definitions, not inventory apparel or crafting recipes, so they do not inherit the apparel bases or use the tailoring bench.
- Define hairstyles as HairDefs under `Defs/Hair/<Group>/Hair_<Name>.xml`, with directional textures under `Textures/Hair/<Group>/<Name>/` and translations under `Languages/<Language>/DefInjected/HairDef/`. Chest-length hair is the default; create shorter hair when the reference image shows hair only.

## Actual hairstyle files and texture rules

Hairstyles follow a separate asset convention from apparel. See the [hairstyle art skill](.agents/skills/rimworld-hairstyle-art/SKILL.md) for the full production and validation workflow.

- Def file: `Defs/Hair/<Group>/Hair_<Name>.xml`
- defName: `LillyClothes_Hair_<Name>`
- Texture folder: `Textures/Hair/<Group>/<Name>/`
- Base texPath: `Hair/<Group>/<Name>/<Name>` (omit the `Textures/` prefix, `.png`, and direction suffix)
- Prepare `_north`, `_east`, and `_south` by default. Add `_west` when the west-facing style is asymmetric to the east-facing one; otherwise the game can mirror the east texture for west.
- The default style icon uses the south texture. Add `<Name>_icon.png` and `iconPath` only when a separate icon is needed.
- Both HairDef and apparel graphics support four directional slots, but HairDef does not append an Apparel body-type suffix.
- HairDef uses `Graphic_Multi` with the `CutoutHair` shader and receives the pawn's hair color. Use neutral shading and a transparent background as the baseline.
- `styleGender` affects gender-based selection weighting; it is not a hard gender restriction. `styleTags` can affect age filters and style selection, so only use verified tags.
- Hairstyles do not use the apparel `_Thin` body-type suffix and follow the separate HairDef asset rules. Their reference canvas is a 256×256px square.

## Icons and file naming

Every item must include an inventory icon and worn graphics. Regular apparel uses the Thin body type (`_Thin_` filename suffix); headwear uses directional graphics without a body-type suffix. See the [apparel art skill](.agents/skills/rimworld-apparel-art/SKILL.md) for naming and XML path rules.

## Cosmetic and image rules

- Do not add movement-speed, armor, insulation, toxic/vacuum resistance, work-speed, carrying-capacity, mood, or other performance bonuses.
- Keep only durability and the item data required for normal game handling by default. Optional shared stat overrides are disabled unless the user explicitly enables them.
- Each apparel directional PNG and inventory icon must be exactly 256×256 pixels.
- Use uniquely named project-owned apparel layers and verify their in-game draw order and co-wear behavior.

## Development documents

- [AI work guide](AI_WORK_GUIDE.md)
- [Apparel art skill](.agents/skills/rimworld-apparel-art/SKILL.md)
- [Hairstyle art skill](.agents/skills/rimworld-hairstyle-art/SKILL.md)
- [Development plan](plan.md)
- [RimWorldModBase common development rules](https://github.com/RimWorldLilly/RimWorldModBase/blob/master/README.MD)

## Artwork production workflow

To avoid unnecessary image generation, create only one initial sample image, then proceed directly to the actual in-game apparel PNGs. Do not create multiple candidates, concept boards, or repeated intermediate renders unless explicitly requested. See the [apparel art skill](.agents/skills/rimworld-apparel-art/SKILL.md).


## Research and crafting skill restrictions

Cosmetic apparel has no research prerequisite or crafting skill-level restriction by default. Add either restriction to an individual item only when explicitly requested by the user.


## Side-view apparel alignment

The east-facing apparel uses the user-set fixed angle of **12.1° clockwise** from `docs/body-reference/Naked_Thin_east.png`. Align the garment's shoulder, waist, hem, seams, folds, and decorative details with the body's pose.
## Dedicated crafting workbench

- Def: `LillyClothes_TailoringBench` (`Defs/Buildings/Building_LillyClothes.xml`).
- A 1×1 manual tailoring bench that does not require electricity.
- Automatically generated recipes for all apparel and headwear are routed to this workbench by `recipeMaker.recipeUsers` in the shared `LillyClothes_EquipmentBase`. Separate per-item `RecipeDef` XML files are not required.
- Pawn work scheduling is connected separately by `Patches/WorkGivers/DoBillsMakeApparel.xml`, which adds this bench to the vanilla `DoBillsMakeApparel` WorkGiver's `fixedBillGiverDefs`. That WorkGiver belongs to the `Tailoring` work type. `recipeUsers` controls recipe availability at the bench; `fixedBillGiverDefs` makes the bench a target for the pawn's tailoring job.
- Its graphic path is `Things/Building/Production/LillyClothes_TailoringBench`; the texture must be created separately.


## Per-apparel dye permissions

Choose which apparel Defs retain `CompColorable`.

- Dyeing is disabled by default. Only selected apparel retains `CompColorable` and can be recolored at the styling station.
- **Per-apparel dye settings** uses a grid of apparel icon tiles with item names and checkboxes. Search matches both labels and DefNames; clicking the full apparel tile toggles its state, alongside allow/disable-all actions. Only visible tile rows are drawn while scrolling to keep large apparel lists responsive.
- Saves from versions where the old global coloring-removal option was disabled are migrated with all existing Lilly-Clothes apparel allowed. Saves that used the old default (dyeing disabled) keep that behavior.
- This changes the component setup on the Def and therefore applies to newly created apparel items. Existing item instances are not retroactively modified.
- Other Lilly Framework appearance settings, such as preset-specific base-body hiding, remain available. The old preset-wide `CompColorable` removal value is ignored; this per-apparel allow-list takes precedence.

## Hide the pawn's base body

Enable **Hide base body when wearing Lilly-Clothes apparel** in Mod Settings to hide only the pawn's default body graphic while at least one regular Lilly-Clothes apparel item is worn.

- Disabled by default to preserve the existing appearance.
- **Apply to apparel from all mods** controls whether apparel from other mods is also checked; when disabled, only Lilly-Clothes apparel is checked.
- Headwear (`Overhead`) and eyewear (`EyeCover`) layers alone do not hide the body.
- Head, hair, hats, apparel, and other render nodes remain visible.
- The base body becomes visible again after all qualifying apparel is removed.
- The setting also applies to pawn portraits.


## Random Apparel add-on

The random apparel Def, stats, dedicated apparel layer, storage category, tailoring workbench, crafting recipes, appearance selection, and source texture pool are owned exclusively by the standalone [Lilly Random Apparel](https://github.com/RimWorldLilly/Lilly-Random-Apparel) mod. Lilly-Clothes is not a required dependency and manages only its own apparel and crafting settings. The legacy DefName and per-item Scribe keys are retained for save compatibility.

Random texture pool browsing, selected/not-selected filtering, bulk add/remove, and Apply/Cancel actions are available only in Lilly Random Apparel's own settings window. Lilly-Clothes does not expose a Random Apparel Texture tab or any separate editing entry point in its Apparel Preset Manager.

Without Lilly Random Apparel, this mod provides regular apparel, headwear, and apparel preset features only.

## Remove Lilly-Clothes recipes from all workbenches

- **Remove Lilly-Clothes recipes from all workbenches** scans player-owned workbenches on all loaded maps and deletes only Bills whose products are Lilly-Clothes apparel.
- The disabled state is saved, so these recipes remain unavailable after reloading a save. Use **Register all recipes** to enable them again.
- Bills belonging to other mods are preserved.

## Dye permission tiles

- The per-apparel dye window now uses the full apparel icon tile as the toggle instead of a checkbox. Enabled tiles use the selected highlight.
