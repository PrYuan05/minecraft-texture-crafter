# 🐄 Mob (entity) texture guide: making mobs look vanilla

This guide covers mob textures under `textures/entity/`: mobs built with GeckoLib or vanilla box-UV models, bosses, variants and emissive layers.
Most block and item rules (SKILL.md Steps 2–4) do not carry over. A mob texture is wrapped around a 3D model, the game shades every face, and one sheet has to be the face, the fur and the feet all at once.
Every number in this guide was measured on 32 vanilla Minecraft 26.3 mob textures; section 2 explains how.

---

## 1. How mob textures differ from blocks and items

| | Blocks | Items | **Mobs** |
| :-- | :-- | :-- | :-- |
| Light | Painted in (top-left bright) | Painted in (top-left bright) | **The game shades by face direction**; the texture only has a faint top-light / bottom-dark |
| Outline | None | 1 px dark outline (sel-out) | **No outline**; the game's shading separates faces |
| Single pixels | No orphan pixels | Use sparingly | **Allowed**: single glints on fur and skin are common (vanilla orphan median ~15 %) |
| Flat areas | Single colour ≤ 50 % | — | **Large same-colour areas are normal**: same-colour neighbours 27–72 %, but the top colour ≤ 35 % |
| Colours | 5–8 per ramp | 4–7 per ramp | **10–40 for the whole sheet** (median ~17), 3–5 per material |
| Seamless | Must tile | No | **Must continue across faces**: markings and fur flow run from one face onto the next |

---

## 2. Vanilla measurements (Minecraft 26.3)

Metric definitions (exactly what `scripts/inspect_mob_texture.py` uses):
- **Colours**: number of distinct colours.
- **Top colour**: share of opaque pixels taken by the most used colour.
- **Same**: share of 4-neighbour pairs with exactly the same colour.
- **Soft**: among differently coloured neighbours, share with a value difference < 0.10.
- **Hard**: among differently coloured neighbours, share with a value difference > 0.25.
- **Orphan**: single pixels whose four neighbours all differ from them.
- **Value**: value range from the 2nd to the 98th percentile.
- **Dark−light sat.**: mean saturation of the darkest 1/7 of chromatic pixels minus that of the lightest 1/7.

| Texture | Size | Colours | Top colour | Same | Soft | Hard | Orphan | Value | Dark−light sat. |
| :-- | :-- | --: | --: | --: | --: | --: | --: | :-- | --: |
| cow_temperate | 64×64 | 28 | 24% | 50% | 53% | 22% | 12% | 0.17~0.75 | +0.16 |
| pig_temperate | 64×64 | 12 | 19% | 53% | 86% | 4% | 9% | 0.40~0.71 | +0.22 |
| wolf | 64×32 | 26 | 23% | 30% | 79% | 5% | 28% | 0.23~0.86 | +0.01 |
| fox | 48×32 | 11 | 27% | 63% | 52% | 22% | 5% | 0.02~0.96 | +0.41 |
| rabbit_brown | 64×64 | 11 | 27% | 52% | 85% | 1% | 8% | 0.23~0.65 | +0.23 |
| horse_chestnut | 64×64 | 37 | 16% | 48% | 90% | 2% | 11% | 0.10~0.78 | +0.33 |
| llama_creamy | 128×64 | 27 | 18% | 47% | 86% | 10% | 15% | 0.15~0.93 | +0.19 |
| armadillo | 64×64 | 17 | 16% | 33% | 70% | 3% | 26% | 0.22~0.62 | +0.12 |
| camel | 128×128 | 19 | 18% | 56% | 84% | 3% | 6% | 0.33~0.79 | +0.09 |
| sniffer | 192×192 | 40 | 29% | 62% | 83% | 1% | 7% | 0.09~0.73 | +0.19 |
| zombie | 64×64 | 37 | 12% | 39% | 85% | 4% | 18% | 0.16~0.63 | −0.28 |
| spider | 64×32 | 13 | 29% | 39% | 89% | 2% | 21% | 0.08~0.34 | +0.12 |
| iron_golem | 128×128 | 46 | 11% | 42% | 65% | 9% | 15% | 0.27~0.86 | +0.19 |
| piglin | 64×64 | 29 | 15% | 45% | 55% | 12% | 16% | 0.12~0.76 | +0.01 |
| slime | 64×32 | 11 | 30% | 44% | 78% | 0% | 22% | 0.14~0.71 | +0.11 |
| warden | 128×128 | 18 | 58% | 66% | 72% | 8% | — | 0.07~0.75 | −0.05 |

