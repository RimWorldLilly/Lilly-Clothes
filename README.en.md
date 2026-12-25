# Lilly-Clothes

A modern women's apparel and visual-customization mod for RimWorld 1.7.

## Project goal

The goal is visual customization of pawns through modern women's clothing, not gameplay power. Apparel uses project-specific wear-layer definitions. Optional shared Stat Base, Factor, and Offset settings are available in Mod Settings, but are disabled by default; clothing grants no additional performance bonuses unless the user explicitly enables those settings.

## Pawn body and head reference

The reference assets for aligning apparel textures are located in the existing LillyDress repository:

- [Pawn head and body textures](https://github.com/RimWorldLilly/LillyDress/tree/main/Textures/body)

Before creating apparel artwork, inspect the actual PNG filenames, pixel dimensions, transparent bounds, body variants, and direction conventions. Do not guess dimensions or offsets that have not been verified.

These assets are alignment references. Do not copy or modify the reference pawn textures in this repository unless that is explicitly decided.

## Current development status

- Targets RimWorld 1.7.
- The main scope is modern women's apparel.
- Item Defs and artwork use XML and textures. Hiding the pawn's base-body render is implemented by the Harmony patch in `Source/Patches/PawnRenderNodeWorkerBodyPatch.cs`. The C# project targets .NET SDK 10 and uses the root `Build.bat` plus GitHub Actions build workflow.
- Each final apparel PNG is limited to 192 pixels wide and 192 pixels high; each directional image must independently meet this limit.
- Regular clothing uses a project-owned ApparelLayerDef. Headwear retains the vanilla `Overhead` layer because RimWorld 1.7 checks that exact layer when deciding whether to append a body-type suffix to worn graphics.
- All wearable items inherit `LillyClothes_EquipmentBase`, then either `LillyClothes_HeadwearBase` or `LillyClothes_ClothingBase`.
- Initial regular apparel supports the Female body variant only. Hats and other head accessories use directional graphics only, without gender- or body-type-specific variants.
- This mod uses PackageId Lilly.Clothes. The existing [LillyDress](https://github.com/RimWorldLilly/LillyDress) mod is being assigned Lilly.Dress.
- The Harajuku, Gothic Black, and Sweet Pink Lolita Dresses the general-clothing Cream Frill Dress, and six dresses and five headdresses copied from LillyDress now have Defs, inventory icons, and directional worn textures. In-game wear testing has not been run yet.
- More general outfits have been added since; on 2026-12-24 nine outfits were added (Burgundy Plaid Bow Cape Coat, Black-White Maid Lolita Dress, Pink Floral Wide-Sleeve Dress, Black Sailor Dress, Pink Floral Tiered Lolita Dress, Burgundy Witch Dress, Pink Fur Cape Coat, Blue Rose Maid Dress, and White-Blue Ribbon Dress) plus two separate headwear items (Burgundy Big Bow and Burgundy Witch Hat). Per-outfit previews are in `docs/previews/`.
- Twelve more outfits were added the same day (Black Lace Cape Lolita Dress, Black-White Cat Maid Dress, Sky-Blue Snow Fur Cape Dress, Cream Fur Bow Cape Coat, Lavender Cat Fur Cape Coat, Classic Maid Long Dress, Black-Pink Military Dress, Burgundy Tweed Fur Cape Dress, Burgundy-White Lolita Dress, White Blouse Plaid Skirt Set, Pink Bear Fur Coat, and Navy-Cream Prince Dress) plus three separate headwear items (Cat-Ear Maid Headdress, Maid Headdress, and Pink Bear-Ear Hood).
- Fourteen more outfits were added next (Sky-Blue Bow Cape Coat, Black-Cream Gothic Lolita Dress, White Lace Blouse Skirt Set, Beige Fur Cape Coat, Pink Fox Maid Dress, Navy Sweater Plaid Skirt Set, Crimson Tiered Dress, Grey Plaid Idol Dress, Black Lace Collar Dress, Grey Fur Cape Coat, Burgundy Rabbit Scarf Coat, Cream Sailor Coat, Black-White Nun Sailor Dress, and Crimson Cloud Cape) plus three separate headwear items (Pink Fox-Ear Headdress, Cat-Ear Beret, and Grey Plaid Beret).
- Six more outfits were added next (Cream Fur-Collar Long Coat, Beige Fur-Collar Long Coat, White Wedding Dress, White-Blue Sheep Dress, Pink Cape Dress, and Black Dragon Qipao Dress) plus two separate headwear items (Silver Tiara and Sheep-Horn Headdress).
- Eleven more outfits were added next (White-Pink Petal Dress, Deep Blue Off-Shoulder Coat Dress, Pink Strawberry Lolita Dress, Lavender Sailor Lolita Dress, Black-Gold Military Cape Dress, Black-White Corset Maid Dress, Sky Stripe Sailor Dress, Sky-Blue Snow Fur Coat Set, Purple Coat Plaid Skirt Set, Blue Butterfly Dress, and White-Pink Chinese Dress) plus three separate headwear items (Strawberry Hat, White Marine Hat, and White Snow Beret).
- The Christmas Plaid Dress and Wine Sailor Dress, which previously had textures only, now have Defs so they can be crafted and worn, and their back textures were redrawn instead of copying the front. The Wine Sailor Dress side texture was also redrawn.
- Seven more outfits were added next (Crimson Velvet Hood Cape Dress, Red Hood Gothic Dress, White-Red Piano Coat Set, Purple Kimono Lolita Dress, Black-White Long Maid Dress, White-Red Cat Sailor Uniform, and Black Butterfly Off-Shoulder Dress) plus one separate headwear item (White Wide-Brim Hat).
- Ten actual hairstyles were added (long straight, long wavy, twin tails, ponytail, hime cut, long curly, side-part long, half-up long, low twin tails, and side ponytail curl). All reach chest length and are HairDef-based, tinted by pawn hair color.
- Twenty-five more outfits were added next (Black-Sky Ribbon Lolita Dress, Navy Cat-Ear Coat Dress, Black-Grey Gothic Long Dress, Navy-Gold Musician Dress, White Hoodie Dress, Pink Jacket Plaid Skirt Uniform, Navy-Purple Floral Kimono, Cream Lace Tiered Dress, White-Black Sailor Dress, White-Navy Cape Dress, Red Cardigan Plaid Skirt Set, White-Purple Idol Uniform, Black-White Nun Dress, White-Red Shrine Dress, Pink Sailor Dress, Sky Sailor Dress, Sky Sailor Uniform, Red-White Strawberry Maid Dress, Pink Cherry Blossom Kimono, Pink Bear Maid Lolita Dress, Purple Maid Long Dress, White-Red-Black Shrine Gothic Dress, Pink Ribbon Coat Dress, White Jacket Beige Cardigan Uniform, and Sky Fur Cape Coat) plus four separate headwear items (Sky Big Bow, Cat-Ear Headband, Pink Sailor Beret, and Pink Bear-Ear Headdress).

## Shared apparel crafting and stat settings

The **Shared apparel crafting and stat settings** window in Mod Settings applies one common configuration to every Lilly-Clothes apparel ThingDef that inherits LillyClothes_EquipmentBase. There are no per-item profiles. Headwear is included because it is also apparel; HairDef hairstyles are excluded.

- **Product count**: Sets how many items one crafting bill produces. The default remains one.
- **Work amount**: Overrides the work amount used by automatically generated apparel recipes.
- **Additional fixed ingredients**: Adds one or more ThingDef materials, such as cloth, leather, or metal, with individual counts. These are separate from Stuff ingredients.
- **Stuff count and categories**: Sets the required Stuff quantity and allowed Stuff categories. When disabled, the existing shared defaults (Fabric, 45 units) remain unchanged.
- **Stat Base**: Sets StatDef values on the apparel ThingDefs themselves.
- **Stat Factor**: Sets a multiplier for the corresponding pawn stat while wearing Lilly-Clothes apparel. Factors from multiple Lilly-Clothes items are multiplied together.
- **Stat Offset**: Sets equippedStatOffsets applied to the pawn while wearing the apparel.

All custom options are disabled by default, preserving the existing recipes and appearance-focused balance. After changing settings, press **Save and Apply** to update Lilly-Clothes apparel Defs and their implied crafting recipes in the current game. Unchecked settings retain the original Def values.

Stat Factor and Stat Offset can change a wearer's pawn stats. They remain disabled unless explicitly enabled by the user.

## Abstract Def hierarchy and actual hairstyles

- `LillyClothes_EquipmentBase` is the common abstract ThingDef derived from `ApparelMakeableBase`. It centralizes Fabric costs, durability, and work amount, and routes automatically generated apparel recipes to `LillyClothes_TailoringBench` through `recipeMaker.recipeUsers`.
- `LillyClothes_HeadwearBase` covers the entire head with `FullHead` and uses the vanilla `Overhead` layer.
- `LillyClothes_ClothingBase` covers the full pawn from `FullHead` through the neck, torso, shoulders, arms, hands, waist, legs, and feet, using `LillyClothes_Layer_Outer`. Only items that intentionally need narrower coverage should override the inherited body-part groups.
- Concrete wearable items inherit one of the apparel category bases and define their own names, icon and worn-graphic paths, materials, and crafting settings.
- Actual hairstyles use `HairDef`, not an apparel `ThingDef`. `Defs/Hair/Hair_Base.xml` defines `LillyClothes_HairBase` as a separate abstract `HairDef` base with `styleGender` set to `Any` by default. Each concrete hairstyle Def supplies its `label`, `texPath`, and any required style tags; it can override `styleGender` when needed. Hairstyles are style definitions, not inventory apparel or crafting recipes, so they do not inherit the apparel bases or use the tailoring bench.
- Only the shared hairstyle base is included at this stage; individual hairstyle Defs and their textures have not yet been added.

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
- Its graphic path is `Things/Building/Production/LillyClothes_TailoringBench`; the texture must be created separately.


## Hide the pawn's base body

Enable **Hide base body when wearing Lilly-Clothes apparel** in Mod Settings to hide only the pawn's default body graphic while at least one regular Lilly-Clothes apparel item is worn.

- Disabled by default to preserve the existing appearance.
- **Apply to apparel from all mods** controls whether apparel from other mods is also checked; when disabled, only Lilly-Clothes apparel is checked.
- Headwear (`Overhead`) and eyewear (`EyeCover`) layers alone do not hide the body.
- Head, hair, hats, apparel, and other render nodes remain visible.
- The base body becomes visible again after all qualifying apparel is removed.
- The setting also applies to pawn portraits.
