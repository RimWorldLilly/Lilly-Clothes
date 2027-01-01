# Lilly-Clothes

A modern women's apparel and visual-customization mod for RimWorld 1.7.

Required dependencies: [Lilly Framework](https://github.com/RimWorldLilly/Lilly-Framework) and Harmony 3.0. Lilly Apparel Layer Manager is optional and supplies additional render metadata only when installed.

## Project goal

The goal is visual customization of pawns through modern women's clothing, not gameplay power. Apparel uses project-specific wear-layer definitions. Optional shared Stat Base, Factor, and Offset settings are available in Mod Settings, but are disabled by default; clothing grants no additional performance bonuses unless the user explicitly enables those settings.

## Pawn body and head reference

Lilly-Clothes does not depend on LillyDress for apparel content. Lilly Framework provides shared apparel settings and custom head-layer render-node routing and classification. Lilly Apparel Layer Manager is optional and adds conditional area and render-default metadata only when installed. For apparel alignment, use the Core pawn body and head textures from the active RimWorld 1.7 installation.

Inspect the actual PNG filenames, pixel dimensions, transparent bounds, body variants, and direction conventions before creating apparel artwork. Do not guess dimensions or offsets that have not been verified. Do not copy or modify the Core reference textures into this repository.

Existing apparel assets imported from another project must retain their source attribution and any required copyright or license notices. This historical provenance does not create a runtime dependency or define the reference assets for new artwork.

## Current development status

- Targets RimWorld 1.7.
- The main scope is modern women's apparel.
- Item Defs and artwork use XML and textures. Hiding the pawn's base-body render is implemented by the Harmony patch in `Source/Patches/PawnRenderNodeWorkerBodyPatch.cs`. The C# project targets .NET SDK 10 and uses the root `Build.bat` plus GitHub Actions build workflow.
- Each final apparel PNG is limited to 192 pixels wide and 192 pixels high; each directional image must independently meet this limit.
- Regular clothing uses project-owned ApparelLayerDefs. Lilly-Clothes headwear uses `LillyClothes_Layer_Overhead` (drawOrder 401) by default. Its dedicated Harmony prefix uses Lilly Framework's `EquipmentApparelLayerUtility` classifier and loads the authored `wornGraphicPath` directly for custom head-attached final layers, without appending a body-type suffix such as `_Thin`. This lets the same directional textures be shared across body types. Vanilla `Overhead` is not modified, preserving other mods' existing apparel behavior.
- `LillyClothes_HeadwearBase` covers the entire head with `FullHead` and uses `LillyClothes_Layer_Overhead`.
- Initial regular apparel supports the Female body variant only. Hats and other head accessories use directional graphics only, without gender- or body-type-specific variants.
- This mod uses PackageId Lilly.Clothes and does not require LillyDress to be installed or referenced at runtime.
- The Harajuku, Gothic Black, and Sweet Pink Lolita Dresses the general-clothing Cream Frill Dress, and six dresses and five headdresses copied from LillyDress now have Defs, inventory icons, and directional worn textures. In-game wear testing has not been run yet.
- More general outfits have been added since; on 2026-12-24 eight outfits were added (Burgundy Plaid Bow Cape Coat, Black-White Maid Lolita Dress, Pink Floral Wide-Sleeve Dress, Black Sailor Dress, Burgundy Witch Dress, Pink Fur Cape Coat, Blue Rose Maid Dress, and White-Blue Ribbon Dress) plus two separate headwear items (Burgundy Big Bow and Burgundy Witch Hat). Per-outfit previews are in `docs/previews/`.
- Twelve more outfits were added the same day (Black Lace Cape Lolita Dress, Black-White Cat Maid Dress, Sky-Blue Snow Fur Cape Dress, Cream Fur Bow Cape Coat, Lavender Cat Fur Cape Coat, Classic Maid Long Dress, Black-Pink Military Dress, Burgundy Tweed Fur Cape Dress, Burgundy-White Lolita Dress, White Blouse Plaid Skirt Set, Pink Bear Fur Coat, and Navy-Cream Prince Dress) plus three separate headwear items (Cat-Ear Maid Headdress, Maid Headdress, and Pink Bear-Ear Hood).
- Twelve more outfits were added next (Sky-Blue Bow Cape Coat, Black-Cream Gothic Lolita Dress, White Lace Blouse Skirt Set, Beige Fur Cape Coat, Pink Fox Maid Dress, Navy Sweater Plaid Skirt Set, Crimson Tiered Dress, Grey Plaid Idol Dress, Grey Fur Cape Coat, Burgundy Rabbit Scarf Coat, Cream Sailor Coat, and Black-White Nun Sailor Dress) plus three separate headwear items (Pink Fox-Ear Headdress, Cat-Ear Beret, and Grey Plaid Beret).
- Six more outfits were added next (Cream Fur-Collar Long Coat, Beige Fur-Collar Long Coat, White Wedding Dress, White-Blue Sheep Dress, Pink Cape Dress, and Black Dragon Qipao Dress) plus two separate headwear items (Silver Tiara and Sheep-Horn Headdress).
- Ten more outfits were added next (Deep Blue Off-Shoulder Coat Dress, Pink Strawberry Lolita Dress, Lavender Sailor Lolita Dress, Black-Gold Military Cape Dress, Black-White Corset Maid Dress, Sky Stripe Sailor Dress, Sky-Blue Snow Fur Coat Set, Purple Coat Plaid Skirt Set, Blue Butterfly Dress, and White-Pink Chinese Dress) plus three separate headwear items (Strawberry Hat, White Marine Hat, and White Snow Beret).
- The Christmas Plaid Dress and Wine Sailor Dress, which previously had textures only, now have Defs so they can be crafted and worn, and their back textures were redrawn instead of copying the front. The Wine Sailor Dress side texture was also redrawn.
- Seven more outfits were added next (Crimson Velvet Hood Cape Dress, Red Hood Gothic Dress, White-Red Piano Coat Set, Purple Kimono Lolita Dress, Black-White Long Maid Dress, White-Red Cat Sailor Uniform, and Black Butterfly Off-Shoulder Dress) plus one separate headwear item (White Wide-Brim Hat).
- Eleven actual hairstyles were added (long straight, long wavy, twin tails, ponytail, hime cut, long curly, side-part long, half-up long, low twin tails, side ponytail curl, and twin bun curl). All reach chest length and are HairDef-based, tinted by pawn hair color.
- Twenty-five more outfits were added next (Black-Sky Ribbon Lolita Dress, Navy Cat-Ear Coat Dress, Black-Grey Gothic Long Dress, Navy-Gold Musician Dress, White Hoodie Dress, Pink Jacket Plaid Skirt Uniform, Navy-Purple Floral Kimono, Cream Lace Tiered Dress, White-Black Sailor Dress, White-Navy Cape Dress, Red Cardigan Plaid Skirt Set, White-Purple Idol Uniform, Black-White Nun Dress, White-Red Shrine Dress, Pink Sailor Dress, Sky Sailor Dress, Sky Sailor Uniform, Red-White Strawberry Maid Dress, Pink Cherry Blossom Kimono, Pink Bear Maid Lolita Dress, Purple Maid Long Dress, White-Red-Black Shrine Gothic Dress, Pink Ribbon Coat Dress, White Jacket Beige Cardigan Uniform, and Sky Fur Cape Coat) plus four separate headwear items (Sky Big Bow, Cat-Ear Headband, Pink Sailor Beret, and Pink Bear-Ear Headdress).
- Twenty-nine more outfits were added next (Navy Cape Uniform, White Knit Off-Shoulder Dress, Black-Blue Idol Uniform, Pink Jacket Sailor Uniform, White-Pink Flower Off-Shoulder Dress, Pink Check Idol Dress, Red-White Chinese Maid Dress, White-Blue School Uniform, Navy Sailor Long Dress, White Sailor Long Dress, Red Christmas Cape Dress, Sky Fur Hood Coat, White-Black Off-Shoulder Maid Dress, Blue-White Star Dress, Navy Robe School Uniform, White Coat Brown Ribbon, White-Black Nun Maid Dress, Black-White Halter Maid Dress, Black Lolita White Lace Dress, Cream Duffle Coat Red Check Dress, Black Big Ribbon Dress, Grey Check Big Ribbon Dress, White-Blue Frill Jacket, Black-White Cross Maid Dress, Sky Check Sailor Dress, Pink Check Sailor Dress, Red Fur Coat, Black Cape Coat White Collar, and Navy-White Academy Uniform) plus six separate headwear items (Navy Beret, Flower Headband, Off-Shoulder Maid Headdress, Nun Veil, Sky Check Sailor Beret, and Pink Check Sailor Beret).

## Main Mod Options layout

The main Mod Options screen uses three columns. The left column contains base-body visibility and general logging options; the center column contains the default repeat policy and include-equipped option for new Bills; and the right column contains apparel management tools. These tools provide the Apparel Preset Manager, per-apparel dye settings, and the texture reload action. Register/Remove All Recipes remain below the three columns.

**Reload mod textures** clears and reloads Lilly-Clothes texture assets in the current session, then refreshes owned ThingDef graphics and icons plus render caches for pawns on loaded maps. Use it to inspect replaced or added PNG files without restarting the game. It does not reload XML Defs, translations, C# code, or assemblies; restart the game after changing those files.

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
- **Apparel properties**: Replace BodyPartGroupDef and ApparelLayerDef lists. Runtime custom ApparelLayerDef registration uses Framework's shared EquipmentApparelLayerManager API. Preset-specific draw-order overrides use Framework's EquipmentApparelLayerDrawOrderExtension. Head-attached layer classification uses Lilly Framework's `EquipmentApparelLayerUtility` API. Lilly Apparel Layer Manager metadata is conditional and optional.
- **Tab and list templates**: Save/load/copy/paste the settings of each editor tab and the selected tag/Def lists. Apply-target selections can also be saved as named lists.
- **Full settings backup**: Save and restore categories, presets, target assignments, list/tab templates, common stat templates, and custom apparel layers as XML files under `Config/LillyClothes/`.

Existing shared crafting, material, and stat settings are migrated once into the **Default Preset** during the upgrade. Applying settings first restores each original Def snapshot, then applies the preset assigned to that apparel item, preventing stale values from a previously selected preset.

The **Register all current mod recipes** action in Mod Options enables every apparel and headwear recipe at the dedicated tailoring bench, but automatically creates at most 15 Lilly-Clothes Bills per bench. Remaining enabled recipes can be selected manually from the workbench's **Add Bill** menu. Each placed Lilly-Clothes tailoring bench also has a **Refresh apparel recipes on this bench** gizmo: it deletes all Lilly-Clothes Bills on that bench and recreates up to 15 Bills for currently enabled recipes. This resets per-Bill ingredient filters, quality/hit-point ranges, storage settings, and repeat policies on that bench only; Bills from other mods and other workbenches are untouched. The Mod Options checkbox **Include equipped items in target counts** sets `includeEquipped` for newly registered Bills, counting Lilly-Clothes products worn, equipped, or directly carried by colonists toward TargetCount. It is a creation-time default only. Existing Bills retain their own `includeEquipped` value and are never overwritten by changing the option or loading a save. The default repeat policy for new Bills can be set to `TargetCount` (default: 10 finished products on that map), `RepeatCount` (the configured number of production runs), or `Forever`. The selected repeat policy is applied when a new apparel Bill is added. Target Count is measured against finished products on that map; production stops at the target and resumes if the count later drops. Copied/pasted Bills do not receive the automatic repeat policy. The bulk registration action creates missing Bills on every currently placed player-owned Lilly-Clothes tailoring bench across all loaded maps; it does not duplicate or alter existing Bills. Lilly-Clothes benches also keep the Add Bill button visible after the vanilla 15-Bill threshold.

- **Ground-item beauty**: The shared `LillyClothes_EquipmentBase` sets `Beauty=0`, so dropped apparel and headwear do not reduce room beauty.

## Apparel color and ground rendering

Apparel and headwear PNGs contain their finished colors and shading. Stuff remains a crafting ingredient, but its color must not overwrite the authored apparel artwork. Ingredient color transfer and manual recoloring are controlled separately.

- **Prevent Stuff color transfer**: The shared `recipeMaker` sets `useIngredientsForColor=false`. RimWorld 1.7 copies this value to the automatically generated `RecipeDef`, preventing ingredient colors from being transferred to crafted products. Stuff requirements, allowed categories, and Stuff gameplay effects remain unchanged.
- **Manual recoloring option**: The Mod Options setting **Preserve authored apparel colors (remove CompColorable)** is enabled by default. When enabled, it removes only `CompColorable` from Lilly-Clothes apparel and headwear, disabling manual recoloring. Turn it off to retain `CompColorable` and allow item recoloring. This option is independent of the Stuff ingredient color-transfer setting.
- **Neutral graphic tint**: The only `ColorGenerator_Options` choice is white (RGBA 1,1,1,1), and shared `graphicData` uses a white color with `Graphic_Multi` / `Cutout`. This prevents additional tinting of the finished PNG artwork.
- The option applies immediately to newly created items. Existing items use the current component setup after the saved game is loaded again. Check both ground-item and worn rendering.

## Abstract Def hierarchy and actual hairstyles

- `LillyClothes_EquipmentBase` is the common abstract ThingDef derived from `ApparelMakeableBase`. It centralizes Cloth cost (1), maximum hit points (10000), work amount (1000), and mass (0.5), and routes automatically generated apparel recipes to `LillyClothes_TailoringBench` through `recipeMaker.recipeUsers`.
- `LillyClothes_AccessoryBase` inherits `LillyClothes_EquipmentBase` and provides the shared accessory ThingCategory and description.
- `LillyClothes_HeadwearBase` inherits `LillyClothes_AccessoryBase`, covers the entire head with `FullHead`, and uses `LillyClothes_Layer_Overhead`.
- `LillyClothes_NeckAccessoryBase` inherits `LillyClothes_AccessoryBase` and defines the shared `Neck` body-part group and `LillyClothes_Layer_Belt` layer. Chokers, necklaces, and neckties inherit this base without repeating category, layer, or body-part XML.
- `LillyClothes_ClothingBase` inherits `LillyClothes_EquipmentBase`, covers the full pawn from `FullHead` through the neck, torso, shoulders, arms, hands, waist, legs, and feet, and uses `LillyClothes_Layer_Outer`. Only items that intentionally need narrower coverage should override the inherited body-part groups.
- Concrete wearable items inherit the appropriate apparel, headwear, or accessory base and define their own `defName`, label, texture path, and worn-graphic path. Shared categories, layers, body-part groups, and crafting defaults belong in the abstract bases.
- Actual hairstyles use `HairDef`, not an apparel `ThingDef`. `Defs/Hair/Hair_Base.xml` defines `LillyClothes_HairBase` as a separate abstract `HairDef` base with `styleGender` set to `Any` by default. Each concrete hairstyle Def supplies its `label`, `texPath`, and any required style tags; it can override `styleGender` when needed. Hairstyles are style definitions, not inventory apparel or crafting recipes, so they do not inherit the apparel bases or use the tailoring bench.
- Thirty-nine individual HairDefs and their directional textures are included. Each hairstyle is tinted with the pawn's hair color and can be selected independently of apparel.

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
- Do not apply the apparel-specific 192×192px limit or `_Female` body-type suffix convention to hairstyles. Determine canvas dimensions by comparing with actual Core hair textures and in-game head rendering.

## Icons and file naming

Every item must include an inventory icon and worn graphics. Initial regular apparel supports the Female body variant only. Hats and other head accessories use directional graphics only, with no gender- or body-type-specific variants. See the [apparel art skill](.agents/skills/rimworld-apparel-art/SKILL.md) for naming and XML path rules.

## Cosmetic and image rules

- Do not add movement-speed, armor, insulation, toxic/vacuum resistance, work-speed, carrying-capacity, mood, or other performance bonuses.
- Keep only durability and the item data required for normal game handling by default. Optional shared stat overrides are disabled unless the user explicitly enables them.
- Final apparel PNG canvas dimensions must each be 192 pixels or less.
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

When the side-view body reference is tilted, the clothing must follow the same direction and degree of tilt. Do not straighten the clothing independently. Align shoulder and waist lines, hems, seams, folds, and decorative details to the body's pose. Measure the actual reference pixels instead of guessing a fixed angle.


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
- Headwear (`LillyClothes_Layer_Overhead`, or another mod's `Overhead`) and eyewear (`EyeCover`) layers alone do not hide the body.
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