**Conclusions (these are the checker's thresholds)**:
- Size is a multiple of 16.
- 8–48 colours.
- Top colour ≤ 35 %, except whole-body dark mobs like the warden.
- Same-colour neighbours 25–75 %.
- Soft steps ≥ 45 %.
- Hard jumps ≤ 25 %. Bold black-and-white markings may go higher (sheep face, bee stripes).
- Orphan pixels ≤ 35 %.
- Value span ≥ 0.25.
- Run against 32 vanilla textures, 27 pass every threshold. The ones that fail — sheep, bee, squid, witch, axolotl — all have deliberate special markings.

**Vanilla you should not imitate**: the creeper (`creeper.png`) has 692 colours and 95 % orphan pixels — an old-era noise texture; modern vanilla mobs are not painted like that.

---

## 3. Canvas and UV: understand how the box unfolds

Vanilla and GeckoLib cube models use **box UV**:
- A box `w` wide, `h` tall and `d` deep unfolds from the UV origin `(u, v)` as below.
- **1 pixel = 1/16 block.** The whole mob must use one pixel density, bosses included. No body part may use double resolution.

```
            u      u+d      u+d+w    u+d+2w
v           ┌──────┬────────┬────────┐
            │      │  Top   │ Bottom │      ← w wide, d tall (the bottom is flipped vertically in game)
v+d         ├──────┼────────┼────────┼────────┐
            │ Right│ Front  │ Left   │ Back   │  ← h tall
            │  d   │  w     │  d     │  w     │
v+d+h       └──────┴────────┴────────┴────────┘
```

- **The front** carries the face: eyes, nose, mouth, horn roots. Most vanilla detail sits in the 8×8 front of the head.
- **Adjacent faces must connect**:
  - The rightmost column of the right side meets the leftmost column of the front.
  - The bottom row of the top meets the top row of the front.
  - Patches, fur flow and stripes stay continuous across the edge (e.g. a cow's white patch runs from the side onto the back).
- **The bottom** is rarely seen: the body's darkest step, flat, with a few specks, is enough.
- Before painting, check which pixels are actually used. Areas no UV maps to stay transparent; do not paint there.
- When unsure, open the model in Blockbench, or use the project's 3D preview tool to see where the UVs land.

---

## 4. Light and shadow: the game shades for you

Minecraft darkens each face by how it faces the light: top brightest, sides next, bottom darkest (steps of roughly 100 % / 80 % / 60 % / 50 %). Therefore:
1. **Do not paint "top-left light, bottom-right shadow" on every face.** Item-style lighting on a mob breaks as soon as it turns around.
2. **Each face gets only a faint top-light / bottom-dark.** Measured vanilla side faces mostly change by ≤ 0.10 from top to bottom (pig head 0.67 → 0.52; wolf and sheep are nearly flat).
3. **Darken bottoms and seams**:
   - Paint a dark band on the bottom 1–2 rows of the legs as hooves or claws (pig, cow, sheep).
   - The bottom row of the body is slightly darker too (the zombie's trousers end at 0.29, 0.25).
   - Add a 1 px contact shadow where neck and limbs meet the body.
4. **Top faces** may be a touch brighter than the sides, like sunlit back fur.
5. **No outlines**: do not draw dark edges around faces. Vanilla only has dark lines where the material actually changes (hoof to leg, shell edge).

---

## 5. Palette

- **3–5 colours per material.** A whole sheet is usually 10–30 colours: fur 4, skin 3, eyes 2–3, horns or hooves 3.
- **Distinct steps, no smooth gradients.** A mob texture "upgrade" comes from shapes and strokes, not more in-between colours.
  - Example from a review: a mob texture with a computed 3D gradient had 106 colours and read as an "AI gradient".
  - Vanilla mobs of the same size use about 17.
- **Shadows more saturated than lights**; vanilla fur and skin shadows are 0.1–0.4 more saturated than the lights:
  - Brown fur shades toward red-brown (fox shadows 352°, lights 26°).
  - Lights move toward yellow and white and lose saturation.
- **Gentler hue shift than blocks**: about 10–20°. Do not push shadows to blue-purple unless the mob is sculk, ice or nocturnal.
- **Undead, insects and machines are exempt from the previous rule**: zombie shadows are the shirt's blue, and bee black stripes are naturally unsaturated.
- **Pure black and pure white** are for pupils and eye glints only. The vanilla chicken's white feathers are an exception; do not copy it.

---

## 6. Strokes by material

| Material | Vanilla reference | Strokes |
| :-- | :-- | :-- |
| Short fur | wolf, fox, cat | Vertical 1×2–1×3 tufts following the fur flow (backward on the back, downward on legs). Tips lighter, roots darker. Single glints are fine |
| Long fur, wool | llama, wool layer | 2×2–3×3 curls, light top edge, dark bottom edge, 1 px dark gaps between curls |
| Patches | cow, panda, horse markings | Irregular 3–8 px blobs with a 1-step edge transition, continuing across face edges |
| Skin | pig, armadillo, piglin | Large flat areas with 1–2 steps of faint mottling. Wrinkles are a horizontal dark line with a 1 px light line beneath (armadillo bands) |
| Shell, scales | armadillo shell, turtle, sniffer | Individual plates: 1 px light top edge, 1 px shadow at the bottom, dark gaps between plates |
| Feathers | chicken, parrot | Overlapping downward 2×3 scale-like feathers, tips toward the tail |
| Slime, jelly | slime, magma cube | Translucent or light outer layer, darker and more saturated core; 1–2 square glints |
| Bone | skeleton | Three steps of pale beige; joints and recesses use the darkest step; never pure white |
| Metal, stone | iron golem, copper golem | Plates and rivets with cracks or vines over them; may have 1–2 more steps of contrast than fur |
| Plants | iron golem vines, sniffer moss | Small green clumps hanging down with gravity |
| Sculk tissue | warden | Large dark body with a web of bright cyan veins and spots; glowing parts go on the emissive layer |

---

## 7. Faces

- **Eyes**:
  - 1×1 or 2×1. Most often one white (or pale) pixel plus one dark pupil, the pupil facing inward or forward.
  - Cute mobs have big pupils and wide-set eyes (rabbit, fox kit).
  - Hostile mobs have small eyes, or dark or glowing ones.
- **Nose, mouth**: pig and cow snouts are separate protruding boxes with their own UVs. The mouth is usually one dark line, or not drawn at all.
- **Faces of 4 px or less** (ears, horn tips, claws) use only 2–3 colours; do not cram in detail.
- When upgrading an existing texture, **leave eyes, mouth and glow colours alone** unless the user asks.

---

## 8. Layers

| Layer | Vanilla examples | Rule |
| :-- | :-- | :-- |
| Outer overlay | `sheep_wool`, `creeper_armor`, `bogged_overlay` | Same UV layout as the base; paint only the outer layer, the rest transparent |
| Glowing eyes, emissive layers | `spider_eyes`, `enderman_eyes`, `warden_bioluminescent_layer`, `breeze_eyes` | Paint only glowing pixels, the rest transparent, aligned with the base. The base still has full colour at the same spot |
| Pulsing layers | `warden_pulsating_spots_1/2`, `warden_heart` | Split into several sheets; code drives their alpha |
| Babies | `*_baby.png` | In 26.3 babies have their own models and textures with different proportions; never just shrink the adult |
| Collars, saddles, armour | `wolf_collar`, `strider_saddle` | Dyeable parts are painted in greyscale and tinted by the game |

---

## 9. Climate variants: vanilla 26.3 pigs, cows and chickens

Measured `*_temperate` / `*_warm` / `*_cold`:

| Texture | Opaque pixels | Mean saturation | Blue − red | Mean value |
| :-- | --: | --: | --: | --: |
| pig temperate / warm / cold | 1274 / 1274 / **1922** | 0.44 / **0.71** / 0.40 | −99 / −124 / −79 | 0.60 / 0.42 / 0.64 |
| cow temperate / warm / cold | 1706 / 1738 / **2568** | 0.29 / **0.59** / 0.64 | −21 / −83 / −111 | 0.34 / 0.36 / 0.45 |
| chicken temperate / warm / cold | 516 / 516 / **684** | 0.12 / **0.62** / 0.23 | −26 / −142 / −7 | 0.81 / 0.63 / 0.42 |

Conclusions:
- **Cold variants add fur to the model**, not just new colours. Cold versions have 30–50 % more opaque pixels — all added fur boxes.
- **Warm variants add saturation.** Their mean saturation is clearly higher; colours are deeper and warmer.
- Cold is **not necessarily bluer**. The vanilla cold cow is actually redder-brown, like a long-haired highland cow. Cold reads through thick fur, pale fur tips and frosty white specks, not by pushing the whole sheet blue.
- Variants share animations with the normal version, so bone and part names must match. New parts go into unused empty space on the texture.

---

## 10. Upgrading an existing texture

1. **Back up and record**: back up the original and note each material's base, light and shadow colours.
2. **Write a mob brief**: like SKILL.md Step 0, but one line per material (fur, skin, shell, horn) with a real-world reference plus a vanilla reference.
3. **One mob at a time**: with climate variants, paint and review all three (normal, warm, cold) together.
4. **What stays fixed**:
   - The transparent silhouette (UVs).
   - Eyes and mouth.
   - Pixels under the emissive layer.
   - Faces of 4 px or less.
5. **Base colours must not drift**: each material's mean colour stays within 10 % of the original.
6. **The upgrade must be visible**: when the user asks for an "upgrade", the mean change must be ≥ 20/255 and ≥ 30 % of pixels must change by ≥ 24/255.
   - Too-cautious edits (mean 4–16/255) feel like "nothing was upgraded".
   - The right way to upgrade is strokes, markings and seam shadows, not gradients.
7. **Review**: run the checker and **always open the comparison sheet**; ideally also a 3D preview or an in-game screenshot. Passing numbers do not mean it looks good.

---

## 11. Common faults in AI / procedurally generated mob textures

| Fault | Looks like | Fix |
| :-- | :-- | :-- |
| Exploding colour count, smooth gradients (> 48 colours) | Plastic, airbrushed, like a shrunken photo | Back down to 3–5 steps per material |
| Top-left light painted on every face | Light and shadow jump around as the mob turns | Keep only a faint top-light / bottom-dark and dark bottom bands |
| Dark outline on every face | Cardboard box, sticker | Remove outlines; keep lines only where the material changes |
| Full-sheet single-pixel noise (orphans > 35 %) | Dirty, like the old creeper texture | Merge into tufts and patches |
| Markings stop at face edges | Looks blocky when the model stands up | Continue them across faces |
| Pure black pupils plus large pure white areas | Glaring | Keep black and white to 1–2 eye pixels |
| Colours changed but not shapes | "Nothing was upgraded" | Add structure: fur flow, plates, wrinkles |

---

## 12. The checker

```powershell
python -I scripts/inspect_mob_texture.py --search frog                          # find vanilla texture paths
python -I scripts/inspect_mob_texture.py --vanilla cow/cow_temperate wolf/wolf   # measure vanilla
python -I scripts/inspect_mob_texture.py <new.png> --ref cow/cow_temperate       # check, with a vanilla reference beside it
python -I scripts/inspect_mob_texture.py <new.png> --compare <original.png> --ref wolf/wolf   # before / after comparison
```

- ⚠️ is a failure (exit 1); ℹ️ is a hint.
- With `--compare` it also checks:
  - The transparent silhouette is identical to the original.
  - Each material's mean colour drifts ≤ 10 %.
  - Mean change and the share of strongly changed pixels.
  - New hard jumps ≤ 3 or 1 %.
- The comparison sheet is written to `build/previews/mob_audit_<name>.png`, 6× zoom on a checkerboard.
