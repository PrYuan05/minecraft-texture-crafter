# 🎨 The Ultimate Practical Handbook of Minecraft Texture Painting & Colour Theory
> **Special notes and a technical guide for becoming a top-tier texture artist**

This handbook integrates five core tutorial videos: pixel-art master **Watt**, **Plantkillable** — art designer of the well-known mod *Supplementaries* (interviewed by CurseForge Academy) — and Blockbench authority **ArtsByKev (MoreByKev)**. It starts from the fundamentals of **pixel colour theory**, extends them into **the rules of painting Minecraft vanilla-style items and blocks**, and finally puts them into practice with an **engineering-grade Blockbench workflow for seamless textures**.

---

## 📚 References and knowledge-source map

1. **Colour-theory foundation**: `Watt` - *Pixel Art Color - Creating a Palette, Hue Shifting, and Color Theory* (`hISJ2uflVCg`)
2. **The essence of Minecraft item painting**: `CurseForge Academy (ft. Plantkillable)` - *Learn to Texture Minecraft Items in 1 MINUTE* (`vRl3M1NyQ5o`)
3. **The essence of Minecraft block painting**: `CurseForge Academy (ft. Plantkillable)` - *How to make an ACTUALLY GOOD Texture for Minecraft in 1 Minute* (`lg9QCPKUIYE`)
4. **A quick seamless-texture breakthrough**: `ArtsByKev` - *Seamless Texture Hack with Blockbench* (`5asUwdkwAjk`)
5. **An engineering-grade seamless-texture workflow**: `MoreByKev` - *BLOCKBENCH for BEGINNERS - How to make Seamless Textures* (`T6XJ7FZ5s_w`)
6. **Numeric palettes and vanilla geometry rules**: the Cotufa colour standard (colour count, relative hue shift, midtone bridge, value contrast) + Jappa's 1.14 vanilla topology (45° axis, centring and margins, planks / bricks / chiseled / ore structure, torus-seamless tiling) — see chapters 6 and 7.
7. **Measured rules against the AI flat-fill plastic look and for micro-grain transitions**: the "two-tier palette (structural ramp + micro-grain sub-tones)", the "cap on monochrome flat dead zones" and the "stepwise cushioning bridge rule", derived from measurements comparing twelve representative Jappa blocks from vanilla 26.x (26.3) against AI-generated sandstone — see chapter 8.
8. **Dedicated colour theory for dark and black materials (Dark & Low-Value Material Mastery)**: pixel-level calibration on thirteen representative dark textures from vanilla 26.2/26.3 (obsidian, blackstone, deepslate, basalt, netherite, coal, nether bricks, sculk), introducing absolute chroma ($C$), four dark hue-shift models and the dark-mass dominance rule — see chapter 9.

---

## Chapter 0: Mandatory pre-painting setup — material identity and the real-world / vanilla double reference (Step 0: Material Brief)

Before you write any pixel-generation code or open a canvas, **you must explicitly answer and output the following 4 identity settings**. Without clear physical properties and a real-world reference, the pixels you paint will only be "a vanilla texture in a different colour" or illogical noise:

1. **What is this block / item? (Identity & Lore Role)**
   - **Role and purpose**: is it naturally generated strata rock, corrupted vegetation, a processed building material (bricks / planks), or a weapon / core item of some tier?
   - **Environment and mood**: which biome or depth does it belong to (e.g. weathered surface sandstone, a sculk abyss layer, a dark forest, a charoite vein)? This determines its **ambient light temperature** and its **shared dark**.
2. **What physical and visual properties does it have? (Physical & Surface Properties)**
   - **Hardness and roughness**: is it hard and dense, brittle and prone to cracking, soft and porous, viscous and organic, or fibrous?
   - **Specular behaviour (Specular & Contrast)**:
     - *Highly reflective / crystal / metal* (e.g. charoite, metal ingots, a hammer core) $\rightarrow$ use **very high value contrast**, sharp diagonal specular streaks, lights and darks right next to each other.
     - *Matte / rough rock / weathered sedimentary rock* (e.g. limestone, shale, sandstone) $\rightarrow$ use a **soft, narrow value span**, no harsh single-pixel highlights, and stack blocky or layered pixel clusters.
     - *Organic / biological / plant tissue* (e.g. bone spikes, fungi, bark) $\rightarrow$ use **warm, gentle gradations** and flowing or fibrous elongated pixel clusters.
     - *Emissive / energy parts* (e.g. soul fire, a sonic-boom energy core) $\rightarrow$ the saturation of the lights rises instead of falling (or shifts toward cyan / bright yellow), forming a complementary contrast of **20% focal point vs 80% base** with the surrounding low-saturation base.
3. **Which real-world material can it reference? (Real-World Analogues)**
   - Explicitly list **1–2 real-world minerals, rocks, animals / plants or crafted objects** as the basis for the direction of the texture and its colour variation:
     - *Example A (block — `charoite`)*: reference real Siberian **charoite** — swirling, interwoven violet and lilac with a silky lustre, veined with dark purple-black aegirine, rather than simply dyed amethyst (straight crystal columns).
     - *Example B (block — `shale` / `schist`)*: reference real **sedimentary shale and mica schist** — thin horizontal or slightly tilted foliation / bedding planes; pixel clusters should be flat, elongated and stacked in layers, not round like cobblestone.
     - *Example C (item — a custom bone-spike hammer based on the vanilla `mace.png`)*: reference a real **medieval warhammer / flanged mace** combined with **deep-sea chitin exoskeleton / whalebone** — the head has a heavy metal striking face, while the flanges on both sides have the curved points and matte calcareous colour of a fossil exoskeleton.
