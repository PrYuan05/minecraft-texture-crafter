# minecraft-texture-crafter

**English** | [繁體中文](#繁體中文)

A Minecraft **vanilla-style texture guide + automated checker** packaged as a skill for AI coding agents (Claude Code, Antigravity, or any agent that can read a `SKILL.md`).

It teaches the agent how to paint item, block and mob textures that look like they belong in vanilla Minecraft (the 1.14+ "Jappa style") and how to texture custom 3D block models without stretched or mixed-size pixels. It ships four Python tools: a checker that pulls reference textures out of your own Minecraft client JAR and audits any PNG against 18 numeric rules, a mob texture checker, a texel-density / UV checker for custom models, and a zero-overlap UV packer + scripted "Screen Space Brush" painter for new 3D models.

> Not an official Minecraft product. Not approved by or associated with Mojang or Microsoft. Contains no Minecraft assets.

## Features

- **Step 0 – Material Brief**: before painting, the agent must answer five questions — what the block/item is, its physical and surface properties, a real-world analogue (mineral, rock, tissue, artefact), a vanilla structural anchor texture, and **the style target: what it imitates** (vanilla itself, or a subject from another game / work — then source reference images, identity traits and the source palette come first, and "a fan recognises it at 1x" outranks every numeric check).
- **Step 1 – Vanilla reference extraction**: find and extract vanilla textures from a client JAR, inspect their palette and value structure, and use them as targets.
- **Step 2 – Palette building**: Watt-style hue shifting (lights +10–20° toward warm, shadows 15–30° toward cool), no pure black/white, shared darks, 80/20 complementary focus, the two-tier block palette (structural tones + micro-grain sub-tones) and a dedicated branch for dark materials (absolute chroma, four dark hue trajectories).
- **Step 3 – Techniques by material**: items and weapons (silhouette first, selective outlining / sel-out, 45° diagonal axis, centring and margins, ingot archetype, jaggie-free curves), natural blocks (pixel clusters, no orphan pixels, the 3×3 seamless four-step method), vanilla block topology (planks, bricks, chiseled, sandstone five-piece suite, ores, torus-seamless tiling), stone building families mapped onto 5 vanilla brick skeletons, recolouring pipelines and practical advice for mod projects.
- **Mobs (Technique F)**: a separate guide measured on 32 vanilla 26.3 mobs — box UV, no painted lighting or outlines (the game shades faces), 3–5 colours per material, strokes by material (fur, wool, skin, shell, feathers, jelly…), faces, layers, climate variants and an upgrade workflow.
- **Custom 3D models (Techniques G and H)**: one texel density per model (16 texels per block like vanilla, or a deliberate 32), fixing UVs instead of rescaling textures, atlas padding, painting on non-cube shapes; and for new models a pipeline that culls hidden faces, packs one UV island per face with zero overlap, shades in world space so corners stay seamless, paints details with a virtual-camera brush (back-face culling + occlusion), and renders a 6-view preview.
- **Step 4 – Verification**: backups and protection of hand-painted art, then the automated checks below.

### The checks

Textures (items and blocks) — `inspect_vanilla_texture.py`:


| # | Check | # | Check |
| :-- | :-- | :-- | :-- |
| 1 | Grayscale value span | 10 | Colours per ramp |
| 2 | Hue shifting (lightest vs darkest) | 11 | Adjacent value step ΔV (items single-tier, blocks two-tier) |
| 3 | No `#000000` / `#FFFFFF` | 12 | Relative hue shift (incl. four dark-material models) |
| 4 | Orphan pixels / cluster ratio | 13 | Desaturated midtone bridge, saturation cap |
| 5 | Top-left light source | 14 | No checkerboard dithering |
| 6 | Selective outline (items) | 15 | Items: 12–14 px centring + 1–2 px margin / Blocks: no straight torus edges > 4 px |
| 7 | 3×3 seamless tiling (blocks) | 16 | Items: no L-shaped doubled corners / Blocks: planks rows, brick offset, bevel frame, ore rim |
| 8 | 4×4 zoom-out grid effect (blocks) | 17 | Handheld: 45° axis / Chiseled: mirror symmetry / Ore: shadow under clusters |
| 9 | Power-of-two size | 18 | Blocks: anti flat-fill (top colour share, texture change rate, soft transitions) |

Models — checks 19 and 20:

| # | Check | Tool |
| :-- | :-- | :-- |
| 19 | Custom-shaped models: one texel density, no stretch / squeeze / anisotropy / UVs outside 0–16 | `inspect_model_uv.py` |
| 20 | New 3D models: zero-overlap packed UVs, 1 px gaps and edge bleed, 6-view preview reviewed by eye | `ssbrush_baker.py` |

Mobs — `inspect_mob_texture.py`: size, colour count, top-colour share, same-colour neighbours, soft / hard steps, orphan pixels, value span, plus a before / after comparison (`--compare`) for upgrades.

Thresholds were calibrated on vanilla 26.x (26.2/26.3) textures; the scripts work with any recent version's client JAR.

### `--kind` types

| `--kind` | Use for |
| :-- | :-- |
| `auto` (default) | Fully opaque → `block`, has transparency → `item` |
| `item` | Generic items (`item/generated`) |
| `handheld` | Tools and weapons (`item/handheld`) |
| `block` | Natural blocks (stone, dirt, leaves…) |
| `planks` | Planks |
| `bricks` | Bricks and tiles |
| `chiseled` | Chiseled, cut and metal blocks |
| `ore` | Ores (use with `--base <base stone>`) |

## Repository layout

```
en/minecraft-texture-crafter/      English skill
zh-TW/minecraft-texture-crafter/   Traditional Chinese skill (same structure)
  ├── SKILL.md
  ├── references/texture_art_handbook.md
  ├── references/vanilla_building_patterns.md
  ├── references/mob_texture_guide.md
  ├── scripts/inspect_vanilla_texture.py   # item / block checks (18)
  ├── scripts/inspect_mob_texture.py       # mob checks
  ├── scripts/inspect_model_uv.py          # texel density / UV checks for custom models
  └── scripts/ssbrush_baker.py             # UV packing + Screen Space Brush for new 3D models
```

The scripts are identical in both language folders; their output is bilingual (Traditional Chinese / English).

## Install

Pick **one** language folder and copy its `minecraft-texture-crafter/` directory:

- **Claude Code** – personal: `~/.claude/skills/minecraft-texture-crafter/`; per project: `<project>/.claude/skills/minecraft-texture-crafter/`
- **Antigravity** – `<project>/.agent/skills/minecraft-texture-crafter/`
- **Other agents** – put the folder anywhere and point the agent at `SKILL.md` (e.g. reference it from your `AGENTS.md` or system prompt).

```bash
git clone https://github.com/PrYuan05/minecraft-texture-crafter.git
cp -r minecraft-texture-crafter/en/minecraft-texture-crafter ~/.claude/skills/
```

## Using the script

Run from the skill folder (or use the full installed path, e.g. `.claude/skills/minecraft-texture-crafter/scripts/inspect_vanilla_texture.py`):

```bash
python -I scripts/inspect_vanilla_texture.py --search mace                         # search vanilla texture paths
python -I scripts/inspect_vanilla_texture.py item/mace.png --kind handheld          # inspect a vanilla texture
python -I scripts/inspect_vanilla_texture.py assets/<modid>/textures/item/<item>.png --kind item
python -I scripts/inspect_vanilla_texture.py my_ore.png --kind ore --base block/stone.png
python -I scripts/inspect_vanilla_texture.py --jar path/to/client.jar block/stone_bricks.png --kind bricks
MC_CLIENT_JAR=path/to/client.jar python -I scripts/inspect_vanilla_texture.py block/deepslate.png

python -I scripts/inspect_mob_texture.py my_mob.png --ref cow/cow_temperate        # mob texture, with a vanilla reference
python -I scripts/inspect_mob_texture.py new.png --compare old.png                 # mob upgrade: before / after
python -I scripts/inspect_model_uv.py                                              # all custom models (run from the mod root)
python -I scripts/inspect_model_uv.py my_machine --faces                           # one model, face by face
python -I scripts/ssbrush_baker.py demo white_model.json --out out --ppm 1 --ns <modid>   # new 3D model: packed UVs + preview
```

**Client JAR lookup order** (shared by all scripts): `--jar PATH` → `MC_CLIENT_JAR` environment variable → auto-detect, where the newest version found wins:

- Fabric Loom project cache: `.gradle/loom-cache/minecraftMaven/net/minecraft/minecraft-clientOnly-*/<ver>/*.jar` (and `minecraft-merged-*`)
- Fabric Loom global cache: `~/.gradle/caches/fabric-loom/<ver>/minecraft-client*.jar`
- NeoForge (ModDevGradle) project: `build/moddev/artifacts/minecraft-patched-<ver>.jar` (inside a git worktree the main checkout is searched too)
- NeoForm global cache: `~/.gradle/caches/neoformruntime/artifacts/minecraft_<ver>_client.jar`
- Official launcher: `.minecraft/versions/<ver>/<ver>.jar` (Windows `%APPDATA%\.minecraft`, macOS `~/Library/Application Support/minecraft`, Linux `~/.minecraft`)

Local PNG files can be checked without any JAR. The script prints an ASCII value map, an HSV palette table and the check results, and writes an audit sheet to `build/previews/texture_audit_<name>.png` (under the Gradle project root, otherwise the current directory; override with `--output`). Previews of vanilla textures contain Mojang assets — keep them local (`*.png` and `build/` are git-ignored here).

## Requirements

- Python 3.10+
- [Pillow](https://pypi.org/project/pillow/) 9.1+ (`pip install pillow`)
- [NumPy](https://pypi.org/project/numpy/) for `ssbrush_baker.py` only (`pip install numpy`)
- Your own, legally obtained Minecraft client JAR (only needed for vanilla references; never redistribute it)

## Credits

The handbook distils the teaching of these artists and tutorials (see `references/texture_art_handbook.md`):

- **Watt** – *Pixel Art Color - Creating a Palette, Hue Shifting, and Color Theory* ([`hISJ2uflVCg`](https://www.youtube.com/watch?v=hISJ2uflVCg))
- **CurseForge Academy (ft. Plantkillable**, artist of the *Supplementaries* mod) – *Learn to Texture Minecraft Items in 1 MINUTE* ([`vRl3M1NyQ5o`](https://www.youtube.com/watch?v=vRl3M1NyQ5o)) and *How to make an ACTUALLY GOOD Texture for Minecraft in 1 Minute* ([`lg9QCPKUIYE`](https://www.youtube.com/watch?v=lg9QCPKUIYE))
- **ArtsByKev** – *Seamless Texture Hack with Blockbench* ([`5asUwdkwAjk`](https://www.youtube.com/watch?v=5asUwdkwAjk))
- **MoreByKev** – *BLOCKBENCH for BEGINNERS - How to make Seamless Textures* ([`T6XJ7FZ5s_w`](https://www.youtube.com/watch?v=T6XJ7FZ5s_w))
- **Cotufa** – the numeric colour standard (colour count, relative hue shift, midtone bridge, value contrast)
- **Jappa** – the Minecraft 1.14+ vanilla art style whose geometry and topology the rules describe
- **Blockbench** – the Screen Space Brush idea that `ssbrush_baker.py` reproduces in code

All rules are paraphrased and quantified; no tutorial content or game assets are reproduced.

## Disclaimer

Not an official Minecraft product. Not approved by or associated with Mojang or Microsoft. Contains no Minecraft assets.

## Licence

[MIT](LICENSE) © 2026 PrYuan05

---

## 繁體中文

給 AI 程式代理（Claude Code、Antigravity，或任何能讀 `SKILL.md` 的代理）用的 **Minecraft 原版風格材質繪製指南＋自動檢核工具**。

它教代理怎麼畫出「看起來就像原版」（1.14+ Jappa 風格）的物品、方塊與生物貼圖，以及怎麼替自訂 3D 方塊模型上材質而不出現拉伸或大小不一的像素。附四支 Python 工具：從你自己的 Minecraft Client JAR 取出原版參考並用 18 項數值規則檢核 PNG 的檢核器、生物貼圖檢核、自訂模型的 texel 密度／UV 檢核，以及新 3D 模型的零重疊 UV 打包＋程式版「Screen Space Brush」著色器。

> 非 Minecraft 官方產品。未經 Mojang 或 Microsoft 核准，亦與其無關。不含任何 Minecraft 資源。

### 功能

- **Step 0 繪製前設定卡（Material Brief）**：動手前必須回答五題——它是什麼、物理與表面特性、現實世界的參照物（礦物、岩石、生物組織、器物）、原版結構基準貼圖，以及**要模仿什麼**（原版本身，或其他遊戲／作品的題材——後者要先附原作參考圖、列出身分特徵與原作色票，「原作玩家在 1x 認得出來」優先於所有數值檢核）。
- **Step 1 原版參考提取**：從 Client JAR 找出並提取原版貼圖，檢視色盤與明度結構，當作目標值。
- **Step 2 建構色盤**：Watt 式色相偏移（亮部往暖 +10~20°、暗部往冷 15~30°）、拒絕純黑純白、共通暗部、80/20 互補焦點、方塊雙層色階（結構主色＋微紋理副色），以及深色材質專項（絕對彩度、四種深色色相軌跡）。
- **Step 3 依材質選工法**：物品與武器（剪影優先、選擇性外框 Sel-Out、45° 對角主軸、置中留白、金屬錠原型、無鋸齒曲線）、自然方塊（像素簇、消滅孤兒像素、3×3 無縫四部曲）、原版方塊拓撲（木板、磚、雕紋、砂岩五件套、礦石、環面無縫）、對應到 5 種原版磚形骨架的石材建材家族、重新上色管線，以及模組專案的實務建議。
- **生物（工法 F）**：獨立專欄，以原版 26.3 的 32 張生物量測校準——box UV、不畫光源與外框（遊戲替每一面打光）、每種材質 3~5 色、依材質的筆法（短毛、羊毛、皮膚、甲殼、羽毛、果凍…）、臉、圖層、氣候變體與升級流程。
- **自訂 3D 模型（工法 G、H）**：每個模型只用一種 texel 密度（和原版一樣 16 texel／格，或刻意統一 32）、修 UV 而不是縮放貼圖、圖集間距、在非立方體上著色；新模型則走一條管線：剔除被貼住的面、每面一塊零重疊 UV、用世界座標著色讓轉角無縫、用虛擬相機筆刷（背向剔除＋遮蔽）畫細節，並輸出 6 視角預覽。
- **Step 4 驗證**：備份與保護手繪貼圖，再跑下列自動檢核。

### 檢核項目

貼圖（物品與方塊）——`inspect_vanilla_texture.py`：


| # | 檢核 | # | 檢核 |
| :-- | :-- | :-- | :-- |
| 1 | 灰階明度跨度 | 10 | 每條色階的色數 |
| 2 | 色相偏移（最亮 vs 最暗） | 11 | 相鄰色階明度差 ΔV（物品單層、方塊雙層） |
| 3 | 拒絕 `#000000`／`#FFFFFF` | 12 | 相對色相偏移（含四種深色模型） |
| 4 | 孤兒像素／像素簇比例 | 13 | 低飽和中間調橋接、飽和度上限 |
| 5 | 左上角光源 | 14 | 禁止棋盤格混色 |
| 6 | 選擇性外框（物品） | 15 | 物品：置中 12~14 px＋留白 1~2 px／方塊：無超過 4 px 的環面直線 |
| 7 | 3×3 無縫平鋪（方塊） | 16 | 物品：無 L 形雙角／方塊：木板 4 列、磚錯縫、斜面外框、礦石外圍 |
| 8 | 4×4 遠景網格效應（方塊） | 17 | 手持：45° 主軸／雕紋：鏡像對稱／礦石：礦簇下方陰影 |
| 9 | 2 的次方尺寸 | 18 | 方塊：反平塗（單色佔比、紋理變化率、柔和過渡） |

模型——第 19、20 項：

| # | 檢核 | 工具 |
| :-- | :-- | :-- |
| 19 | 自訂形狀模型：texel 密度統一，無拉伸／擠壓／不等比／超出 0~16 | `inspect_model_uv.py` |
| 20 | 新 3D 模型：零重疊 UV、1 px 間距與 edge bleed、親自看過 6 視角預覽 | `ssbrush_baker.py` |

生物——`inspect_mob_texture.py`：尺寸、色數、最大單色、同色相鄰、柔和／硬跳、孤兒像素、明度跨度，升級時再加前後比對（`--compare`）。

門檻以原版 26.x（26.2／26.3）貼圖校準，腳本可搭配任何近期版本的 Client JAR。

### `--kind` 類型

| `--kind` | 用途 |
| :-- | :-- |
| `auto`（預設） | 滿版 → `block`，有透明 → `item` |
| `item` | 一般物品（`item/generated`） |
| `handheld` | 手持工具與武器（`item/handheld`） |
| `block` | 自然方塊（石頭、泥土、樹葉…） |
| `planks` | 木板 |
| `bricks` | 磚與瓷磚 |
| `chiseled` | 雕紋、切製與金屬方塊 |
| `ore` | 礦石（搭配 `--base <原石>`） |

### 安裝

挑**一種**語言資料夾，複製其中的 `minecraft-texture-crafter/`：

- **Claude Code**：個人 `~/.claude/skills/minecraft-texture-crafter/`；專案 `<專案>/.claude/skills/minecraft-texture-crafter/`
- **Antigravity**：`<專案>/.agent/skills/minecraft-texture-crafter/`
- **其他代理**：資料夾放哪都行，讓代理讀 `SKILL.md`（例如在 `AGENTS.md` 或系統提示裡引用）。

```bash
git clone https://github.com/PrYuan05/minecraft-texture-crafter.git
cp -r minecraft-texture-crafter/zh-TW/minecraft-texture-crafter ~/.claude/skills/
```

### 腳本用法

在 Skill 資料夾內執行（或用安裝後的完整路徑，如 `.claude/skills/minecraft-texture-crafter/scripts/inspect_vanilla_texture.py`）：

```bash
python -I scripts/inspect_vanilla_texture.py --search mace                         # 搜尋原版貼圖路徑
python -I scripts/inspect_vanilla_texture.py item/mace.png --kind handheld          # 檢視原版貼圖
python -I scripts/inspect_vanilla_texture.py assets/<modid>/textures/item/<item>.png --kind item
python -I scripts/inspect_vanilla_texture.py my_ore.png --kind ore --base block/stone.png
python -I scripts/inspect_vanilla_texture.py --jar path/to/client.jar block/stone_bricks.png --kind bricks
MC_CLIENT_JAR=path/to/client.jar python -I scripts/inspect_vanilla_texture.py block/deepslate.png

python -I scripts/inspect_mob_texture.py my_mob.png --ref cow/cow_temperate        # 生物貼圖，並排原版參考
python -I scripts/inspect_mob_texture.py new.png --compare old.png                 # 生物升級前後比對
python -I scripts/inspect_model_uv.py                                              # 全部自訂模型（在模組根目錄執行）
python -I scripts/inspect_model_uv.py my_machine --faces                           # 單一模型逐面
python -I scripts/ssbrush_baker.py demo white_model.json --out out --ppm 1 --ns <modid>   # 新 3D 模型：UV 打包＋預覽
```

兩個語言資料夾的腳本內容相同，輸出為繁中／英文雙語。

**Client JAR 尋找順序**（所有腳本共用）：`--jar PATH` → 環境變數 `MC_CLIENT_JAR` → 自動偵測（取版本號最新者）：

- Fabric Loom 專案快取：`.gradle/loom-cache/minecraftMaven/net/minecraft/minecraft-clientOnly-*/<版本>/*.jar`（及 `minecraft-merged-*`）
- Fabric Loom 全域快取：`~/.gradle/caches/fabric-loom/<版本>/minecraft-client*.jar`
- NeoForge（ModDevGradle）專案：`build/moddev/artifacts/minecraft-patched-<版本>.jar`（在 git worktree 裡也會找主工作目錄）
- NeoForm 全域快取：`~/.gradle/caches/neoformruntime/artifacts/minecraft_<版本>_client.jar`
- 官方啟動器：`.minecraft/versions/<版本>/<版本>.jar`（Windows `%APPDATA%\.minecraft`、macOS `~/Library/Application Support/minecraft`、Linux `~/.minecraft`）

只檢核本地 PNG 時不需要 JAR。腳本會印出 ASCII 明度圖、HSV 色盤表與檢核結果，並把檢核圖寫到 `build/previews/texture_audit_<名稱>.png`（Gradle 專案根目錄下，否則為目前目錄；可用 `--output` 改）。原版貼圖的預覽圖含 Mojang 的資源，只留在本機（本 repo 已在 `.gitignore` 忽略 `*.png` 與 `build/`）。

### 需求

- Python 3.10+
- [Pillow](https://pypi.org/project/pillow/) 9.1+（`pip install pillow`）
- [NumPy](https://pypi.org/project/numpy/)，只有 `ssbrush_baker.py` 需要（`pip install numpy`）
- 你自己合法取得的 Minecraft Client JAR（只有參考原版時需要；請勿散布）

### 致謝

手冊整理自以下藝術家與教學（見 `references/texture_art_handbook.md`）：

- **Watt**：*Pixel Art Color - Creating a Palette, Hue Shifting, and Color Theory*（[`hISJ2uflVCg`](https://www.youtube.com/watch?v=hISJ2uflVCg)）
- **CurseForge Academy（ft. Plantkillable**，《Supplementaries》模組美術）：*Learn to Texture Minecraft Items in 1 MINUTE*（[`vRl3M1NyQ5o`](https://www.youtube.com/watch?v=vRl3M1NyQ5o)）、*How to make an ACTUALLY GOOD Texture for Minecraft in 1 Minute*（[`lg9QCPKUIYE`](https://www.youtube.com/watch?v=lg9QCPKUIYE)）
- **ArtsByKev**：*Seamless Texture Hack with Blockbench*（[`5asUwdkwAjk`](https://www.youtube.com/watch?v=5asUwdkwAjk)）
- **MoreByKev**：*BLOCKBENCH for BEGINNERS - How to make Seamless Textures*（[`T6XJ7FZ5s_w`](https://www.youtube.com/watch?v=T6XJ7FZ5s_w)）
- **Cotufa**：數值化色彩規範（色階數、相對色相偏移、中間調橋接、明度差）
- **Jappa**：規則所描述的 Minecraft 1.14+ 原版美術風格
- **Blockbench**：`ssbrush_baker.py` 以程式重現的 Screen Space Brush 概念

所有規則皆為改寫與量化整理，未重製任何教學內容或遊戲資源。

### 免責聲明

Not an official Minecraft product. Not approved by or associated with Mojang or Microsoft. Contains no Minecraft assets.
（非 Minecraft 官方產品。未經 Mojang 或 Microsoft 核准，亦與其無關。不含任何 Minecraft 資源。）

### 授權

[MIT](LICENSE) © 2026 PrYuan05
