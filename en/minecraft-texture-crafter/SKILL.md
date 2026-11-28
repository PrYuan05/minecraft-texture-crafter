---
name: minecraft-texture-crafter
description: "Hands-on skill for painting Minecraft vanilla-style (Jappa style) textures with pixel-art colour theory. Use whenever you paint, rework, adjust or review any texture for a Minecraft mod or resource pack: items, weapons and tools (e.g. a custom hammer based on the vanilla mace.png), blocks, ores, wood or entities. Combines: (0) a pre-painting Material Brief with real-world / vanilla references, (1) extracting vanilla textures from the client JAR (Fabric Loom cache or official launcher), (2) Watt hue shifting, (3) Plantkillable silhouettes, selective outlining (sel-out) and pixel clusters, (4) the ArtsByKev / MoreByKev 3x3 seamless tiling workflow, (5) Cotufa + Jappa numeric palette and vanilla geometry / topology rules (high-contrast item ramps vs. two-tier block palettes, anti AI flat-fill, 45-degree axis, 12-14 px centring, planks / bricks / chiseled / sandstone / ore topology, torus-seamless tiling), plus 18 automated checks (--kind per material type)."
---

# 🎨 Minecraft Texture Painting & Vanilla Reference Skill (`minecraft-texture-crafter`)

This skill is the governing standard for making **Minecraft vanilla-style (1.14+ Jappa style)** item and block textures. Every texture must balance **real-world material logic**, a **vanilla structural reference (vanilla archive reference)** and **pixel colour theory (hue shifting & value contrast)** at the same time.

> [!IMPORTANT]
> For the full theory and the Blockbench seamless-tiling techniques, consult the handbook in this folder at any time:
> [`references/texture_art_handbook.md`](references/texture_art_handbook.md)

> [!NOTE]
> All script commands in this document are relative to the **skill folder** (`python -I scripts/inspect_vanilla_texture.py ...`).
> When the skill is installed in a project at `.claude/skills/minecraft-texture-crafter/`, the full path is
> `.claude/skills/minecraft-texture-crafter/scripts/inspect_vanilla_texture.py` (for Antigravity, `.agent/skills/...`).
> The check thresholds were calibrated on vanilla 26.x (26.2/26.3) textures; the script works with any recent version's client JAR.

---

## Step 0: Mandatory pre-painting setup — the Material Brief (real-world / vanilla double reference card)

**Before you write any pixel-generation code or touch a canvas, you must explicitly answer the following 5 questions and output them to the user (or in your notes) as a Material Brief.** Never apply filters or paint blindly without having worked out what the material is and what it looks like in the real world:

### 📋 Material Brief: the five mandatory questions
1. **What is this block / item? (Identity & Lore Role)**
   - **Role and purpose**: is it natural strata rock, corrupted organic tissue, a processed building material (bricks / polished / planks), or a weapon / staff / trinket of a particular tier?
   - **Environment and mood**: which biome or depth does it belong to (e.g. weathered surface sandstone, a sculk abyss layer, a dark forest, a charoite vein)? This determines its **ambient light temperature** and its **shared dark**.
2. **What physical and visual properties does it have? (Physical & Surface Properties)**
   - **Hardness and grain direction**: is it hard and dense, thinly foliated, soft and porous, viscous and organic, or interwoven fibres?
   - **Specular behaviour and value strategy (Specular & Contrast Strategy)**:
     - **Highly reflective / metal / crystal** (e.g. charoite, metal ingots, the metal core of a hammer) $\rightarrow$ **very high value contrast**, highlights pushed almost to the brightest step, lights and darks right next to each other, plus diagonal specular streaks.
     - **Matte / rough rock / weathered sedimentary rock** (e.g. limestone, shale, sandstone) $\rightarrow$ **soft and narrow contrast**, concentrated in the midtones, no harsh single-pixel highlights; show relief with **pixel clusters** of 2–6 pixels.
     - **Organic / keratin / wood / cloth** (e.g. bone spikes, fungi, bark, leather) $\rightarrow$ **warm, gentle gradations**; show texture with elongated or fibrous pixel groups.
     - **Emissive / energy core** (e.g. soul fire, a cyan sculk crystal core) $\rightarrow$ follow the complementary / warm-cool rule of **80% low-saturation base + 20% high-saturation focal point**.
3. **Which real-world material can it reference? (Real-World Analogues)**
   - You must name **1–2 real-world minerals, rocks, organic tissues or artefacts** as the basis for the texture structure:
     - *Example 1 (`charoite`)*: reference real Siberian **charoite** — swirling, interwoven violet with a silky lustre, veined with dark purple-black aegirine; definitely not just amethyst (straight crystal columns) with a different colour.
     - *Example 2 (`shale` / `schist`)*: reference real **sedimentary shale and mica schist** — thin horizontal or slightly tilted bedding / foliation; pixel clusters must be flat, elongated and stacked in layers, not round like cobblestone.
     - *Example 3 (a custom bone-spike hammer based on the vanilla `mace.png`)*: reference a real **medieval flanged warhammer** combined with **deep-sea chitin exoskeleton / whalebone** — a heavy dark-teal metal head and energy core in the centre, with flanges on both sides made of curved, pointed, matte calcareous fossil-exoskeleton spikes.