4. **Which vanilla texture is its structural anchor? (Vanilla Structural Anchor)**
   - From the vanilla client JAR (the Fabric Loom cache's `minecraft-clientOnly-*-<version>.jar` or the official launcher's `versions/<version>/<version>.jar`), pick the 1–2 textures closest in structure as the "proportion and pixel-density reference" (e.g. `deepslate.png` or `dripstone_block.png` for layered rock; `cobblestone.png` for blocky rock; `mace.png` for heavy long-handled weapons), but **never copy the texture directly**: reshape its structure using the real-world physical properties from points 2 and 3 above.

---

## Chapter 1: The core of pixel-art colour theory
*From Watt's pixel colour-theory fundamentals and ArtsByKev's application of light and shade to textures*

On a tiny $16 \times 16$ canvas every single pixel carries a huge amount of information. To keep a texture from looking plastic, muddy or garish, you must fully master the three attributes of colour (HSB/HSV) and the rules of hue shifting.

### 1.1 The three attributes of colour at the pixel level
* **Hue ($H$)**: the colour's position on the colour wheel ($0^\circ \sim 360^\circ$), which decides whether it is red, yellow, green or blue.
* **Saturation ($S$)**: the purity or vividness of the colour ($0\% \sim 100\%$). **The most common beginner mistake is using pure colours with excessive saturation**, which makes blocks look extremely garish and unnatural in the game world.
* **Value / brightness ($B$ or $V$)**: how light or dark the colour is ($0\% \sim 100\%$).
  > **💡 Golden rule: value defines structure, hue defines mood.**
  > In pixel art, **value contrast matters more than hue**. If you convert the texture to grayscale (black and white) and can still clearly read the object's form, edges and texture, your value layout works.

### 1.2 The soul technique: hue shifting
If you paint lights and shadows by changing only value (adding white or black — a straight ramp), the texture looks stiff, dull and lifeless. Truly masterful textures are all made with **hue shifting**.

The shift is an angle of rotation **relative to the base colour**, not a pull toward some fixed hue (the warm direction is yellow / orange, about $55^\circ$; the cool direction is blue / purple, about $240^\circ$).

#### 🌞 Highlight shift formula (toward warmth and life)
When an object is lit and gets brighter, besides raising value ($\uparrow V$), rotate the hue **$+10^\circ \sim +20^\circ$** toward **warm (yellow / orange)** and **lower saturation slightly ($\downarrow S$)** to mimic strong light washing the colour out.
$$\text{Highlight} = H_{\text{Base}} + (10^\circ \sim 20^\circ)_{\to\text{warm}} + S_{\text{slightly down}(\downarrow)} + V_{\text{up}(\uparrow)}$$

#### 🌑 Shadow shift formula (toward depth and ambient light)
When an object goes into shadow, besides lowering value ($\downarrow V$), rotate the hue **$15^\circ \sim 30^\circ$** toward **cool (blue / purple; reds may go toward deep crimson-purple)**. Adjust saturation **by the material's reflectivity**: up for metals, gems and crystals; flat or slightly up for matte rock; slightly up for organics. This keeps shadows from turning into a lifeless grey-black.
$$\text{Shadow} = H_{\text{Base}} + (15^\circ \sim 30^\circ)_{\to\text{cool}} + S_{\text{by reflectivity}} + V_{\text{down}(\downarrow)}$$

#### 📊 A practical ramp trajectory (example: "leaf green" or grass)
In the colour picker your picks should not lie on a straight line but on an **arc (a C- or S-shaped curve)**:

| Ramp step | Hue ($H$) trend | Saturation ($S$) trend | Value ($V$) trend | Visual effect |
| :--- | :--- | :--- | :--- | :--- |
| **Specular** | Toward yellow-green / pale yellow | Low ($25\% \sim 40\%$) | Very high ($85\% \sim 95\%$) | Glint of direct sunlight; never use pure white |
| **Light** | Toward warm green | Medium-low ($45\% \sim 55\%$) | High ($70\% \sim 80\%$) | Main colour of the lit surface |
| **Base / Mid** | Standard green | Medium ($50\% \sim 65\%$) | Medium ($50\% \sim 65\%$) | Reference point that defines the object's own colour |
| **Shadow** | Toward teal / blue-green | Medium-high ($65\% \sim 75\%$) | Low ($30\% \sim 45\%$) | Unlit side, with a cool ambient feel |
| **Darkest / Outline** | Toward deep blue / indigo | High ($75\% \sim 85\%$) | Very low ($15\% \sim 25\%$) | Structural junctions and outlines; never use pure black |

---

### 1.3 Palette creation and colour bridging
In Watt's tutorial, building a good palette relies on these core techniques:
1. **Control the colour count (the difference between items and the two-tier block palette)**:
   * **Items**: keep a single material to **4–7 colours** (high contrast, wide value steps) so the silhouette stays crisp when shrunk to the $16 \times 16$ inventory icon.
   * **Blocks**: use a **two-tier palette of 5–8 colours** — **4–5 structural tones** (for cracks, grooves, bevelled cut faces and lit rims) plus **1–3 micro-grain transition sub-tones** (very small value differences around the base colour that break up flat fills and cushion seams). If you force a matte stone into only 4–5 high-contrast colours, its midtones collapse into a single dead flat colour (the plastic look); conversely, it is only past 9–10 colours of unstructured gradient that it turns into a blurry photo (banding).
2. **Shared dark / unified shadow**: when an item contains several materials (e.g. a sword with a "wooden handle", a "gold crossguard" and an "iron blade"), let all their palettes converge at their darkest step on **the same deep purple-brown or deep blue-grey**. This gives the different materials a strong sense of unity and harmony.
3. **Choosing a colour scheme**:
   * **Analogous**: colours next to each other on the wheel (e.g. blue, teal, green); good for natural blocks (stone, grass, wood) and easy on the eye.
   * **Complementary**: colours opposite each other on the wheel (e.g. red and green, blue and orange); good for magic items, rare minerals or central structures that need a strong focal point, but mind the **hierarchy** (e.g. 80% low-saturation cool blue base + 20% high-saturation warm orange glow).

---

## Chapter 2: The golden rules of painting Minecraft items
*From the practical know-how of CurseForge Academy & Plantkillable (art of *Supplementaries*)*

