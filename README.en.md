# Lilly-Clothes

A modern women's apparel mod for RimWorld 1.7.

## Project goal

The goal is to add modern women's clothing that fits RimWorld pawns naturally. The exact clothing list, item count, garment categories, recipes, materials, and apparel statistics have not been finalized.

## Pawn body and head reference

The reference assets for aligning apparel textures are located in the existing LillyDress repository:

- [Pawn head and body textures](https://github.com/RimWorldLilly/LillyDress/tree/main/Textures/body)

Before creating apparel artwork, inspect the actual PNG filenames, pixel dimensions, transparent bounds, body variants, and direction conventions. Do not guess dimensions or offsets that have not been verified.

These assets are alignment references. Do not copy or modify the reference pawn textures in this repository unless that is explicitly decided.

## Current development status

- Targets RimWorld 1.7.
- The main scope is modern women's apparel.
- XML ThingDefs and image textures are the initial implementation direction. Do not add C# code or a Harmony dependency unless an actual requirement and verified technical reason call for them.
- The clothing list, supported body variants, directional texture layout, and gameplay balance are still under investigation.
- The relationship with the existing [LillyDress](https://github.com/RimWorldLilly/LillyDress) project and the PackageId are not finalized. Decide whether this repository is a successor to the existing mod or a separate mod before assigning an identifier.

## Development documents

- [AI work guide](AI_WORK_GUIDE.md)
- [Apparel art skill](.agents/skills/rimworld-apparel-art/SKILL.md)
- [Development plan](plan.md)
- [RimWorldModBase common development rules](https://github.com/RimWorldLilly/RimWorldModBase/blob/master/README.MD)
