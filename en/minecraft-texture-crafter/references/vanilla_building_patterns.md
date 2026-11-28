# Vanilla Building-Material Pattern Spec (`*_bricks`, `*_tiles`, `polished_*`, `smooth_*`, `chiseled_*`)

When a stone is upgraded, **the brick pattern of its brick series is always taken from one vanilla `*_bricks` texture as its skeleton**; `*_tiles`, `polished_*`, `smooth_*` and `chiseled_*`
are also picked from the vanilla blocks in the tables below, **with the stone's real-world reference deciding which one** (Step 0 Material Brief, points 3 and 4).
Once chosen, borrow only the **structure** (course height, brick width, offset, mortar, frame, panel division); repaint the colours, grain and micro-texture with this skill's two-tier palette — it is not a recolour-and-copy.

The data was measured from the vanilla 26.x (26.3) client JAR (mortar row = a row that is almost entirely dark; joint = the x coordinate of the vertical dark seams within each course).

**Generate the comparison sheet locally yourself** (this skill ships no Mojang textures): the checking script can read vanilla textures straight from your own, legally obtained client JAR and render tiled previews.
You can list several textures at once, one row each (zoomed view, grayscale, pixel clusters, 3×3 / 4×4 tiling); the output goes to `build/previews/`, or wherever `--output` says:
```powershell
python -I scripts/inspect_vanilla_texture.py block/stone_bricks.png block/deepslate_bricks.png block/tuff_bricks.png block/quartz_bricks.png block/nether_bricks.png block/prismarine_bricks.png --kind bricks --output build/previews/vanilla_bricks.png
python -I scripts/inspect_vanilla_texture.py block/<name>.png --kind bricks          # re-measure a single texture (course height, mortar rows)
python -I scripts/inspect_vanilla_texture.py --search _tiles                         # list which vanilla textures of a kind exist
```
(If no JAR is found, add `--jar <path>` or set `MC_CLIENT_JAR`. The generated previews contain Mojang's textures; they are for local reference only — do not commit or distribute them.)

---

## 1. `*_bricks`: the 14 basic brick patterns

| Vanilla block | Courses × height | Brick width / offset | Mortar | Appearance | Suitable real-world stone |
| :-- | :-- | :-- | :-- | :-- | :-- |
| `stone_bricks` | 2 courses × 8 px (6 brick + 2 seam) | Top course one 16 px brick, bottom course offset 8 px | 2 rows at the bottom (dark seam + shadow) | Large ashlar blocks, lit top-left edges | Ashlar masonry of ordinary grey rock, granite, limestone |
| `deepslate_bricks` | 2 courses × 8 px | Same as above (16 px, offset 8) | 2 rows at the bottom | Large blocks with fine layering on the surface | Slate, basalt, dark dense rock |
| `polished_blackstone_bricks` | 2 courses × 8 px | Same as above | 2 rows at the bottom | Large blocks, finely speckled surface | Basalt, black igneous rock |
| `cinnabar_bricks` | 2 courses × 8 px | Same as above | 2 rows at the bottom | Large blocks, many colour blotches (13–15 colours) | Mineral-bearing rock with obvious blotches (red-veined stone, mineralised rock) |
| `sulfur_bricks` | 2 courses × 8 px | Same as above | 2 rows on the bottom course, 1 row on the top course | Large blocks, light-coloured, soft | Pale tuff, sulphur deposits |
| `tuff_bricks` | 2 courses × 8 px (1 seam + 2 shadow) | 16 px, offset 8, joints 2 px wide | 1 px + bevel shadow | Thick bricks with bevelled chamfers | Tuff, volcanic ash rock, soft sedimentary rock |
| `quartz_bricks` | 2 courses × 8 px (7 + 1) | Top course 16 px, bottom course two 8 px bricks offset 4 | 1 px, very faint | White, flat, almost no texture | Marble, quartzite |
| `end_stone_bricks` | 2 courses × 8 px (7 + 1) | 8 px bricks, offset 4 | 1 px, dark | Light-coloured with small pits on the surface | Porous light rock (chalk, pumice, siltstone) |
| `mud_bricks` | 2 courses × 8 px (7 + 1) | 8 px bricks, offset 4 | 1 px, light-coloured mortar | Soft earthy colour, mortar lighter than the bricks | Mudstone, clay, banded mudstone |
| `nether_bricks` | 4 courses × 4 px (3 + 1) | 8 px bricks, each course offset 4 | 1 px, darkest | Small, dense dark bricks | Fine-grained dark rock, sintered rock |
| `red_nether_bricks` | 4 courses × 4 px | Same as above | 1 px | Same as above, dark red | Iron-rich red fine-grained rock |
| `bricks` (red bricks) | 4 courses × 4 px (3 + 1) | About 6 px short bricks, each course offset 3 | 1 px, **light-coloured mortar** | Fired clay bricks | Only for "fired clay" types (red soil, clay) |
| `resin_bricks` | 4 courses × 4 px | 8 px bricks, offset 4, a light streak on each | 1 px | Each brick carries a highlight, like glaze | Glossy materials (resin, glassy volcanic rock) |
| `prismarine_bricks` | 1 block × 16 px | One block filling the face, with a geometric pattern inside | 1 px at the right and bottom | A single large stone with symmetric carving in the middle | Marine stone with a strong crystalline feel (schist, chlorite) |

**Grouped into 5 brick skeletons** (choose the skeleton first, then look at the details):

| Skeleton | Representatives | Use for |
| :-- | :-- | :-- |
| A. Large ashlar (2 courses, 16 px long bricks offset 8) | stone / deepslate / polished_blackstone / cinnabar / sulfur | Hard, dense rock that can be cut into large blocks |
| B. Bevelled thick bricks (2 courses, chamfer shadows) | tuff | Soft, easily weathered volcanic and sedimentary rock |
| C. Medium bricks (2 courses, 8 px bricks offset 4) | quartz / end_stone / mud | Light-coloured, fine or clay-like rock |
| D. Small dense bricks (4 courses, 8 px bricks offset 4) | nether / red_nether / resin | Fine-grained dark rock, places that need a dense texture |
| E. Single carved stone (1 block) | prismarine | Stone with crystalline texture that should look decorative |

Derivatives: `cracked_*_bricks` = the same brick texture with cracks and chipped corners (vanilla cracked_stone / deepslate / nether / polished_blackstone);
`mossy_*_bricks` = the same brick texture with moss growing in the mortar and along the lower edges (vanilla mossy_stone_bricks).

---

## 2. `*_tiles`: tiles

| Vanilla block | Structure | Appearance | Suitable real-world stone |
| :-- | :-- | :-- | :-- |
| `deepslate_tiles` | 4 courses × about 4 px, each tile 4–8 px wide, irregular joints | Like a stack of thin stone slabs (slate tiles) | Rock that splits into thin sheets, such as **slate, shale, schist** |
| `cracked_deepslate_tiles` | Same as above, with cracks | — | Same as above |

In vanilla only deepslate has tiles, so **`*_tiles` are recommended only for stones that split into thin sheets**; for stones that do not split (e.g. basalt), 4 px cells turn into a dense mesh — if you make tiles anyway, use 2×2 large 8 px floor tiles instead.

---

## 3. `polished_*`: polished

| Vanilla block | Structure | Appearance | Suitable real-world stone |
| :-- | :-- | :-- | :-- |
| `polished_andesite` | One slab filling the face, 1 px bevelled frame | Fine grey speckles | Grey medium-grained igneous rock (andesite, diorite) |
| `polished_granite` | One slab filling the face, frame | Pink base + black and white mineral speckles | Rock with mineral grains, such as **granite, rhyolite** |
| `polished_diorite` | One slab filling the face, frame | White base + large grey blotches | **Marble**, white rock |
| `polished_tuff` | One slab filling the face, frame | Grey-green, soft | Tuff, soft sedimentary rock |
| `polished_cinnabar` | One slab filling the face, 2 rows of shadow at the bottom | Many colour blotches | Mineralised rock, red-veined stone |
| `polished_sulfur` | One slab filling the face, frame | Bright yellow, soft | Pale tuff |
| `polished_deepslate` | No frame, long thin horizontal laminae, one horizontal seam | Like polished layered rock | **Slate, shale, layered rock** |
| `polished_blackstone` | No frame, fine speckles across the whole face | Black, fine and dense | **Basalt**, black igneous rock |
| `polished_basalt` (side / top) | Pillar: vertical grain on the side, concentric square frames on the top | Columnar | **Basalt columns**, columnar jointing |

Two skeletons: **a single framed slab** (andesite, granite, diorite, tuff, sulfur, cinnabar) and **a frameless all-over texture** (deepslate, blackstone).
Rocks with obvious mineral grains use the framed style; layered or very fine-grained rocks use the frameless style.

---

## 4. `smooth_*` and `cut_*`: smooth, cut

| Vanilla block | Structure | Appearance | Suitable real-world stone |
| :-- | :-- | :-- | :-- |
| `smooth_stone` | One slab filling the face, 1 px frame (dark top row) | Almost no texture | The sawn face of ordinary rock |
| `smooth_stone_slab_side` | Two slabs, top and bottom, each with a frame | Slab side | Goes with smooth_stone |
| `smooth_basalt` | **No frame**, soft diagonal mottling | Dark, diagonal grain | **Basalt**, dark igneous rock |
| `cut_sandstone` / `cut_red_sandstone` | Frame + a cut line 2 px from the top | Cut sandstone blocks | Sandstone, siltstone |

---

## 5. `chiseled_*`: chiseled (the central emblem is always replaced with the biome mob's head)

| Vanilla block | Frame and division | Suitable real-world stone |
| :-- | :-- | :-- |
| `chiseled_stone_bricks` | Concentric square frames | Ashlar types (skeleton A) |
| `chiseled_deepslate` | Horizontal bands at top and bottom + central emblem | Slate, basalt |
| `chiseled_polished_blackstone` | Frame + central relief face (piglin) | Black igneous rock |
| `chiseled_nether_bricks` | Small-brick background + central relief face | Small dense brick types (skeleton D) |
| `chiseled_tuff` / `chiseled_tuff_bricks` | Horizontal bands + meander (Greek key) | Tuff, soft rock |
| `chiseled_resin_bricks` | Small-brick background + relief face | Glossy materials |
| `chiseled_cinnabar` / `chiseled_sulfur` | Frame + rune pattern | Mineralised rock, pale tuff |
| `chiseled_sandstone` / `chiseled_red_sandstone` | Bands at top and bottom + central face (creeper / wither) | Sandstone |

---

## 6. Selection process

1. **Step 0**: write down the stone's real-world reference (e.g. a black volcanic rock = basalt).
2. **Bricks**: by the rock's hardness and use, choose a skeleton and one vanilla `*_bricks` texture from section 1.
3. **Tiles / polished / smooth**: use the "suitable real-world stone" column of sections 2–4 to decide **whether to make each form and which style to use**; if the stone would not be worked that way in reality, do not make it.
4. **Chiseled**: pick the frame and division from section 5, with the biome mob's head in the centre.
5. **Derivatives**: every block gets a slab, stairs and wall (except pillars and chiseled); cracked / mossy variants reuse the same brick texture.
6. Borrow only the structure; repaint the ramp and micro-texture according to SKILL.md Step 2; when finished, run the `--kind bricks` / `chiseled` / `block` checks.

## 7. Mapping your own stones onto these skeletons

First write down the **real-world reference** of every custom stone, then decide column by column using the "deciding question" below; collect the results in a mapping table (block → the vanilla skeleton adopted for each form) and have the user confirm it before you start.

| Column | Deciding question | Common mapping |
| :-- | :-- | :-- |
| `*_bricks` skeleton | Is the stone hard enough to cut into large ashlar blocks? Soft and easily weathered? Light-coloured and fine? Fine-grained and dark? Strongly crystalline? | Hard and dense → A; soft volcanic / sedimentary → B; light, fine or clay-like → C; fine-grained dark → D; strongly crystalline, meant to be decorative → E |
| `*_tiles` | Does it split into thin sheets in reality? | Slate, shale, schist → `deepslate_tiles` style; does not split → skip it, or use 2×2 large 8 px floor tiles |
| `polished_*` | Obvious mineral grains, or layered / very fine-grained? | Grains → framed style (`polished_granite` / `polished_diorite` / `polished_andesite` / `polished_tuff`); layered or very fine-grained → frameless style (`polished_deepslate` / `polished_blackstone`) |
| `smooth_*` / `cut_*` | Would it be sawn into flat faces in reality? | Ordinary rock → `smooth_stone` style; dark igneous rock → `smooth_basalt` style; sandstone, siltstone → `cut_sandstone` style |
| `chiseled_*` frame | Which brick skeleton did you pick? | Skeleton A → `chiseled_stone_bricks` / `chiseled_deepslate`; skeleton B → `chiseled_tuff_bricks`; skeleton D → `chiseled_nether_bricks`; sandstone types → `chiseled_sandstone`; the centre is always replaced with the biome mob's head |

Examples (generic):

| Block (real-world reference) | `*_bricks` skeleton | `*_tiles` | `polished_*` | `smooth_*` | `chiseled_*` frame |
| :-- | :-- | :-- | :-- | :-- | :-- |
| Black volcanic rock (basalt) | `deepslate_bricks` or `polished_blackstone_bricks` (A) | Not recommended (does not split) | `polished_blackstone` (frameless fine speckle) | `smooth_basalt` (frameless diagonal grain) | `chiseled_polished_blackstone` |
| Dark slate | `deepslate_bricks` (A) | **`deepslate_tiles` (slate tiles)** | `polished_deepslate` (frameless laminae) | `smooth_stone` | `chiseled_deepslate` |
| White marble | `quartz_bricks` (C) | — | `polished_diorite` (framed) | `smooth_stone` | `chiseled_stone_bricks` |
| Pink rhyolite | `cinnabar_bricks` (A) | — | `polished_granite` | — | `chiseled_cinnabar` |
| Tuff, soft sandstone | `tuff_bricks` (B) | — | `polished_tuff` | `cut_sandstone` style | `chiseled_tuff_bricks` |
| Siltstone | `end_stone_bricks` (C) | — | `polished_tuff` | `cut_sandstone` style | `chiseled_tuff_bricks` |
| Banded mudstone | `mud_bricks` (C) | — | — | — | `chiseled_tuff` |
| Chlorite schist | `prismarine_bricks` (E) or `deepslate_bricks` | `deepslate_tiles` (schist splits) | `polished_deepslate` | — | `chiseled_deepslate` |

> This table gives suggested values; before building, still adjust it to the reference stones the user has confirmed.