Minecraft's vanilla style (since Jappa's 1.14 texture update) follows a very clear set of unwritten rules. To paint high-quality items that "look just like official vanilla" (vanilla-friendly), follow this one-minute core process:

### 2.1 Silhouette first
* **The outline decides recognisability**: before adding colour, draw the item's silhouette in a single dark colour. Shrink the canvas to the real in-game inventory size (or even squint); the silhouette only passes if you can recognise the item at a glance.
* **Eliminate jaggies**: check the outline and avoid irregular stair-stepping (e.g. an abrupt `1 px -> 3 px -> 1 px` jump); keep curves and diagonals smooth and regular (e.g. `1 -> 1 -> 2 -> 2 -> 3`).

### 2.2 Top-left light source
* The absolute standard for Minecraft textures is **light coming from the top left**.
* **Lit side**: the top and left edges of the item get the brighter ramp steps.
* **Shadow side**: the bottom and right edges of the item get the shadow steps.

### 2.3 Selective outlining (sel-out)
**Never box the whole item in with a dead-black line!** This is the clearest divide between beginners and veterans:
1. The outline colour must be **the darkest ramp step of that part's material** (cool-shifted: e.g. a deep purple-red outline for a dark red wooden handle, a deep blue-grey outline for an iron blade).
2. **The outline is lit too**: the outline on the item's top-left (lit side) should be one step brighter than the outline on the bottom-right (shadow side).
3. **Corner softening**: at sharp corners you can remove the outermost dark pixel at the tip, or soften the edge with a slightly transparent / darker transition colour, so the item does not look stiff like a sticker.

### 2.4 Expressing material
The same palette can portray completely different physical materials through different pixel arrangements and contrast:
* **Metal & gems**: need **very high value contrast**. The lights go almost to the brightest step, lights and darks can sit right next to each other, and diagonal specular streaks convey a smooth reflective surface.
* **Wood & cloth**: need **soft value transitions**. The steps are closer together; avoid glaring single-pixel highlights and show texture with elongated or blocky pixel groups.

---

## Chapter 3: Painting Minecraft blocks and the aesthetics of noise reduction
*From the block-painting know-how of CurseForge Academy & Plantkillable*

Painting blocks and painting items are two completely different mindsets. An item is a standalone icon, whereas a block is **tiled thousands of times** across the world.

### 3.1 The fatal taboo: pixel noise and "orphan pixels"
* **No random speckling**: never paint stone, dirt or sand by dotting random single pixels! It may look detailed at $16 \times 16$ when zoomed in, but spread over large areas in the game world it creates extremely glaring "TV static" noise.
* **Pixel clustering**: gather 2–6 pixels of similar colour into small clusters, express relief through **the overlap of cluster against cluster**, and keep isolated single pixels (orphan pixels) to a minimum.

### 3.2 Contrast control
* A block's value span is usually **narrower and softer** than an item's (unless it is a raw ore, a machine panel or a glowing block).
* If the brightest and darkest points inside a block contrast too strongly, a $10 \times 10$ wall built from it looks covered in countless glaring spots. Keeping soft midtones makes building surfaces look solid and comfortable.

### 3.3 Eliminating the grid effect
When the same block is placed side by side and contains an especially bright, especially dark or oddly shaped structure, large areas show an obvious tic-tac-toe grid or a "repeating array of spots".
* **Solution**: keep the **visual balance** of the whole $16 \times 16$ canvas. If there is a large stone in the top-left corner, the bottom right should have a matching structure to balance it, so no single focal point stands out too much.

---

## Chapter 4: Engineering-grade seamless textures in Blockbench
*From ArtsByKev's and MoreByKev's Blockbench techniques and workflows*

To paint blocks whose edges join perfectly with no visible seams (cobblestone, bricks, bark, dirt), painting the borders blind on a single flat plane is slow and error-prone. Here is Kev's **real-time 3D seamless painting technique in Blockbench**.

### 4.1 Building the $3 \times 3$ seamless painting workbench (the $3 \times 3$ tiling setup)
This is the most intuitive, most error-proof seamless-texture hack in Blockbench:

1. **Create a base model**: open Blockbench and create a standard $16 \times 16 \times 16$ cube, or a $16 \times 16$ plane.
2. **Add a $16 \times 16$ texture**: create a blank texture in the Textures panel on the left and apply it to the cube (make sure the UVs of all faces overlap exactly in the same $0 \sim 16$ coordinate range).
3. **Duplicate and arrange into a $3 \times 3$ grid**:
   * Duplicate the cube into **9 copies** and arrange them in the 3D viewport into a $3 \times 3$ plane (total area $48 \times 48$).
   * Because these 9 cubes **share the same texture and the same UVs**, whenever you paint on **the centre cube**, the 8 cubes around it **update in real time**!
4. **Paint freely across borders**:
   * In Paint Mode you can drag the brush from the right edge of the centre cube straight across to the left edge of the cube on its right!
   * Blockbench automatically maps strokes that cross over back to the opposite border, so you never have to work out in your head how pixel 1 and pixel 16 line up.