4. **Which vanilla texture is its structural anchor? (Vanilla Structural Anchor)**
   - Explicitly list 1–2 reference textures extracted from the vanilla client JAR (e.g. `item/mace.png`, `block/deepslate.png`, `block/cobblestone.png`), state **which proportions / density you are borrowing**, and **how you will reshape the structure according to the real-world properties above** (never change only the colour without changing the structure!).

5. **What are you imitating? (Style Target: source work / style goal)**
   - **Say first "what it should look like"**: is the texture meant to look like vanilla Minecraft itself, or is it something from **another work** (e.g. Slime Rancher 2, an anime, another mod, the user's concept art) translated into Minecraft style? The priorities differ:
     - **Pure vanilla style**: follow every rule in this skill.
     - **Subject from another work**: **"a fan of the original recognises it at a glance" outranks every numeric rule.** Minecraft rules only govern *pixel technique* (16×16, selective outline, top-left light, few colours, pixel clusters); **shapes, signature features and colours belong to the source work.**
   - **A source reference is mandatory**: at least one screenshot or official artwork of the source per item / block / mob (ask the user, or take it from the official wiki), shown in the comparison sheet as the **primary reference**; vanilla textures are only technique references. **No source reference, no painting** — ask the user first.
   - **List 3+ identity traits**: things that must still read at 1x, e.g. "slime: big black eyes + highlight + smile, candy colours, jelly gloss", "vacpack: wide nozzle + tank on the back + chunky body". Tick them off one by one when done.
   - **Source palette**: sample main / light / dark colours straight from the source reference; you may only add in-between steps for the pixel ramp — **never darken, cool down or desaturate the signature colours as a whole** (a pink slime must not turn maroon).
   - **Never use the previous batch of AI-made textures as the style reference**: compare every texture with the source again, or the style drifts further with each batch (the telephone-game effect).

---

## Step 1: Locate and extract the vanilla texture archive (Vanilla Archive Extraction)

Vanilla textures and models live inside the Minecraft **client JAR** (a standard ZIP file). Use game files **you have obtained legally yourself**; this skill ships no Minecraft assets.

1. **Explicit JAR (highest priority)**: `--jar <path>`, then the `MC_CLIENT_JAR` environment variable.
2. **Auto-detect (when nothing is specified, the newest version found wins)**:
   - **Project Fabric Loom cache**: `.gradle/loom-cache/minecraftMaven/net/minecraft/minecraft-clientOnly-*/<version>/minecraft-clientOnly-*-<version>.jar` (or `minecraft-merged-*`)
   - **Global Fabric Loom cache**: `~/.gradle/caches/fabric-loom/<version>/minecraft-client-only.jar` (or `minecraft-client.jar`)
   - **Official launcher**: `.minecraft/versions/<version>/<version>.jar` (Windows `%APPDATA%\.minecraft`, macOS `~/Library/Application Support/minecraft`, Linux `~/.minecraft`)
3. **Texture paths inside the JAR**: `assets/minecraft/textures/item/<name>.png`, `assets/minecraft/textures/block/<name>.png`, `assets/minecraft/textures/entity/<name>.png`
4. **Project reference archives**: if the project root contains delivery-candidate or reference resource-pack `.zip` files, treat them as the user's data; do not delete or overwrite them.

### 🔍 Quickly inspect vanilla textures and palettes with the bundled script
Before painting, run the inspection / checking script that ships with this skill (remember the `-I` flag):
```powershell
python -I scripts/inspect_vanilla_texture.py --search ingot          # find vanilla textures
python -I scripts/inspect_vanilla_texture.py item/mace.png --kind handheld
python -I scripts/inspect_vanilla_texture.py --jar path/to/client.jar block/stone_bricks.png --kind bricks
```
The script extracts the texture from the vanilla `.jar`, prints an HSV palette table and an ASCII value map, and writes a zoomed audit sheet to `build/previews/` (under the Gradle project root; outside a project, under the current directory).
**Run it on a vanilla texture of the same kind first**, and note its colour count, ΔV and amount of hue shift as the targets for your new texture.

---

## Step 2: Build the pixel palette — Watt's colour theory and hue shifting

### 2.1 Golden rule: value defines structure, hue defines mood
- **Grayscale test**: after converting the texture to grayscale you must still clearly read its form, edges and surface relief.
- **No pure black or pure white**: never use `#000000` (pure black) or `#FFFFFF` (pure white) in the palette.
- **Control the number of colours, and the two-tier block palette (count each material ramp separately)**:
  - **Items**: one ramp per material, **4–7 colours** (items need high contrast at 16×16 to show lit surfaces and the outline silhouette). Composite items (wooden handle + metal blade) get one ramp per material.
  - **Blocks (the key anti-flat-fill rule)**: **5–8 colours** per material, and you must use a **two-tier palette**:
    1. **Structural ramp (4–5 colours, $\Delta V \approx 8\% \sim 14\%$ between anchors)**: handles cracks, grooves, bevelled cut faces and lit rims; for matte rock / sandstone / wood keep the total value span at $\Delta\text{Lum} \approx 0.18 \sim 0.38$ (pure fine-sand top faces $0.10 \sim 0.20$), and **never** push it above $0.45$ metal-level extreme contrast.
    2. **Micro-grain and cushioning sub-tones (1–3 colours, close neighbours inserted around the base colour at $\Delta V \approx 2.5\% \sim 6\%$ / $\Delta\text{Lum} \approx 0.03 \sim 0.07$)**: used to weave the grain of the base material and to cushion deep cracks against lit faces. **Do not delete all the near-identical sub-tones just to hit "only 4–5 colours with every step $\ge 10\%$", or the midtones collapse into a single flat plastic slab!**
  - **No unstructured airbrush gradients**: every pixel is a colour explicitly defined in the palette; it is only past 9–10 colours of unstructured transition that a texture turns into a blurry photo (banding).

### 2.2 Hue-shifting formulas (no straight ramps of just adding white or black)
Shifts are always measured **relative to the base colour**, not by dragging colours to some absolute hue:
- **🌞 Lights (toward warm)**: rotate hue toward yellow / orange by **$\Delta H \approx +10^\circ \sim +20^\circ$**, **raise value ($\uparrow B$)**, and **lower saturation slightly ($\downarrow S$)** to mimic strong light washing the colour out.
  $$\text{Highlight} = H_{\text{Base}} + (10^\circ \sim 20^\circ)_{\to \text{yellow}} \;+\; S\downarrow \;+\; B\uparrow$$
- **🌑 Shadows (toward cool)**: rotate hue toward blue / purple (red materials may go toward deep crimson-purple) by **$\Delta H \approx 15^\circ \sim 30^\circ$** and **lower value ($\downarrow B$)**; **adjust saturation according to how reflective the material is**:
  - Metals, gems, crystals (highly reflective): shadow $S\uparrow$, so the darks stay vivid.
  - Matte rock, dirt, sandstone: shadow $S$ flat or slightly up, to avoid muddiness.
  - Organics, wood, cloth: shadow $S$ slightly up, leaning to warm red-brown or purple-brown.
  $$\text{Shadow} = H_{\text{Base}} + (15^\circ \sim 30^\circ)_{\to \text{blue-purple / crimson}} \;+\; S_{\text{by reflectivity}} \;+\; B\downarrow$$
- **Low-saturation (grey) materials** (stone, iron): the hue itself is barely visible, so use a faint bias instead: "a little warm grey in the lights, a little cool grey in the shadows".

| Ramp step | Hue ($H$) trend | Saturation ($S$) trend | Value ($V$) trend | Practical rule |
| :--- | :--- | :--- | :--- | :--- |
| **Specular** | Base $+15^\circ \sim +20^\circ$ (toward yellow / warm white) | Low ($25\% \sim 40\%$) | Very high ($85\% \sim 95\%$) | Glint; never use `#FFFFFF` |
| **Light** | Base $+10^\circ$ (toward warm) | Medium-low ($45\% \sim 55\%$) | High ($70\% \sim 80\%$) | Main colour of the top-left lit surface |
| **Base / Mid** | The material's standard hue | Medium ($50\% \sim 65\%$) | Medium ($50\% \sim 65\%$) | Reference point that defines the object's colour |
| **Shadow** | Base shifted $15^\circ$ toward cool (cyan / blue / purple) | By reflectivity (up for metal and gems, flat for rock) | Low ($30\% \sim 45\%$) | Bottom-right unlit side, with a cool ambient feel |
| **Darkest / Outline** | Base shifted $25^\circ \sim 30^\circ$ toward cool (deep blue / deep purple-brown) | High ($75\% \sim 85\%$) | Very low ($15\% \sim 25\%$) | Outlines and deep cracks; never use `#000000` |

#### 🌑 Dedicated branch for dark and black materials (mandatory when mean luminance $\overline{\text{Lum}} \le 0.25$ or mean $V \le 32\%$; see handbook chapter 9)
- **Pick one of four hue trajectories (lights are not forced toward $55^\circ$ yellow)**:
  1. **Neutral lights $\to$ cool abyss** (e.g. `deepslate`, `basalt`, dark slate-like stones): lights and midtones stay $S \le 6\%$ pure grey, shadows turn blue-purple ($H \approx 190^\circ \sim 285^\circ, S\uparrow$).
  2. **Cool reflected lights $\to$ warm brown midtones $\to$ deep crimson-purple cracks** (e.g. `blackstone`, `netherite`, black basalt-like stones): lights are cool violet-blue greys ($215^\circ \sim 315^\circ$), midtones turn warm brown, deep cracks converge to dark red-purple ($310^\circ \sim 360^\circ$ or $0^\circ \sim 45^\circ$).
  3. **Constant medium-high saturation darks** (e.g. `nether_bricks`, `dark_oak`): at very low value ($\overline{\text{Lum}} \le 0.20$) keep $S \approx 40\% \sim 80\%$ throughout to preserve the local colour.
  4. **Abyss base + fluorescent highlights** (e.g. `sculk`): darks cover $>80\%$, lights shift toward cyan-green and $S$ rises inversely to $85\% \sim 96\%$.
- **Dark value span and area ratio**: a reasonable total span for dark blocks is $\Delta\text{Lum} \approx 0.11 \sim 0.29$; dark items may use adjacent steps of $\Delta V \ge 3.5\%$ (at most 3 micro-transitions). For very dark materials the darkest 2–3 steps must cover $65\% \sim 85\%$ of the canvas, and the brightest highlight step stays within $\le 10\%$ of the area.
- **Absolute chroma in the very darks**: when $V < 15\%$, ignore the spurious HSV $S=100\%$ spikes caused by integer RGB steps and use absolute chroma $C = \frac{\max-\min}{255} < 8\%$ to classify the colour as a low-chroma transition.

### 2.3 Shared dark and colour hierarchy
- **Shared dark**: the darkest tones of a multi-material item (e.g. "metal shaft + sculk hammer head + bone-spike flanges") should converge on a similar deep-sea blue or deep purple-brown, which unifies the piece.
- **80 / 20 complementary focus rule**: when magic or core items use complementary colours, keep **80% low-saturation base + 20% high-saturation glowing focal point**.

### 2.4 Numeric palette rules (Cotufa standard + Jappa two-tier block calibration; checks [10]–[14] and [18] of the script verify these automatically)
1. **Desaturated midtone bridge**: put a **desaturated transition colour** between the shadows and the lights, or a low-saturation complement (e.g. a grey-green midtone inside a red ramp), so the colour has depth without being garish. Do not let saturation rise in a straight line along the whole ramp.
2. **Saturation cap**: **never use $S = 100\%$** for any colour; even vivid materials should stay at $S \le 90\%$. Glowing focal points are the exception, but keep them small (see the 80 / 20 rule).
3. **Adjacent value contrast (items are single-tier, blocks are two-tier)**:
   - **Items**: adjacent steps differ by **$\Delta B \ge 8\% \sim 15\%$** all the way, so the 16×16 inventory icon keeps a crisp silhouette.
   - **Blocks**: the **structural ramp** (cracks, grooves, bevels, lit rims) uses adjacent steps of **$\Delta B \approx 8\% \sim 14\%$**; but you **must keep 1–3 micro-grain / cushioning sub-tones at $\Delta B \approx 2.5\% \sim 6\%$ ($\Delta\text{Lum} \approx 0.03 \sim 0.07$)** (see handbook chapter 8). If every pair of block colours is pushed $\ge 10\%$ apart, the midtones are left with a single flat colour, producing a severe "flat plastic" look and hard-cut colour blocks!
4. **Cluster-based shading and anti-flatness cap**: shade with **pixel clusters of 2–6 px**; no single-pixel noise, no checkerboard dithering; the most common single colour of a block must not exceed **50%** of the pixels (natural rock / clastic rock should stay $\le 40\%$), and there must be no large monochrome dead zones without micro-texture.
5. **Vanilla does not always comply**: when calibrating against vanilla, vanilla dirt, planks and the apple have almost no hue shift, and the iron ingot has no margin. These rules are **stricter than vanilla** and are the standard for newly painted textures; when reworking existing textures, "no worse than vanilla" is the floor.

---

## Step 3: Choose a technique by material type

### Technique A: Items and special weapons — "mace-style vanilla skeleton analysis + real-world feature reshaping"
Applies to: all custom weapons, tools, staffs, amulets and core items (e.g. a custom hammer based on `item/mace.png`).

1. **Extract the vanilla skeleton**:
   - Extract a vanilla item of the same kind from the JAR (e.g. `item/mace.png` for hammers, `item/netherite_sword.png` for swords) and study its **diagonal handle axis** (from bottom-left `(0,15)` to top-right), **centre-of-mass proportions** and **handle thickness**.
2. **Silhouette first, then reshape from the real-world reference**:
   - Reshape the outline according to the real-world reference from Step 0 so that, shrunk to $1\times$ inventory size, it is instantly distinguishable from the vanilla item (e.g. a bone-spike hammer adds outward-flaring **fossil bone spikes `#D8E0A8` – `#8A9668`** at the top-left and bottom-right of the head, with a **cyan energy core** set in the centre).
   - **Eliminate jaggies**: make sure diagonal and curved outlines step in a smooth, regular rhythm (e.g. `1 -> 1 -> 2 -> 2 -> 3`); never allow abrupt `1 -> 3 -> 1` jumps.
3. **Top-left light source and per-material shading**:
   - Top-left edges are lit, bottom-right edges are in shadow.
   - Metal and crystal areas use **high contrast + diagonal specular streaks**; bone, wooden handles and leather use **soft transitions**.
4. **Selective outlining (sel-out) and corner softening**:
   - **Never use a dead-black outline!** The outline must be the darkest (cool-shifted) step of that part's material, **1 px wide**.
   - **The outline follows the light**: the outline on the top-left lit side is **one step brighter** than on the bottom-right shadow side; the darkest outline sits at the bottom right.
   - **Corner softening**: at spike tips, blade points or corners, remove the very tip outline pixel or soften it with the second-darkest colour, to avoid a stiff sticker look.
5. **Material-specific highlights**: do not just paint a rim of light around every material.
   - **Gems / crystals**: paint facets inside — a small lit plane at the top left plus a reflected glint on the opposite diagonal (refraction), keeping the saturated local colour in the middle.
   - **Metal**: paint an **elongated anisotropic sheen** along the object's long axis, a highlight strip 1 px wide and 3–5 px long, parallel to the blade or the long edge of the ingot.
   - **Wooden handles, leather, cloth**: 1×2 – 1×3 px dark streaks along the fibre direction, with soft, non-glaring highlights.

#### A-2 Vanilla item geometry and silhouette rules (16×16 Jappa standard, checks [15]–[17])
1. **45° diagonal axis (handheld tools and weapons, `item/handheld`)**:
   - Handle and blade run strictly along the main diagonal **$y = 15 - x$**, from bottom-left $(0,15)$ to top-right $(15,0)$.
   - Diagonals are always **1:1 steps** (one pixel up for every pixel right); the main axis and blade edges **must not use 2:1 or irregular steps**.
   - **Crossguards and pickaxe heads** are **mirror-symmetric** about the $y = 15 - x$ axis.
   - **Scope**: only for long, one-end-held tools — swords, pickaxes, axes, shovels, hoes, staffs. Guns, cannons, backpacks, vacuum guns, machines and chunky gadgets **must not be forced onto the 45° diagonal**; use short, bulky silhouettes like vanilla crossbow / spyglass / brush / bow and follow the source's shape.
2. **Centring and margins (generic items, `item/generated`)**: food, ingots, gems, dyes, potions and so on keep their body inside the central **12×12 – 14×14** area, with **1–2 px of transparent margin** all around.
3. **Ingot archetype**: use a **2:1 slope** (up 1 px for every 2 px across) to fake an isometric view, split into **3 faces**: top face (brightest), short left bevel (midtone), long bottom-right side (dark).
4. **Jaggie-free curves**: the step lengths along a curve must **change monotonically**, e.g. **4 → 2 → 1 → 2 → 4**; do not mix long and short runs at random (e.g. 1 → 3 → 1).
5. **Corner-touching outlines**: 1 px outlines on curves and diagonals connect **corner to corner**; **never leave 2×2 L-shaped solid corners (doubled corners)** — remove the extra pixel on the inside of the corner.

### Technique B: Natural blocks and building materials — "Plantkillable pixel-cluster noise reduction + the ArtsByKev $3 \times 3$ seamless four-step method"
Applies to: rock, strata, cobblestone, bricks, planks, sand and dirt, bark.

1. **No orphan pixels, use pixel clustering**:
   - **Never sprinkle random single pixels (pixel noise)!**
   - Group 2–6 pixels of the same ramp step into **clusters**, and let the real rock texture from Step 0 decide the cluster shape (e.g. round clusters for cobblestone, flat horizontal layers for shale / slate, swirling fibres for charoite).
2. **Contrast control and balanced visual weight (avoid the grid effect)**:
   - Blocks need a narrower, softer value span than items, and the four quadrants of the $16 \times 16$ tile must carry balanced visual weight, so that large tiled areas do not show a tic-tac-toe grid or repeating spots.
3. **Seamless four-step SOP (all coordinates must use `(x % 16, y % 16)` wrap-around mapping)**:
   - **Step 3.1 Base & grout**: fill the base with the **second-darkest colour**, then use the **darkest (cool-shifted) colour** to draw a semi-closed, irregular crack network that crosses the $16 \times 16$ borders naturally (no straight crosshair lines, and no scattered floating dashes on a flat base).
   - **Step 3.2 Block in multi-tone grain clusters**: weave **2–3 near-identical midtones ($\Delta\text{Lum} \approx 0.03 \sim 0.06$)** through the inside of every stone / flat face, eliminating any monochrome flat dead zone of $\ge 4 \times 5$ (even `cut_*` stone and the background plate of `chiseled_*` blocks need subtle sandy mottling!).
   - **Step 3.3 Top-left lighting & 1-step cushioning**: paint the **light step (warm-shifted)** along the **top-left edge of every cluster** (the brightest pixels must sit on a second-brightest cluster, never float alone in the base colour, which causes a snowy speckle); along the **bottom-right edge (just inside the dark crack)** you must add a $1\text{ px}$ **second-darkest cushion step** — never let the deepest crack cut straight into a bright face or slam into the brightest highlight!
   - **Step 3.4 $3 \times 3$ and zoom-out inspection**: look at the $3 \times 3$ ($48 \times 48$) and $4 \times 4$ ($64 \times 64$) tiled arrays and break up any eye-catching structure that reads as "a row of eyes / smiley faces / repeating horizontal dashes".
4. **Macro vs. micro balance**: always zoom out to judge the tiled result (macro); the texture distribution must make a whole wall read as a natural, granular building material — neither a wall of high-contrast snowy noise nor a dead-flat, smooth plastic slab.

#### B-2 Vanilla block topology (`textures/block/`, checks [15]–[18] according to `--kind`)
1. **Planks (`--kind planks`)**: split vertically into **4 rows, 4 px each** ($y \in \{0..3, 4..7, 8..11, 12..15\}$), with a darker seam at the bottom of each row; **the vertical joints of adjacent rows are staggered**; wood grain uses horizontal **1×3 – 1×6 px** clusters.
2. **Bricks and tiles (`--kind bricks`)**: each course is **8 px (2 courses) or 4 px (4 courses)** high, **adjacent courses are offset horizontally by 50% (8 px)**; every brick has a **brightened top-left edge** and a **darkened mortar line at the bottom right**.
3. **Chiseled, cut and metal blocks (`--kind chiseled`)**: a **1 px bevelled frame** all around ($x=0$, $y=0$ light; $x=15$, $y=15$ dark); the central **14×14** is **mirror-symmetric on at least one axis (ideally two or four)**. Stone chiseled / cut inner panels must keep 2–3 near-identical colours of sandy mottling, and the corners of relief grooves need second-light / second-dark cushion bevels.
   - **Chiseled blocks must have top and bottom faces** (different from the side, the same as the **smooth variant**, just as vanilla chiseled sandstone uses the smooth sandstone top): the model uses `minecraft:block/cube_column`, `side` is the chiseled texture and `end` is that stone's smooth texture; for a stone without a smooth variant, paint a smooth-style `<chiseled texture>_top.png` from the brick ramp (a flat stone face + a 1 px bevelled frame). If you generate building sets with a script, make it do this automatically.
   - **The chiseled emblem should be the head of the biome's signature mob** (just as vanilla chiseled sandstone carries the desert creeper face): biomes with a boss use the boss's head; biomes without one use the most common local mob with the most recognisable outline. Draw it as a left-right symmetric relief or intaglio and capture just 2–3 identifying features (crown, eyes, horns, mouth) — do not cram in detail. Render or screenshot the front of the mob's model first as a reference.

     | Vanilla chiseled block | Emblem head | Identifying features |
     | :-- | :-- | :-- |
     | `chiseled_sandstone` | Creeper (the desert's signature hostile mob) | Two square eyes, a mouth extending downward |
     | `chiseled_red_sandstone` | Wither | Skull eye sockets, a horizontal row of skulls |
     | `chiseled_polished_blackstone` | Piglin (inhabitant of the bastions) | Wide snout, ears on both sides |
   - **Scope**: this "bevelled frame + symmetric centre motif" is for **decorative** chiseled / cut blocks only. **Machines, functional blocks and containers** must show their own function (nozzle, screen, pipes, intake, mesh…), like vanilla dispenser / observer / furnace faces that tell you what they are; several machines in a set must not share one skeleton with only the centre motif swapped.

     When planning your own mod, first make a table of "biome (the stone's home) → emblem head → identifying features", so every stone's chiseled variant maps to one mob.
4. **Sedimentary / sandstone five-piece suite (`top` / `side` / `bottom` / `cut` / `chiseled`)**: `top` uses a narrow span ($\Delta\text{Lum} \approx 0.11 \sim 0.18$) of fully soft sand-grain clusters; `side` has a horizontally compacted cap layer at $y=0..3$ and a semi-closed network of rounded clastic cells at $y=4..15$; `bottom` is a full field of rough clastic cells without highlights (see handbook section 8.3).
5. **Ore embedding (`--kind ore --base <base stone>`)**: **keep the outer 1–2 px identical to the base stone** (so tiling never reveals the ore's seams); place ore clusters in the **central 12×12**, and add **a 1 px dark base-stone shadow directly below each cluster** so the mineral looks embedded in the rock.
6. **Torus wrapping (stone, dirt, leaves and other natural blocks)**: a cluster that crosses $x=15$ must continue naturally from $x=0$, and likewise in $y$; **avoid straight horizontal / vertical edges longer than 4 px**, which become obvious grid lines when tiled (the seams of planks, bricks and chiseled blocks are deliberate straight lines and are exempt).
7. **Stone building families (make them together whenever a stone is upgraded)**:
   - **The brick pattern of every brick series is always taken from one vanilla `*_bricks` texture as its skeleton** (stone / deepslate / polished_blackstone / cinnabar / sulfur / tuff / quartz / end_stone / mud / nether / red_nether / bricks / resin / prismarine — 14 in total, grouped into 5 skeletons): pick one according to the stone's hardness and real-world reference, borrow only the course height, brick width, offset and mortar, and repaint the ramp and micro-texture. Cracked and mossy variants, and the brick slab / stairs / wall, all reuse the chosen texture.
   - **`*_tiles`, `polished_*`, `smooth_*` and `chiseled_*` are also picked from vanilla blocks of the same kind**, with the real-world reference deciding whether to make them and which style to use (e.g. only slate gets `deepslate_tiles`-style slate tiles; rocks with mineral grains use the framed `polished_granite` style, layered or very fine-grained rocks use the frameless `polished_deepslate` / `polished_blackstone` style; basalt's smooth variant uses the `smooth_basalt` style).
   - **For the complete list, the measured data, the 5 skeletons, and how to map your own stones onto them, see [`references/vanilla_building_patterns.md`](references/vanilla_building_patterns.md)** (generate the comparison sheet locally with the script from your own JAR, as described at the top of that file).
   - **Every block needs its derived blocks**: the base block, bricks, cracked bricks, polished, tiles, cracked tiles and smooth all get a **slab, stairs and wall** (for forms vanilla does not have, e.g. a cracked brick slab, adapt the model and recipe of another form as a template). Only pillars and chiseled bricks get no derivatives.
   - Example: a dark basalt-like stone family = base block, bricks, cracked bricks, chiseled bricks (biome mob head), polished, tiles, cracked tiles, smooth, columnar-jointed pillar, plus each one's slab / stairs / wall.

### Technique C: Rank / HLS offset recolouring
Applies to: when you already have a high-quality vanilla structure (e.g. wooden doors, trapdoors, signs, sandstone-family derivatives) and need to convert the vanilla ramp precisely into a new material palette.
- How: rank every colour of the vanilla texture by value and map it to the colour of the same rank in the new palette; or apply a fixed offset to the whole ramp in HLS space and then quantise back to the palette. The structure (which pixel is light, which is a crack) is preserved entirely; only the ramp changes.
- You must make sure the target palette itself follows **Step 2 hue shifting**, rather than simply translating the hue.
- Remapping is only a starting point: you still need to modify the structure according to the real-world reference from Step 0 and run the Step 4 checks.

### Technique D: CIELAB perceptual recolour pipeline
Applies to: perceptually uniform hue conversion and automatic contrast adjustment of large numbers of existing textures.
- How: convert to CIELAB, translate or rotate the hue in $a^*$ / $b^*$, scale $L^*$ to control contrast, then convert back to sRGB and quantise to the palette; use the same parameters for every texture of the same group (the same material) so the hues stay consistent.
- **Recommended flow**: `scan` (compute the result and output a before/after review sheet) → let the user review and confirm the sheet → `apply` (only then write files). Record the user's decisions (which textures to exclude, which one to use as a reference, which shared textures may be changed) in a config file (e.g. JSON) instead of hard-coding them.
- After you hand-edit a PNG, if your verification tool lists it as "modified externally", that is a normal reminder, not an error.

### Technique E: Practical advice for mod projects
1. **Sizes are always powers of two** (16 / 32 / 64): a non-power-of-two texture (e.g. 21×21) degrades the mipmaps of the **entire block atlas**, making every distant block shimmer. Animated textures must be an integer multiple of their width in height.
2. **Model UVs always stay within 0–16**: Blockbench's automatic UV layout can push back faces outside the texture; they look transparent in Blockbench, but in game they sample pixels from **another texture** in the atlas. Check every face before exporting; Blockbench sometimes writes the texture namespace as the project name — change it back to your mod id (`<modid>:`).
3. **Tintable textures (`tintindex`) are painted in grayscale**: e.g. the grey masters of biome-tinted grass and leaves; the colour is applied by the game or a palette script, and the texture only carries value; the grayscale ΔV rules still apply.
4. **Glow layers (`_glow` textures, `light_emission`)**: paint the base texture completely as usual; the glow layer contains **only the glowing pixels**, everything else transparent, and the glowing pixels of the two textures must line up.
5. **Flips and rotations are done only in model UVs** (e.g. set `uv` and `rotation` in a shared block model template); do not save flipped copies of PNGs.
6. **Item icons may be 32×32** (e.g. 3D plant icons rendered from a model): at 32×32 every pixel-size rule (margins, outlines, pixel clusters) is doubled.
7. **Protect hand-painted textures from being overwritten by generator scripts**: route every script-generated texture write through a guard — keep a hash registry of what the script last wrote, and if a file's hash no longer matches the registry (meaning the user edited it by hand or replaced it with a file of the same name), skip it. Keep temporary and AI-generated textures on a separate "to be hand-painted" list so they can be replaced later.

---

## Step 4: File protection and the 18 checks (Mandatory Verification)

### 4.1 Backup and protection rules
1. **Back up before writing**: before overwriting any existing texture under a resource pack's or mod's `assets/<modid>/textures/`, back it up to a project folder that builds do not wipe (e.g. `.texture_backups/<timestamp>_<task>/`; not under `build/`, which `gradlew clean` deletes).
2. **Never overwrite protected hand-made textures**: if a script generates textures in batches, protect finished, polished textures with a hash registry as in Technique E point 7.

### 4.2 Run the automated checks and generate the preview
After finishing one or more textures you **must run** this skill's checking script, using `--kind` to specify the material type (which selects the advanced rules):
```powershell
python -I scripts/inspect_vanilla_texture.py assets/<modid>/textures/item/<item>.png --kind item
python -I scripts/inspect_vanilla_texture.py <handheld tool or weapon>.png --kind handheld
python -I scripts/inspect_vanilla_texture.py <block>.png --kind block      # or planks / bricks / chiseled
python -I scripts/inspect_vanilla_texture.py <ore>.png --kind ore --base block/stone.png
```
`--kind` options: `auto` (default: fully opaque = block, with transparency = item), `item`, `handheld`, `block`, `planks`, `bricks`, `chiseled`, `ore`.
If no JAR is found, add `--jar <path>` or set `MC_CLIENT_JAR` (checking local PNGs needs no JAR, but vanilla paths such as `--base block/stone.png` do).
The script writes `build/previews/texture_audit_<name>.png` (change it with `--output`); you must view that image with your file-reading tool and confirm each of the following checks one by one.

**The Texture Artist's 8-point checklist** (basic items):

- [ ] **1. Grayscale test**: span $\Delta\text{Lum} \ge 0.22$ for normal materials; $\Delta\text{Lum} \ge 0.11$ for dark materials ($\overline{\text{Lum}} \le 0.25$); the form reads clearly in grayscale.
- [ ] **2. Hue shifting**: do the lights shift toward warm (yellow) and lose saturation? Do the shadows shift toward cool (blue / purple) and gain saturation?
- [ ] **3. No pure black or white (no `#000000` / `#FFFFFF`)**: does the report confirm zero pure-black and zero pure-white pixels?
- [ ] **4. Orphan pixel cleanup**: (blocks in particular) have meaningless isolated single pixels been removed and merged into 2–6 px clusters?
- [ ] **5. Consistent top-left light source**: are highlights consistently on the **top left** of the object and of every structural cluster, and shadows on the **bottom right**?
- [ ] **6. Outline softness (sel-out, items)**: does the outline use the material's dark tones rather than dead black? Is the outline on the top-left lit side one step brighter than on the bottom right? Are sharp corners softened where appropriate?
- [ ] **7. Seamless border test ($3 \times 3$ tiling, blocks)**: in the preview's $3 \times 3$ tiled view, are seams and broken straight lines across the borders completely invisible?
- [ ] **8. Grid effect test (zoom-out, blocks)**: in the preview's $4 \times 4$ actual-size tiled array, is the visual weight even, with no repeating glaring spots?

**Advanced rules (Cotufa + Jappa standard, the 🧭 block of the script output; ⚠️ must be fixed, ℹ️ is a suggestion)**:
- [ ] **9. Power-of-two size**: 16 / 32 / 64; animated textures are an integer multiple of their width in height.
- [ ] **10. Colours per ramp**: items 3–7 (dark items up to 8); blocks 4–8 (dark dual-temperature blocks up to 9).
- [ ] **11. Adjacent value steps**: normal items $\Delta V \ge 8\%$ throughout (dark items may use $\Delta V \ge 3.5\%$ with at most 3 micro-transitions); blocks $\ge 8\%$ between structural tones, allowing 1–4 (dark blocks up to 6) surface micro-grain / cushioning sub-tones of $<5\%$.
- [ ] **12. Relative hue shift**: normal materials shift lights $+10^\circ \sim +20^\circ$ toward warm and shadows $15^\circ \sim 30^\circ$ toward cool; dark materials follow one of the four dark trajectories (standard dark shift / neutral lights → cool abyss shadows / cool lights → warm brown and crimson-purple dual temperature / rich-chroma dark or fluorescent trajectory).
- [ ] **13. Desaturated midtone bridge and saturation cap**: there is a desaturated transition colour in the middle; after excluding very-dark quantisation errors ($V < 15\%, C < 8\%$) there is no real $S \ge 98\%$ pure colour.
- [ ] **14. No checkerboard dithering**: no 3×3 two-colour alternation.
- [ ] **15.** (items) **centred in 12–14 px with a 1–2 px margin** (handheld tools exempt) / (blocks) **no torus-wrapped straight lines longer than 4 px**.
- [ ] **16.** (items) **no L-shaped doubled corners** / (blocks) **planks in 4 rows, staggered brick courses, bevelled chiseled frame, ore rim keeps the base stone** (according to `--kind`).
- [ ] **17.** (handheld) **pixels follow the $y = 15 - x$ axis** / (chiseled) **central mirror symmetry, emblem is the head of the biome's mob** / (ore) **1 px shadow under ore clusters**.
- [ ] **18.** (blocks) **Anti-flatness & soft transitions**: the largest single colour share is $\le 55\%$, the adjacent-pixel texture change rate is $\ge 45\%$, and at least $20\%$ of the colour boundaries are soft cushioning transitions with $\Delta\text{Lum} < 0.10$ (eliminating the AI flat-fill plastic look and hard multi-step cliffs).

> **All checks passing ≠ done.** The 18 checks measure technique only (colour count, value steps, hue shift, doubled corners, margins); they cannot tell whether it *looks right*. The last gate is always a human look: the comparison sheet must show three columns — **new texture, the source / Step 0 question 5 primary reference, the vanilla anchor** — and ask "would a fan of the source recognise it at 1x?". Warnings that are necessary to match the style target (the source's saturated candy colours, strong highlights, jelly gloss…) **are acceptable**, but state the reason per texture in the report; never darken, muddy or genericise a texture just to reach 0 warnings.

> The thresholds were calibrated on vanilla 26.x (26.2/26.3) textures; items 12 (hue shift), 15 (item margin) and 16 (ore rim) are **stricter than vanilla**, so vanilla textures themselves often trigger warnings. New textures must comply; when reworking existing textures, "no worse than vanilla" is the floor.

Finally, if your project has its own resource-integrity check (e.g. verifying that blockstates / models / item definitions are complete, or that textures were not modified externally), run it as well after changing resources.