### 4.2 Advanced efficiency: the 2D editor's tiled view
In newer versions of Blockbench (as shown in MoreByKev's tutorial), besides the $3 \times 3$ array in the 3D viewport, the built-in tools can double your efficiency:
* **Enable the tiled view in the UV / 2D editor**: in the toolbar above the 2D texture editor, turn on tiled display; semi-transparent repeats of the texture appear around the canvas, and the brush can paint straight across the borders (wrap-around painting).
* **Shortcuts and smooth operation**:
  * `Alt` + left click: quickly pick a colour from the canvas (colour picker), essential when painting transition steps and fixing seams.
  * `Shift` + brush: draw straight lines, good for the horizontal joints of bricks or planks.
  * When adjusting brush opacity or using smoothing tools, watch out for "dirty colours" outside the palette; for pixel art, use the **pencil tool at $100\%$ opacity** throughout and control every ramp step by hand.

### 4.3 Hands-on: painting seamless cobblestone in four steps
Combining ArtsByKev's demonstration with the colour theory above, the standard SOP for painting a natural block is:

1. **Step 1: Base & grout**
   * First fill the whole $16 \times 16$ canvas with the **second-darkest** colour in the palette.
   * On the $3 \times 3$ array, use the **darkest colour (a cool-shifted deep blue-grey)** to draw the network of cracks between the stones. Do not draw straight crosshair lines; make the stones vary in size and let the cracks cross the block borders naturally.
2. **Step 2: Blocking in clusters**
   * Fill the inside of every stone with the **base colour (mid grey)**, keeping the dark cracks at the edges. The seamless stone shapes already start to show.
3. **Step 3: Applying top-left lighting**
   * Following the top-left light rule, paint the **light step (a warm-shifted light warm grey)** along the **top-left edge of every small stone**.
   * Along the **bottom-right edge** of every stone (just inside the dark crack), add the transitional **second-darkest step**, and every stone instantly pops out in 3D.
4. **Step 4: Zoom-out inspection and noise tuning**
   * Pull the 3D viewport back and look at the $3 \times 3$ array. If a stone stands out (it looks like rows of repeating eyes or smiley faces), immediately break up its highlight, or merge two small stones or split a big one, until no repeating pattern can be found from a distance.

---

## 🛠️ Chapter 5: The Texture Artist's Checklist

Before exporting every finished texture, review it with these 8 questions. This is the last line of defence that takes you from "can paint textures" to "professional artist":

- [ ] **1. Grayscale test**: if I turn this texture black and white, can I still clearly read its form and structure? (tests value contrast)
- [ ] **2. Hue shifting**: do my lights shift toward warm (yellow) and lose a little saturation? Do my shadows shift toward cool (blue / purple) and gain a little saturation?
- [ ] **3. No pure black or white**: is my palette completely free of `#000000` (pure black) and `#FFFFFF` (pure white)?
- [ ] **4. Orphan pixel cleanup**: are there meaningless isolated single pixels on the canvas making it messy? Have they been merged into clusters?
- [ ] **5. Consistent light source**: are highlights consistently on the **top left** of the object and structures, and shadows on the **bottom right**?
- [ ] **6. Outline softness (items)**: does the outline use the material's dark tones rather than dead black? Does the outline on the lit side get brighter too?
- [ ] **7. Seamless border test (blocks)**: in the $3 \times 3$ tiled preview, are there accidentally cut-off pixel clusters at the borders, or abrupt straight lines?
- [ ] **8. Grid effect test (blocks)**: zoomed all the way out on the tiled array, can I see obvious "repeating spots"? Is the visual weight evenly distributed?

---

## Chapter 6: Numeric palette rules (Cotufa standard + Jappa two-tier block calibration)

Turning the colour theory of the previous chapters into numbers you can check (checks [10]–[14] and [18] of the checking script `inspect_vanilla_texture.py` verify these automatically):

| Rule | Value | Notes |
| :-- | :-- | :-- |
| Colour count | **Items** 4–7 colours per ramp; **blocks** 5–8 colours per ramp (4–5 structural tones + 1–3 micro-grain sub-tones) | Count one ramp per material; no unstructured airbrush gradients |
| Total value span | Matte rock / sandstone / planks $\Delta\text{Lum} \approx 0.18 \sim 0.38$ (pure fine-sand top faces $0.10 \sim 0.20$); metal / crystal / items $0.35 \sim 0.65$ | **Never** push matte sedimentary rock above $0.45$ metal-level extreme contrast |
| Highlight shift | $\Delta H$ toward warm $+10^\circ \sim +20^\circ$, $B\uparrow$, $S$ slightly down | Relative to the base colour |
| Shadow shift | $\Delta H$ toward cool $15^\circ \sim 30^\circ$, $B\downarrow$, $S$ by reflectivity | Up for metal and gems, flat or slightly up for rock, slightly up for organics |
| Midtone bridge | Place desaturated transition colours and near-identical sub-tones between shadows and lights | Or a low-saturation complement (grey-green inside a red ramp) |
| Saturation cap | Never $S = 100\%$; vivid materials $\le 90\%$ | Glowing focal points excepted, kept small |
| Adjacent value step | **Items** $\Delta V \ge 8\% \sim 15\%$ throughout; **two-tier blocks**: $\Delta V \approx 8\% \sim 14\%$ between structural tones, $\Delta V \approx 2.5\% \sim 6\%$ ($\Delta\text{Lum} \approx 0.03 \sim 0.07$) between surface micro-grain / cushioning sub-tones | If a block drops its 2.5%–6% micro-grain sub-tones and every step jumps $\ge 10\%$, it gets a severe flat plastic look and hard-cut colour blocks (see chapter 8) |
| Shading and flat-fill cap | 2–6 px pixel clusters; largest single colour share of a block $\le 50\%$ (natural clastic rock $\le 40\%$) | No single-pixel noise, no checkerboard dithering, no large monochrome flat dead zones |

### 6.1 Item outlines (items only)
- 1 px wide, using the material's darkest colour shifted toward cool; **never `#000000`**.
- Lighter at the top left, darkest at the bottom right; outlines on curves and diagonals **connect corner to corner**.

### 6.2 Calibrating against vanilla
These rules are stricter than vanilla: vanilla dirt, planks and the apple have almost no hue shift, and the iron ingot fills the full width with no margin. Newly painted textures follow this standard; when reworking existing textures, "no worse than vanilla" is the floor. Before you start, run the script on a vanilla texture of the same kind and note its colour count, ΔV, **largest single-colour share and soft-transition ratio** as targets.

---

## Chapter 7: Vanilla geometry, silhouettes and structural topology (Jappa 1.14 standard)

### 7.1 Items (`models/item/generated`, `handheld`)
1. **45° diagonal axis (handheld tools, weapons)**: handle and blade run along **$y = 15 - x$** (bottom-left $(0,15)$ to top-right $(15,0)$) in **strict 1:1 steps**; the main axis and blade edges must not show 2:1 or irregular steps; crossguards and pickaxe heads are symmetric about this axis.
2. **Centring and margins (generic items)**: food, ingots, gems, dyes and potions sit in the central **12×12 – 14×14**, with **1–2 px of transparency** all around.
3. **Ingot archetype**: a **2:1 slope** (2 across, 1 up) fakes an isometric view, split into **3 faces**: top face, short left bevel, long bottom-right side.
4. **Jaggie-free curves**: step lengths **change monotonically** (4 → 2 → 1 → 2 → 4); do not mix long and short runs at random.
5. **No 2×2 L-shaped doubled corners**: remove the extra pixel on the inside of a diagonal's corner so the outline connects corner to corner.
6. **Material-specific highlights**: gems get facets and a refracted glint on the opposite diagonal; metal gets a 1 px wide, 3–5 px long anisotropic sheen along its long axis; wooden handles and leather get soft dark streaks along the fibre direction.

### 7.2 Blocks (`textures/block/`)
1. **Planks**: 4 rows × 4 px ($y \in \{0..3, 4..7, 8..11, 12..15\}$), a darker seam at the bottom of each row, joints of adjacent rows staggered, wood grain as horizontal 1×3 – 1×6 px clusters.
2. **Bricks and tiles**: 8 px per course (2 courses) or 4 px (4 courses), adjacent courses offset by 50% (8 px); the top-left edge of each brick brightened, the mortar at the bottom right darkened.
3. **Chiseled and metal blocks**: a 1 px bevelled frame ($x=0$, $y=0$ light; $x=15$, $y=15$ dark), the central 14×14 mirror-symmetric on at least one axis (two or four axes is better). **Note: the flat background areas of stone chiseled and cut blocks must still keep 2–3 near-identical steps of sandy mottling — never fill them with 100% of a single colour!**
4. **Ores**: the outer 1–2 px stay identical to the base stone (seamless tiling), ore clusters concentrate in the central 12×12, with a 1 px dark base-stone shadow directly below each cluster.
5. **Torus-seamless tiling**: on natural blocks, a cluster that crosses $x=15$ must continue from $x=0$ (likewise in $y$), and there must be no straight horizontal / vertical edges longer than 4 px, or grid lines appear after $3 \times 3$ tiling.

### 7.3 Verification
- Every block must pass the $3 \times 3$ or $4 \times 4$ tiling test: no crosshair seams, no obviously repeating spots.
- Balance macro and micro: zoomed out, the whole wall reads as one consistent material — not a wall of noise, and not a lifeless flat plastic slab.
- The checking script's `--kind` (`item`, `handheld`, `block`, `planks`, `bricks`, `chiseled`, `ore --base <base stone>`) applies the rules above by type; the results map to the 18-check list in Step 4 of SKILL.md.

---

## Chapter 8: Common defects of AI / procedurally generated blocks and the "two-tier palette & micro-grain transition" fixes (Anti-Flatness & Micro-Grain Bridging)

This chapter comes from a pixel-level quantitative comparison of "vanilla-structured sandstone vs. AI / script-generated sandstone", and specifically addresses the two most common perceptual defects of AI-generated or procedural blocks: **"the contrast was raised, yet most areas are too smooth (the flat plastic look)"** and **"colours lack transitions (the hard-cut sticker look)"**.

### 8.1 Root-cause diagnosis: why the "5-colour high-contrast formula" ruins matte rock and building materials

When painting matte, porous blocks (sandstone, stone, cut stone, chiseled stone, terracotta, dirt, wood), mechanically applying the item-level recipe of "only 4–5 colours + a value step of $\Delta V \ge 10\% \sim 15\%$ per step + a large value span (e.g. $\Delta\text{Lum} \approx 0.58$)" triggers three fatal defects at once:

1. **Midtone collapse & flat-fill plastic syndrome**:
   - When 5 colours are spread to $\Delta\text{Lum} \ge 0.13$ per step, the whole midtone range is left with **just one `#Hex` base colour**.
   - Measured comparison: the largest single colour of vanilla Jappa `sandstone`, `stone_bricks` and `deepslate` covers only **$20\% \sim 31\%$**, the largest connected flat patch of one colour is only **$6 \sim 18\text{ px}$ ($< 7\%$ of the canvas)**, and the active micro-edge density (the rate at which adjacent pixels change colour) is as high as **$62\% \sim 78\%$**; even the flat `cut_sandstone` weaves 3 near-identical midtones inside, reaching a texture change rate of $55.4\%$.
   - By contrast, in the collapsed AI texture a single base colour takes over **$65\% \sim 78\%$ of the canvas** (connected flat areas of $107 \sim 199\text{ px}$), and the inside of `cut_sandstone` degrades into two grainless solid rectangles (texture change rate plunging to $23.3\%$), visually degrading from "porous sandstone" to "smooth plastic / metal plate".
2. **Zero soft transitions & hard-edge sticker cracks**:
   - In vanilla Jappa blocks, **$61\% \sim 100\%$ of adjacent colour boundaries** are **soft micro-transitions** with $\Delta\text{Lum} < 0.10$ ($\Delta V \approx 2\% \sim 6\%$); strong boundaries of $\Delta\text{Lum} \ge 0.12$ appear only at structural deep cracks.
   - When the palette lacks near-identical sub-tones, **$100\%$ of colour boundaries are hard cliffs of $\Delta\text{Lum} \ge 0.13$**, and the chiseled emblem even shows glaring jaggies where the brightest highlight ($\text{Lum}=0.93$) sits directly against the darkest deep crack ($\text{Lum}=0.35$, jumping 4 steps at once, $\Delta\text{Lum}=0.58$), making the cracks and carvings look like vector stickers pasted onto a flat paper base.
3. **Clastic topology collapsing into floating dashes**:
   - When the side of a rock loses the 3D enclosure of "semi-closed clastic cobble cells" and is left with scattered horizontal dark dashes on a flat base, a $4 \times 3$ tiled wall links them into stiff, repeating horizontal dotted lines; when a top face dots high-contrast bright white specks directly on a flat base, $3 \times 3$ tiling produces an obvious array of snowy speckles.

---

### 8.2 Four iron rules against flat fills and for colour transitions (enforced automatically by check [18] of the script)

#### Iron rule 1: Build a two-tier palette architecture
When painting matte / porous blocks the palette must be split into two cooperating tiers (**6–8 colours** in total):
1. **Tier 1 — macro structural ramp (4–5 colours, $\Delta V \approx 8\% \sim 14\%$ between anchors)**:
   - Keep the block's total value span at **$\Delta\text{Lum} \approx 0.20 \sim 0.36$** (never above $0.42$, which reads as metallic reflection; pure fine-sand top faces converge to $0.10 \sim 0.18$).
   - Definition: `#1 rim light`, `#3 lit light base colour`, `#5 standard base colour`, `#7 structural shadow`, `#8 deepest crevice`.
2. **Tier 2 — micro-grain & cushioning sub-tones (2–3 colours, $\Delta V \approx 2.5\% \sim 6\%$ / $\Delta\text{Lum} \approx 0.03 \sim 0.07$ from the main tones)**:
   - Insert `#4 slightly warm base colour` and `#6 second-dark warm cushion shadow` into the midtones (and if needed `#2 second-light sand-grain colour` into the lights).
   - **Core duty**: use the three very close midtones `#3 / #4 / #5` in soft $2 \sim 5\text{ px}$ clusters, woven across every stone face that "looks flat", eliminating monochrome dead zones completely!

#### Iron rule 2: Strictly limit single-colour share and the largest flat patch (no monochromatic dead zones)
- **Top colour share cap**:
  - Natural rock / clastic sandstone / planks / bricks: the largest single colour **$\le 40\%$** (vanilla reference $20\% \sim 32\%$).
  - Cut / polished / chiseled stone and fine-sand top faces: the largest single colour **$\le 50\%$** (**never above $55\%$**).
- **Max connected flat patch (4-connected) and texture density**:
  - Natural clastic blocks must not contain a connected dead zone of one colour larger than **$15 \sim 25\text{ px}$ ($< 10\%$ of the canvas)** (i.e. no solid block of $\ge 4 \times 5$ without any grain variation).
  - Even the flat inner panels of `cut_sandstone` or `chiseled_sandstone` must have an active micro-edge density of **$\ge 45\%$** (vanilla reference $55\% \sim 78\%$); never leave a blank flat rectangle.

#### Iron rule 3: Stepwise cushioning bridge (anti-cliff rule)
On matte materials, colour transitions must be like "a staircase ramp", not "a vertical cliff":
1. **Every crevice needs a cushion ring (crevice shadow cushion)**: the deepest crack colour (`#8` or `#7`) must be immediately bordered by a $1\text{ px}$ second-dark cushion colour (`#6`) before entering the base colour (`#5/#4`). Never let the darkest colour cut directly into a bright base.
2. **Every highlight needs a seat (highlight seating)**: the brightest lit colour (`#1`) may only be placed on the top-left edge of a second-light cluster (`#2/#3`) and **must never float alone in the base colour or the darks** (eliminating the speckled look).
3. **No raw multi-step cliffs**: on matte stone and relief grooves (e.g. the edges of the `chiseled_sandstone` emblem), the brightest and darkest steps must never touch (keep the value difference of adjacent pixels within $\Delta\text{Lum} \le 0.30$, and always soften corners with midtones as a pixel-level anti-aliased bevel); across the whole texture at least **$20\% \sim 80\%$ of colour boundaries should be soft micro-transitions with $\Delta\text{Lum} < 0.10$**.

#### Iron rule 4: Draw closed / semi-closed 3D cells first, then the surface micro-texture
- Never "scatter random lines or spots" on a flat base colour.
- The correct painting order: **a three-tone micro-grain base $\rightarrow$ draw the semi-closed rock-cell / bedding skeleton $\rightarrow$ give every cell its "top-left lit rim + bottom-right second-dark cushion shadow" $\rightarrow$ check $3 \times 3$ tiling to eliminate repeating stripes and speckles**.

---

### 8.3 Standard structure of the sedimentary / sandstone family's five-piece suite

When making or reworking any sandstone / sedimentary family (`top` / `side` / `bottom` / `cut` / `chiseled`), follow this division of labour and these quantitative targets:

| Texture piece | Suggested colours and value span ($\Delta\text{Lum}$) | Structural topology and micro-texture | Common AI mistakes (never do this) |
| :--- | :--- | :--- | :--- |
| **`sandstone_top`**<br>(natural top) | 5–6 colours<br>$\Delta\text{Lum} \approx 0.11 \sim 0.18$<br>(narrow span, fully soft) | The whole face is woven from 3–4 very close warm-sand midtones ($\Delta V \approx 2\% \sim 4\%$ per step) in rounded $2 \sim 4\text{ px}$ sand-grain clusters; no structural deep cracks; $100\%$ of boundaries are soft micro-transitions. | A $70\%$ flat base sprinkled with glaring white and dark-brown specks, so $3 \times 3$ tiling is all snowy speckle. |
| **`sandstone`**<br>(natural side) | 7–8 colours<br>$\Delta\text{Lum} \approx 0.22 \sim 0.32$ | **Two-zone structure**: at the top, $y=0..3$ is a continuous horizontally compacted cap layer (top edge slightly lit, a wavy dark seam transition at $y=2..3$); below, $y=4..15$ holds **5–8 semi-closed rounded sandstone cells of varying size (clastic cells)**, each with a lit top-left rim, two-tone sand-grain texture in the middle, a second-dark cushion at the bottom right and a deep crack. | The cell enclosure is lost and broken horizontal dashes are drawn on a flat base, so a tiled wall turns into stiff dotted horizontal stripes. |
| **`sandstone_bottom`**<br>(natural bottom) | 6–7 colours<br>$\Delta\text{Lum} \approx 0.18 \sim 0.28$<br>(slightly darker, no brightest highlight) | A full field of unpolished, tightly interlocking clastic cells (no compacted band at the top); remove the brightest `#1` colour, keep rich second-dark cushions and a rough sandy feel. | Only 3 colours, nearly $80\%$ single-colour flat fill with a few random colour blotches. |
| **`cut_sandstone`**<br>(cut sandstone) | 7 colours<br>$\Delta\text{Lum} \approx 0.22 \sim 0.30$ | An outer $1\text{ px}$ lit / shadowed bevel frame (light at the top left, dark at the bottom right, with a few weathered nicks) + a horizontal cut line; **the flat inner panel must be filled with $2 \sim 4\text{ px}$ sandy mottling in 3 near-identical midtones ($\Delta\text{Lum} \approx 0.03 \sim 0.05$)**. | The inner panel filled as a $100\%$ solid single-colour rectangle, looking like a smooth plastic brick or a metal box. |
| **`chiseled_sandstone`**<br>(chiseled sandstone) | 7–8 colours<br>$\Delta\text{Lum} \approx 0.24 \sim 0.34$ | Horizontal bands and frame at top and bottom + a symmetric central relief emblem (**the head of the biome's signature mob**, e.g. vanilla chiseled sandstone = the creeper face; see the table in SKILL.md B-2 point 3); **the recessed background keeps a subtle two-tone sand grain**, the corners of relief grooves and ridges must have a **1 px cushion bevel** in second-light / second-dark colours, and the top and bottom sections stay balanced so tiling does not produce large blank bands. | A dead-flat background, and the brightest point at the centre of the carving slamming straight into the darkest deep crack (no cushion bevel). |

### 8.4 Sources of style for stone building families

Whenever a stone is upgraded, its building materials are made together, and the styles come from two sources:

1. **Brick series take their skeleton from vanilla `*_bricks`**: the 14 vanilla bricks are grouped into 5 skeletons (large ashlar, bevelled thick bricks, medium bricks, small dense bricks, single carved stone); pick one per stone and borrow only its structure; cracked and mossy variants and the brick slab / stairs / wall reuse the same texture. Full specs in `vanilla_building_patterns.md`. The frame and background of chiseled bricks reuse the brick-face ramp, with the biome mob head in the centre.
2. **`*_tiles`, `polished_*`, `smooth_*` and `chiseled_*` are also picked from vanilla blocks of the same kind, according to the real-world reference**: the real stone from Step 0 decides which forms to make and what they look like (polished stone slabs → polished; floor tiles, slate tiles → tiles; sawn flat faces → smooth; natural columnar jointing → pillar). Do not make the tile grid too dense: tiling 4 px cells within 16×16 turns into a dense mesh; rough stones use 2×2 large 8 px blocks.
3. **The top and bottom of chiseled blocks = the smooth variant**: `cube_column`, with `end` using the smooth texture (without a smooth variant, paint a smooth-style top from the brick ramp: a flat stone face + a 1 px bevelled frame); do not make all six faces chiseled.
4. **Every block has a slab, stairs and wall** (except pillars and chiseled bricks); for forms without a vanilla template, adapt the model and recipe of another form.

Example: a dark basalt-like stone family = base block, bricks, cracked bricks, chiseled bricks (biome mob head), polished, tiles, cracked tiles, smooth, columnar-jointed pillar.

---

## Chapter 9: Dedicated colour theory for dark and black materials (Dark & Low-Value Material Mastery)
*Based on pixel-level calibration of thirteen representative dark textures from vanilla 26.2/26.3 (obsidian, blackstone, deepslate, basalt, netherite, coal, nether bricks, sculk)*

When painting dark blocks and items with mean luminance $\overline{\text{Lum}} \le 0.25$ (or body value $V \le 32\%$) — such as black basalt-like stones, deep purple slate, a sculk-themed hammer, abyssal ores and dark woods — **never apply the palette formulas for medium and high-value materials directly**; switch to the following "five laws of dark materials":

### 9.1 Breaking the trap of "spurious high saturation and jumping hues in the very darks of HSV" (introducing absolute chroma $C$)
In the very darks ($V < 15\%$, i.e. an RGB maximum $< 38$), the HSV saturation $S = \frac{\max(R,G,B) - \min(R,G,B)}{\max(R,G,B)}$ is distorted by 8-bit integer quantisation (e.g. vanilla obsidian's `#000001` has $S = 100\%$; the blackstone darks `#160F10` and `#20131C` differ by only a few RGB steps yet jump more than $40^\circ$ around the colour wheel):
* **Absolute chroma ($C = \frac{\max(R,G,B) - \min(R,G,B)}{255} \times 100\%$)**: when evaluating dark steps with $V < 25\%$, look at absolute chroma $C$ instead. As long as $C < 6.0\%$ (or $V < 15\%$ and $C < 8.0\%$), the colour is visually a **tinted dark neutral** and should be treated as part of one continuous ramp, exempt from the $S \le 90\%$ cap and from any single hue angle.
* **Near-black exemption**: although dead `#000000` black is forbidden, in very dark crystals / coal / abyssal cracks (e.g. `obsidian`, `coal_block`) the lowest step may go down to $V \approx 1\% \sim 5\%$ (e.g. `#06030B`, `#050505`) to provide enough abyssal weight.

### 9.2 Four hue-shift models for dark materials (breaking the single dogma of "warm lights, cool darks")
If a dark material mechanically shifts its lights toward yellow ($55^\circ$), black stones and metals look "smeared with mud or mouldy". Choose one of these 4 trajectories measured from vanilla, according to the material's physical nature:

1. **Model 1: neutral-lit to cool-abyss (for deepslate `deepslate`, basalt `basalt`, dark slate-like stones)**
   * **Lights and midtones ($V \approx 30\% \sim 47\%$)**: keep **very low saturation ($S \approx 0\% \sim 6\%$ neutral cool grey / faint violet grey)** to express the cold cut faces of hard rock.
   * **Darks and deep cracks ($V \approx 14\% \sim 26\%$)**: shift toward **deep blue, indigo or deep purple ($H \approx 190^\circ \sim 285^\circ$)**, raising saturation gradually to $S \approx 15\% \sim 46\%$, so shadows are deep rather than dead grey.
2. **Model 2: cool reflected light $\to$ warm brown core $\to$ dark crimson-purple cracks (S-curve dual temperature; for blackstone `blackstone`, netherite `netherite`, mud `mud`, black basalt-like stones)**
   * **Lit areas ($V \approx 28\% \sim 52\%$)**: lean toward **cool violet grey or blue grey ($H \approx 215^\circ \sim 315^\circ$, $S \approx 3\% \sim 19\%$)**, mimicking skylight reflected in a gloomy environment.
   * **Local-colour midtones ($V \approx 15\% \sim 25\%$)**: cross the neutral zone into **warm brown, bronze or dark ochre ($H \approx 0^\circ \sim 35^\circ$)**, giving the material a warm, heavy mineral feel.
   * **Darkest cracks ($V \approx 8\% \sim 14\%$)**: converge to **deep purple-red / dark wine red ($H \approx 310^\circ \sim 360^\circ$ or $0^\circ \sim 45^\circ$, $S \approx 25\% \sim 55\%$)**.
3. **Model 3: constant high-chroma tint (rich-chroma dark; for nether bricks `nether_bricks`, dark oak `dark_oak`)**
   * When the overall mean luminance is very low ($\overline{\text{Lum}} \le 0.20$) and a clear "dark red, deep brown, deep purple" local colour is needed, the low value already tames any glare, so **keep medium-high saturation throughout ($S \approx 40\% \sim 80\%$)**, with only $\Delta H \approx 3^\circ \sim 8^\circ$ of hue adjustment; as soon as saturation drops, it turns into charcoal whose colour cannot be read.
4. **Model 4: abyssal base + inverse high-saturation fluorescent highlights (bioluminescent sculk; for sculk `sculk` and abyssal energy materials)**
   * **80%–85% of the area is a low-value deep-sea blue base** ($H \approx 200^\circ \sim 215^\circ, V \approx 9\% \sim 19\%$); **the 15%–20% lights shift toward cyan-green ($H \approx 175^\circ \sim 195^\circ$)**, and **their saturation rises inversely to $S \approx 85\% \sim 96\%$**, mimicking bioluminescence.

### 9.3 The dark-mass dominance rule and value-span calibration for dark materials
1. **Value ceiling and compressed span**:
   * The mean luminance of dark blocks must stay at $\overline{\text{Lum}} \le 0.25$; their reasonable total value span is **$\Delta\text{Lum} \approx 0.11 \sim 0.29$** (dark items $0.16 \sim 0.45$). Do not paint the lights of a dark block a glaring pale grey just to reach $\Delta\text{Lum} \ge 0.30$.
   * For dark items (e.g. `netherite_ingot`, `netherite_sword`, `coal`) in the $V < 35\%$ range, adjacent structural steps may converge to **$\Delta V \ge 3.5\%$** (with at most 3 micro-transition colours); $\Delta V \ge 8\%$ is not required.
2. **Pyramid area distribution (the 70 / 20 / 10 rule)**:
   * In very dark blocks (e.g. obsidian, coal block, sculk, blackstone), **the dark and second-dark steps must cover $65\% \sim 85\%$ of the canvas**; midtones cover $15\% \sim 25\%$; **the brightest highlight step is strictly limited to $2\% \sim 10\%$ (about $5 \sim 25\text{ px}$)**, dotted only on lit edges or crystal facet rims.

| Dark archetype | Vanilla reference textures | Mean luminance $\overline{\text{Lum}}$ | Total span $\Delta\text{Lum}$ | Hue and saturation trajectory (measured Jappa pattern) |
| :--- | :--- | :--- | :--- | :--- |
| **A. Very dark glass / crystal / pure black blocks** | `obsidian`, `coal_block` | $0.05 \sim 0.06$ | **$0.13 \sim 0.20$** | **75% of the area pressed into the very darks** ($\text{Lum} < 0.08$); lights cover only $<8\%$ of the area but open up contrast in a single step, expressing sharp facet reflections. |
| **B. Dual-temperature abyssal igneous rock / heavy metal** | `blackstone`, `netherite_block`, `mud` | $0.15 \sim 0.25$ | **$0.10 \sim 0.24$**<br>(items up to $0.45$) | **Cool-light, warm-dark S-shaped trajectory**: lit faces are low-saturation cool violet / blue grey ($215^\circ \sim 315^\circ$), midtones turn warm brown, deep cracks converge to dark red-purple ($310^\circ \sim 360^\circ$). |
| **C. Neutral-lit, cool-shadow layered rock** | `deepslate`, `deepslate_tiles`, `basalt_side` | $0.21 \sim 0.32$ | **$0.20 \sim 0.29$** | **The upper half of the ramp is desaturated** ($S \le 6\%$ pure grey) to avoid yellowing; entering the lower-half darks ($V < 28\%$) inject a cool blue / indigo tint ($S \to 15\% \sim 46\%$). |
| **D. Rich-chroma dark building materials / bioluminescence** | `nether_bricks`, `dark_oak_planks`, `sculk` | $0.09 \sim 0.19$ | **$0.11 \sim 0.21$** | Keep **medium-high saturation $S \approx 40\% \sim 80\%$** throughout to preserve the dark red / deep brown local colour, or use **a dark base with high-saturation cyan-green specks** (`sculk`). |
