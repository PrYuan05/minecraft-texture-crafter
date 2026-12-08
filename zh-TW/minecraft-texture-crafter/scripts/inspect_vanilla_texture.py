#!/usr/bin/env python3
"""
inspect_vanilla_texture.py
==========================
Minecraft 原版材質提取、結構剖析與「繪師隨身 8 點檢核表」自動化審核工具。
Vanilla Minecraft texture extractor, structure analyser and automated checker
(the "Texture Artist's 8-point checklist" plus 10 advanced vanilla-style rules).

功能 / Features:
1. 找到 Minecraft Client JAR（優先順序：--jar > 環境變數 MC_CLIENT_JAR > 自動偵測）。
   Locate a Minecraft client JAR (priority: --jar > MC_CLIENT_JAR env var > auto-detect).
   自動偵測 / Auto-detect (newest version wins):
   - Fabric Loom 專案快取 / project Loom cache:
     .gradle/loom-cache/minecraftMaven/net/minecraft/minecraft-clientOnly-*/<ver>/*.jar（及 minecraft-merged-*）
   - Fabric Loom 全域快取 / global Loom cache: ~/.gradle/caches/fabric-loom/<ver>/minecraft-client*.jar
   - NeoForge ModDevGradle 專案 / project: build/moddev/artifacts/minecraft-patched-<ver>.jar
     （在 git worktree 裡也會找主工作目錄 / also checks the main checkout inside a git worktree）
   - NeoForm 全域快取 / global NeoForm cache: ~/.gradle/caches/neoformruntime/artifacts/minecraft_<ver>_client.jar
   - 官方啟動器 / official launcher: .minecraft/versions/<ver>/<ver>.jar
     (Windows %APPDATA%\\.minecraft, macOS ~/Library/Application Support/minecraft, Linux ~/.minecraft)
2. 支援搜尋 (`--search <keyword>`) 或提取原版材質（例如 `item/mace.png`、`block/deepslate.png`）。
   Search (`--search`) or extract vanilla textures (e.g. `item/mace.png`, `block/deepslate.png`).
3. 對任意原版或自訂材質執行 8 點基本檢核 / 8 basic checks on any vanilla or custom texture:
   - [1] 灰階結構測試 (Grayscale Value Contrast Test)
   - [2] 色相偏移軌跡分析 (HSV Hue Shifting Curve)
   - [3] 純黑 (#000000) / 純白 (#FFFFFF) 違規掃描
   - [4] 孤兒像素偵測 (Orphan Pixels Detection & Cluster Ratio)
   - [5] 左上角光源分佈檢測 (Top-Left vs Bottom-Right Luminance Delta)
   - [6] 選擇性外框檢測 (Selective Outlining / Sel-Out Analysis)
   - [7] 3x3 無縫平鋪邊界連續性預覽 (3x3 Seamless Tiling Preview)
   - [8] 4x4 遠景網格效應測試 (Zoom-Out Grid Effect Preview)
4. 進階規則檢核（Cotufa + Jappa 原版標準，依 --kind 選擇）/ Advanced rules (selected by --kind):
   - [9] 2 的次方尺寸  [10] 每條色階組的色數（物品 4~7、方塊雙層色階 4~8）  [11] 相鄰色階明度差（物品 ≥8%；方塊雙層架構允許 1~4 處微紋理副色）
   - [12] 相對色相偏移（亮部往暖 +10~20°、暗部往冷 15~30°）  [13] 低飽和中間調橋接、飽和度上限  [14] 棋盤格混色
   - 物品：[15] 置中範圍 12~14 px 與 1~2 px 留白  [16] L 形雙角  [17] 45° 對角主軸（handheld）
   - 方塊：[15] 環面長直線 > 4 px  [16]/[17] 木板 4 列、磚塊錯縫、雕紋斜面外框與鏡像對稱、礦石外圍保留原石與礦簇陰影
   - 方塊：[18] 表面微紋理與色階過渡檢核（反 AI 平塗塑膠感：單色佔比 ≤55%、紋理變化率 ≥45%、柔和微過渡 ≥20%）
5. 自動輸出放大檢核圖至 `build/previews/texture_audit_<name>.png`（相對於專案根目錄或目前目錄）。
   Writes a zoomed audit sheet to `build/previews/texture_audit_<name>.png` (under the project root or cwd).

門檻以原版 26.x（26.2／26.3）貼圖校準，適用於任何近期版本的 Client JAR。
Thresholds were calibrated on vanilla 26.x (26.2/26.3) textures; any recent client jar works.

用法範例 / Examples (run from the skill folder, or use the full installed path,
e.g. .claude/skills/minecraft-texture-crafter/scripts/inspect_vanilla_texture.py):
  python -I scripts/inspect_vanilla_texture.py --search mace
  python -I scripts/inspect_vanilla_texture.py item/mace.png assets/<modid>/textures/item/<item>.png --kind handheld
  python -I scripts/inspect_vanilla_texture.py block/iron_ore.png --kind ore --base block/stone.png
  python -I scripts/inspect_vanilla_texture.py --jar path/to/client.jar block/stone_bricks.png --kind bricks
  MC_CLIENT_JAR=path/to/client.jar python -I scripts/inspect_vanilla_texture.py block/deepslate.png
"""

from __future__ import annotations

import argparse
import colorsys
import io
import math
import os
import re
import sys
import zipfile
from collections import Counter
from pathlib import Path
from typing import Iterable

from PIL import Image, ImageDraw

ASCII_RAMP = " .:-=+*#%@"


PROJECT_MARKERS = ("build.gradle", "settings.gradle", "build.gradle.kts", "settings.gradle.kts")


def find_project_root() -> Path:
    """Gradle 專案根目錄（先從目前目錄往上找，再從腳本位置往上找），找不到就用目前目錄。
    Gradle project root (searched upward from the cwd, then from the script location); falls back to the cwd."""
    cwd = Path.cwd().resolve()
    here = Path(__file__).resolve()
    for start in (cwd, here):
        for parent in [start] + list(start.parents):
            if any((parent / m).exists() for m in PROJECT_MARKERS):
                return parent
    return cwd


def _version_key(ver: str) -> tuple:
    """版本號排序鍵（數字比較：26.3 > 26.2 > 1.21.5；正式版 > 同號的 pre/rc/snapshot）。
    Numeric version sort key (26.3 > 26.2 > 1.21.5; a release beats a pre-release of the same number)."""
    if re.match(r"^\d{2}w\d{2}[a-z]$", ver):       # 舊式每週快照 / old weekly snapshot (e.g. 24w10a)
        return ((0, 0, 0, 0), 0, ver)
    m = re.match(r"^(\d+(?:\.\d+)*)(.*)$", ver)
    if not m:
        return ((), 0, ver)
    nums = tuple(int(n) for n in m.group(1).split("."))
    nums = nums + (0,) * (4 - len(nums)) if len(nums) < 4 else nums
    return (nums, 0 if m.group(2) else 1, ver)


def _launcher_dirs() -> list[Path]:
    dirs: list[Path] = []
    appdata = os.environ.get("APPDATA")
    if appdata:
        dirs.append(Path(appdata) / ".minecraft")                                  # Windows
    home = Path.home()
    dirs.append(home / "Library" / "Application Support" / "minecraft")             # macOS
    dirs.append(home / ".minecraft")                                                # Linux
    return dirs


def _neoforge_mc_version(ver: str) -> str:
    """NeoForge 版本號 → Minecraft 版本（26.3.0.118 → 26.3；21.1.77 → 1.21.1），讓排序和其他來源一致。
    NeoForge version → Minecraft version (26.3.0.118 → 26.3; 21.1.77 → 1.21.1) so it sorts like the other sources."""
    m = re.match(r"^(\d+)\.(\d+)\.(\d+)", ver)
    if not m:
        return ver
    major, minor, patch = (int(g) for g in m.groups())
    if major >= 26:
        return f"{major}.{minor}" + (f".{patch}" if patch else "")
    return f"1.{major}" + (f".{minor}" if minor else "")


def _main_worktree(root: Path) -> Path | None:
    """在 git worktree 裡時回傳主工作目錄（建置產物通常只在那裡）。
    Inside a git worktree, return the main checkout (build outputs usually live only there)."""
    git = root / ".git"
    if not git.is_file():
        return None
    try:
        line = git.read_text(encoding="utf-8").strip()
    except OSError:
        return None
    if not line.startswith("gitdir:"):
        return None
    gitdir = Path(line[len("gitdir:"):].strip())
    if not gitdir.is_absolute():
        gitdir = (root / gitdir).resolve()
    # <main>/.git/worktrees/<name>
    if gitdir.parent.name == "worktrees" and gitdir.parent.parent.name == ".git":
        return gitdir.parent.parent.parent
    return None


def _jar_candidates(root: Path) -> list[tuple[str, int, Path]]:
    """(版本, 來源優先序, 路徑)；來源優先序越小越優先（同版本時）。"""
    found: list[tuple[str, int, Path]] = []
    roots = []
    for r in (root, Path.cwd().resolve(), _main_worktree(root)):
        if r is not None and r not in roots:
            roots.append(r)
    for r in roots:
        # NeoForge ModDevGradle：build/moddev/artifacts/minecraft-patched-<版本>.jar（含原版 assets）
        moddev = r / "build" / "moddev" / "artifacts"
        if moddev.is_dir():
            for jar in moddev.glob("minecraft-patched-*.jar"):
                if jar.is_file() and not jar.name.endswith(("-sources.jar", "-javadoc.jar")):
                    found.append((_neoforge_mc_version(jar.stem[len("minecraft-patched-"):]), 6, jar))
        maven = r / ".gradle" / "loom-cache" / "minecraftMaven" / "net" / "minecraft"
        if maven.is_dir():
            for prio, prefix in ((0, "minecraft-clientOnly-"), (1, "minecraft-merged-")):
                for jar in maven.glob(f"{prefix}*/*/{prefix}*.jar"):
                    if jar.is_file() and not jar.name.endswith(("-sources.jar", "-javadoc.jar")):
                        found.append((jar.parent.name, prio, jar))

    gradle_home = Path(os.environ["GRADLE_USER_HOME"]) if os.environ.get("GRADLE_USER_HOME") else Path.home() / ".gradle"
    loom = gradle_home / "caches" / "fabric-loom"
    if loom.is_dir():
        for vdir in loom.iterdir():
            if vdir.is_dir():
                for prio, name in ((2, "minecraft-client-only.jar"), (3, "minecraft-client.jar")):
                    jar = vdir / name
                    if jar.is_file():
                        found.append((vdir.name, prio, jar))
                for jar in sorted(vdir.glob("minecraft-client*.jar")):
                    if jar.is_file() and jar.name not in ("minecraft-client-only.jar", "minecraft-client.jar"):
                        found.append((vdir.name, 4, jar))

    # NeoForge / NeoForm 全域快取 / global NeoForm cache: minecraft_<ver>_client.jar
    neoform = gradle_home / "caches" / "neoformruntime" / "artifacts"
    if neoform.is_dir():
        for jar in neoform.glob("minecraft_*_client.jar"):
            if jar.is_file():
                found.append((jar.stem[len("minecraft_"):-len("_client")], 7, jar))

    for mc in _launcher_dirs():
        versions = mc / "versions"
        if versions.is_dir():
            for vdir in versions.iterdir():
                jar = vdir / f"{vdir.name}.jar"
                if jar.is_file():
                    found.append((vdir.name, 5, jar))
    return found


def find_vanilla_client_jar(root: Path, explicit: str | None = None) -> tuple[Path | None, str]:
    """找原版 Client JAR。回傳 (路徑, 來源說明)。優先順序：--jar > MC_CLIENT_JAR > 自動偵測（最新版本）。
    Locate the vanilla client JAR. Returns (path, source). Priority: --jar > MC_CLIENT_JAR > auto-detect (newest)."""
    if explicit:
        p = Path(explicit).expanduser()
        if not p.is_file():
            raise FileNotFoundError(f"--jar 指定的檔案不存在 / --jar file not found: {p}")
        return p, "--jar"
    env = os.environ.get("MC_CLIENT_JAR")
    if env:
        p = Path(env).expanduser()
        if not p.is_file():
            raise FileNotFoundError(f"MC_CLIENT_JAR 指向的檔案不存在 / MC_CLIENT_JAR file not found: {p}")
        return p, "MC_CLIENT_JAR"
    cands = _jar_candidates(root)
    if not cands:
        return None, ""
    cands.sort(key=lambda c: (_version_key(c[0]), -c[1]), reverse=True)
    ver, _, jar = cands[0]
    return jar, f"auto-detect, version {ver}"


NO_JAR_HELP = (
    "未找到 Minecraft Client JAR。請用 --jar <路徑> 或環境變數 MC_CLIENT_JAR 指定你自己合法取得的 client jar\n"
    "（例如官方啟動器的 .minecraft/versions/<版本>/<版本>.jar、Fabric Loom 快取裡的 minecraft-clientOnly-*.jar，\n"
    "或 NeoForge 專案 build/moddev/artifacts/ 裡的 minecraft-patched-*.jar）。\n"
    "No Minecraft client JAR found. Pass --jar <path> or set the MC_CLIENT_JAR environment variable to your own,\n"
    "legally obtained client jar (e.g. the launcher's .minecraft/versions/<version>/<version>.jar, a Fabric Loom\n"
    "cache jar such as minecraft-clientOnly-*.jar, or a NeoForge project's build/moddev/artifacts/minecraft-patched-*.jar).\n"
    "Local PNG files can still be checked without a jar."
)


def rgb_to_hsv_deg(r: int, g: int, b: int) -> tuple[float, float, float]:
    h, s, v = colorsys.rgb_to_hsv(r / 255.0, g / 255.0, b / 255.0)
    return h * 360.0, s * 100.0, v * 100.0


def luminance(r: int, g: int, b: int) -> float:
    return (0.299 * r + 0.587 * g + 0.114 * b) / 255.0


def load_target_image(spec: str, root: Path, jar_path: Path | None) -> tuple[str, Image.Image]:
    """Load an image either from disk path or from the vanilla Minecraft client JAR."""
    candidate_path = Path(spec).expanduser()
    tries = [candidate_path] if candidate_path.is_absolute() else [Path.cwd() / candidate_path, root / candidate_path]
    for cand in tries:
        if cand.is_file():
            return cand.name, Image.open(cand).convert("RGBA")

    if jar_path is None:
        raise FileNotFoundError(f"找不到檔案 '{spec}'，且未偵測到原版 Minecraft Client JAR。\n"
                                f"File '{spec}' not found and no vanilla client JAR is available.\n\n" + NO_JAR_HELP)

    normalized = spec.strip().lstrip("/").replace("\\", "/")
    if not normalized.endswith(".png"):
        normalized += ".png"

    jar_candidates = [
        normalized,
        f"assets/minecraft/textures/{normalized}",
        f"assets/minecraft/{normalized}",
    ]
    with zipfile.ZipFile(jar_path, "r") as zf:
        names = set(zf.namelist())
        for jc in jar_candidates:
            if jc in names:
                data = zf.read(jc)
                label = f"vanilla:{jc.replace('assets/minecraft/textures/', '')}"
                return label, Image.open(io.BytesIO(data)).convert("RGBA")

        # Fallback suffix search
        matches = [n for n in names if n.startswith("assets/minecraft/textures/") and n.endswith(normalized)]
        if matches:
            chosen = sorted(matches)[0]
            data = zf.read(chosen)
            label = f"vanilla:{chosen.replace('assets/minecraft/textures/', '')}"
            return label, Image.open(io.BytesIO(data)).convert("RGBA")

    raise FileNotFoundError(f"在檔案系統與原版 JAR ({jar_path.name}) 中皆找不到材質：{spec}\n"
                            f"Texture not found on disk or in the vanilla JAR ({jar_path.name}): {spec}")


def analyze_texture(label: str, img: Image.Image) -> dict:
    """Run the 8-point Texture Artist's Checklist analysis on the first frame (top square) of a texture."""
    w, h = img.size
    frame_h = w if (h > w and h % w == 0) else h
    frame = img.crop((0, 0, w, frame_h))
    px = frame.load()

    opaque_pixels: list[tuple[int, int, int, int, int]] = []  # (x, y, r, g, b)
    palette_counter: Counter[tuple[int, int, int]] = Counter()
    pure_black_coords: list[tuple[int, int]] = []
    pure_white_coords: list[tuple[int, int]] = []

    for y in range(frame_h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a < 16:
                continue
            opaque_pixels.append((x, y, r, g, b))
            palette_counter[(r, g, b)] += 1
            if (r, g, b) == (0, 0, 0):
                pure_black_coords.append((x, y))
            elif (r, g, b) == (255, 255, 255):
                pure_white_coords.append((x, y))

    total_opaque = len(opaque_pixels)
    is_full_block = total_opaque == (w * frame_h)

    # Sort palette from brightest (highest Value/Luminance) to darkest
    palette_sorted = sorted(
        palette_counter.items(),
        key=lambda kv: (luminance(*kv[0]), kv[0][0], kv[0][1], kv[0][2]),
        reverse=True,
    )

    # [Check 1] Value range (Grayscale contrast)
    lums = [luminance(r, g, b) for _, _, r, g, b in opaque_pixels] or [0.0]
    min_lum, max_lum = min(lums), max(lums)
    lum_span = max_lum - min_lum

    # [Check 4] Orphan pixel detection (8-neighborhood exact color or close luminance within 0.06)
    orphan_coords: list[tuple[int, int]] = []
    neighbors_8 = [
        (-1, -1), (0, -1), (1, -1),
        (-1, 0),           (1, 0),
        (-1, 1),  (0, 1),  (1, 1),
    ]
    for x, y, r, g, b in opaque_pixels:
        same_neighbors = 0
        for dx, dy in neighbors_8:
            nx = (x + dx) % w if is_full_block else (x + dx)
            ny = (y + dy) % frame_h if is_full_block else (y + dy)
            if 0 <= nx < w and 0 <= ny < frame_h:
                nr, ng, nb, na = px[nx, ny]
                if na >= 16:
                    if (nr, ng, nb) == (r, g, b) or abs(luminance(nr, ng, nb) - luminance(r, g, b)) < 0.055:
                        same_neighbors += 1
        if same_neighbors == 0:
            orphan_coords.append((x, y))

    # [Check 5 & 6] Outline & Top-Left lighting analysis
    outline_top_left_lums: list[float] = []
    outline_bottom_right_lums: list[float] = []
    interior_top_left_lums: list[float] = []
    interior_bottom_right_lums: list[float] = []

    if opaque_pixels:
        cx = sum(x for x, _, _, _, _ in opaque_pixels) / total_opaque
        cy = sum(y for _, y, _, _, _ in opaque_pixels) / total_opaque
    else:
        cx, cy = w / 2.0, frame_h / 2.0

    for x, y, r, g, b in opaque_pixels:
        lum = luminance(r, g, b)
        is_edge = False
        for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            nx, ny = x + dx, y + dy
            if not (0 <= nx < w and 0 <= ny < frame_h) or px[nx, ny][3] < 16:
                is_edge = True
                break
        is_tl = (x - cx) + (y - cy) <= 0
        if is_edge and not is_full_block:
            if is_tl:
                outline_top_left_lums.append(lum)
            else:
                outline_bottom_right_lums.append(lum)
        else:
            if is_tl:
                interior_top_left_lums.append(lum)
            else:
                interior_bottom_right_lums.append(lum)

    # [Check 7] Seamless border jump score (for full blocks)
    border_diff_h = 0.0
    border_diff_v = 0.0
    if is_full_block and w >= 2 and frame_h >= 2:
        diffs_h = [
            abs(luminance(*px[w - 1, y][:3]) - luminance(*px[0, y][:3]))
            for y in range(frame_h)
        ]
        diffs_v = [
            abs(luminance(*px[x, frame_h - 1][:3]) - luminance(*px[x, 0][:3]))
            for x in range(w)
        ]
        border_diff_h = sum(diffs_h) / len(diffs_h)
        border_diff_v = sum(diffs_v) / len(diffs_v)

    return {
        "label": label,
        "size": (w, h),
        "frame_size": (w, frame_h),
        "frame": frame,
        "total_opaque": total_opaque,
        "is_full_block": is_full_block,
        "palette_sorted": palette_sorted,
        "min_lum": min_lum,
        "max_lum": max_lum,
        "lum_span": lum_span,
        "pure_black_coords": pure_black_coords,
        "pure_white_coords": pure_white_coords,
        "orphan_coords": orphan_coords,
        "outline_tl_lum": sum(outline_top_left_lums) / len(outline_top_left_lums) if outline_top_left_lums else None,
        "outline_br_lum": sum(outline_bottom_right_lums) / len(outline_bottom_right_lums) if outline_bottom_right_lums else None,
        "interior_tl_lum": sum(interior_top_left_lums) / len(interior_top_left_lums) if interior_top_left_lums else 0.0,
        "interior_br_lum": sum(interior_bottom_right_lums) / len(interior_bottom_right_lums) if interior_bottom_right_lums else 0.0,
        "border_diff_h": border_diff_h,
        "border_diff_v": border_diff_v,
    }


# =====================================================================================================================
# 進階規則檢核（Cotufa + Jappa 原版標準，SKILL.md 第 2.4 節、第 3 步 A／B 拓撲、第 4 步 9~16 項）
# =====================================================================================================================
KINDS = ("auto", "block", "item", "handheld", "planks", "bricks", "chiseled", "ore")
WARM_HUE, COOL_HUE = 55.0, 240.0       # 亮部往黃、暗部往藍紫（含深紅也算冷暗：見 _toward_cool）


def _hue_dist(a: float, b: float) -> float:
    d = abs(a - b) % 360.0
    return min(d, 360.0 - d)


def _toward(h_from: float, h_to: float, target: float) -> float:
    """h_from -> h_to 往 target 靠近了幾度（正 = 靠近，負 = 遠離）。"""
    return _hue_dist(h_from, target) - _hue_dist(h_to, target)


def _toward_cool(h_base: float, h_shadow: float) -> float:
    """暗部往冷色（藍紫 240°）或深紅紫（330°）靠近的度數，取較大者（Cotufa：shadow 偏 blue / purple / crimson）。"""
    return max(_toward(h_base, h_shadow, COOL_HUE), _toward(h_base, h_shadow, 300.0))


def chroma_pct(r: int, g: int, b: int) -> float:
    """計算絕對彩度 (Absolute Chroma %)，解決極暗區 (V < 20%) HSV 飽和度因整數除以小分母而暴衝失真的問題。"""
    return (max(r, g, b) - min(r, g, b)) / 255.0 * 100.0

def is_dark_palette(palette: list[tuple[tuple[int, int, int], int]]) -> bool:
    """判斷是否為深色系材質（加權平均明度 Lum <= 0.25 或平均 V <= 32%）。"""
    total = sum(c for _, c in palette) or 1
    mean_lum = sum(luminance(*rgb) * c for rgb, c in palette) / total
    mean_v = sum(rgb_to_hsv_deg(*rgb)[2] * c for rgb, c in palette) / total
    return mean_lum <= 0.25 or mean_v <= 32.0

def material_groups(palette: list[tuple[tuple[int, int, int], int]]) -> list[list[tuple[tuple[int, int, int], int]]]:
    """把色盤分成「材質色階組」：
    - 一般材質：低飽和（S < 12%）一組；其餘依色相排序後串連，相鄰色相差 ≤ 25° 歸為同一條 ramp。
    - 深色材質 (is_dark_palette)：當 V < 25% 且絕對彩度 C < 6.0% 時視為微色偏暗灰；色相容許度放寬至 42°，
      且若整張圖色數 <= 10、無兩個以上獨立大面積高彩度群，自動將冷亮暖暗 S 型跨色相色階（如 blackstone, basalt, netherite）聚合成單一主色階組。"""
    total_px = sum(c for _, c in palette) or 1
    dark_mode = is_dark_palette(palette)

    gray = []
    chroma = []
    for rgb, c in palette:
        h, s, v = rgb_to_hsv_deg(*rgb)
        ch = chroma_pct(*rgb)
        if s < 12.0 or (v < 25.0 and ch < 6.0):
            gray.append((rgb, c))
        else:
            chroma.append((rgb, c))

    chroma.sort(key=lambda kv: rgb_to_hsv_deg(*kv[0])[0])
    hue_tol = 42.0 if dark_mode else 25.0
    groups: list[list] = []
    for rgb, c in chroma:
        hue = rgb_to_hsv_deg(*rgb)[0]
        if groups and _hue_dist(hue, rgb_to_hsv_deg(*groups[-1][-1][0])[0]) <= hue_tol:
            groups[-1].append((rgb, c))
        else:
            groups.append([(rgb, c)])
    if len(groups) > 1 and _hue_dist(rgb_to_hsv_deg(*groups[0][0][0])[0], rgb_to_hsv_deg(*groups[-1][-1][0])[0]) <= hue_tol:
        groups[0] = groups.pop() + groups[0]      # 色環頭尾（紅色 0°／360°）相接

    if dark_mode and len(palette) <= 10:
        strong_chroma_groups = [
            g for g in groups
            if len(g) >= 3 and sum(c for _, c in g) >= total_px * 0.25
            and max(chroma_pct(*rgb) for rgb, _ in g) >= 18.0
        ]
        if len(strong_chroma_groups) <= 1:
            return [sorted(list(palette), key=lambda kv: luminance(*kv[0]), reverse=True)]

    if gray:
        groups.append(gray)
    return sorted(groups, key=lambda g: -sum(c for _, c in g))


def _value_levels(group) -> list[float]:
    """一組色階的明度層（HSV V %），相差 < 2% 的視為同一層。"""
    vs = sorted({round(rgb_to_hsv_deg(*rgb)[2], 1) for rgb, _ in group}, reverse=True)
    levels: list[float] = []
    for v in vs:
        if not levels or levels[-1] - v >= 2.0:
            levels.append(v)
    return levels


def advanced_checks(info: dict, kind: str, base: Image.Image | None) -> list[tuple[str, str, str]]:
    """回傳 [(編號與名稱, 狀態 ✅/⚠️/ℹ️, 說明)]。"""
    frame: Image.Image = info["frame"]
    w, h = info["frame_size"]
    px = frame.load()
    full = info["is_full_block"]
    if kind == "auto":
        kind = "block" if full else "item"
    is_item = kind in ("item", "handheld")
    out: list[tuple[str, str, str]] = []
    opaque = lambda x, y: 0 <= x < w and 0 <= y < h and px[x, y][3] >= 16

    # [9] 尺寸：2 的次方（非 2 的次方會讓整個方塊圖集的 mipmap 降級）
    pow2 = lambda n: n > 0 and (n & (n - 1)) == 0
    sw, sh = info["size"]
    ok = pow2(w) and pow2(sh if sh == w else w) and (sh % w == 0)
    out.append(("[9] 2 的次方尺寸 / Power-of-two size", "✅" if ok else "⚠️",
                f"{sw}x{sh}" + ("" if ok else "：方塊貼圖請用 16／32／64，動畫貼圖高度要是寬度的整數倍")))

    # 計算加權平均明度，啟動深色材質校準模式 (Dark-Material Calibration)
    total_px = max(1, info["total_opaque"])
    mean_lum = sum(luminance(*rgb) * c for rgb, c in info["palette_sorted"]) / total_px
    dark_mode = is_dark_palette(info["palette_sorted"])

    # [10] 每條 ramp 的色階數：物品 3~7 (深色至 8)、方塊雙層架構 4~8 (深色複合雙色溫至 9)
    groups = material_groups(info["palette_sorted"])
    limit_lo, limit_hi = (3, 8 if dark_mode else 7) if is_item else (4, 9 if dark_mode else 8)
    counts = [len(_value_levels(g)) for g in groups if sum(c for _, c in g) >= max(4, info["total_opaque"] * 0.04)]
    bad = [c for c in counts if c > limit_hi]
    out.append(("[10] 每條色階組的色數 / Colours per ramp", "✅" if not bad else "⚠️",
                f"{len(counts)} 組材質色階，各 {counts} 層（建議 {limit_lo}~{limit_hi}）"
                + ("" if not bad else "：色階太多會像模糊照片，請合併相近色")))

    # [11] 相鄰色階明度差 ΔV（一般物品全程 ≥8%；深色物品允許 ≥3.5% 且 ≤3 處微過渡；方塊採雙層架構）
    steps = []
    for g in groups:
        lv = _value_levels(g)
        steps += [round(a - b, 1) for a, b in zip(lv, lv[1:])]
    if is_item:
        min_dv = 3.5 if dark_mode else 8.0
        max_tight_allowed = 3 if dark_mode else 0
        tight = [s for s in steps if s < min_dv]
        ok11 = len(tight) <= max_tight_allowed
        out.append(("[11] 相鄰色階明度差 ΔV / Value step" + (" (深色物品校準 / dark item)" if dark_mode else ""),
                    "✅" if ok11 else "⚠️",
                    (f"最小 ΔV={min(steps) if steps else 0:.1f}%，<{min_dv:.1f}% 共 {len(tight)} 處（深色允許 ≤{max_tight_allowed} 處微過渡）"
                     if dark_mode else
                     f"最小 ΔV={min(steps) if steps else 0:.1f}%"
                     + ("（全部 ≥ 8%）" if ok11 else f"，有 {len(tight)} 處 < 8%：物品小圖示下會糊成一片，請拉開到 8~15%"))))
    else:
        max_micro = 6 if dark_mode else 4
        min_span = 0.08 if dark_mode else 0.10
        micro = [s for s in steps if s < 5.0]
        ok11 = len(micro) <= max_micro and info["lum_span"] >= min_span
        out.append(("[11] 相鄰色階明度差 ΔV (方塊雙層) / Value step (two-tier block)", "✅" if ok11 else "⚠️",
                    f"最小 ΔV={min(steps) if steps else 0:.1f}%，含 {len(micro)} 處 <5% 微紋理／緩衝副色階（總跨度 ΔLum={info['lum_span']:.2f}）"
                    + ("" if ok11 else f"：微差色階過多(>{max_micro})或總跨度過窄(<{min_span:.2f})，請整理為 4~5 結構主色 + 1~3 微紋理副色")))

    # [12] 相對色相偏移（一般材質：亮暖暗冷；深色材質：支援四大原版深色模型）
    main = groups[0] if groups else []
    if len(main) >= 3:
        base_rgb = max(main, key=lambda kv: kv[1])[0]
        bh, bs, bv = rgb_to_hsv_deg(*base_rgb)
        hi = max(main, key=lambda kv: luminance(*kv[0]))[0]
        lo = min(main, key=lambda kv: luminance(*kv[0]))[0]
        hh, hs, hv = rgb_to_hsv_deg(*hi)
        lh, ls, lv_ = rgb_to_hsv_deg(*lo)
        warm = _toward(bh, hh, WARM_HUE) if bs >= 12 else 0.0
        cool = _toward_cool(bh, lh) if bs >= 12 else 0.0

        if not dark_mode:
            gray = bs < 12
            good = gray or (warm >= 5 and cool >= 8 and hs <= bs + 3)
            note12 = ("主色低飽和（灰系），色相偏移改看暖亮冷暗的微弱色偏" if gray else
                      f"亮部往暖 {warm:+.0f}°（建議 +10~20）、暗部往冷 {cool:+.0f}°（建議 15~30）、"
                      f"亮部 S {bs:.0f}%→{hs:.0f}%（應略降）")
        else:
            pat_standard = (warm >= 3.0 or cool >= 6.0)
            pat_neutral_lit = (hs <= 8.0 and ls >= hs + 5.0 and 190.0 <= lh <= 285.0)
            pat_dual_temp = (215.0 <= hh <= 315.0 and (lh >= 310.0 or lh <= 45.0))
            pat_rich_or_sculk = (bs >= 40.0 and hs >= 40.0 and mean_lum <= 0.20)
            good = pat_standard or pat_neutral_lit or pat_dual_temp or pat_rich_or_sculk or (bs < 12.0 and hs < 12.0)
            mode_tag = (
                "無彩亮部→冷淵暗部" if pat_neutral_lit else
                "冷亮反射→暖褐/暗紅紫深縫(雙色溫)" if pat_dual_temp else
                "濃彩深色/螢光軌跡" if pat_rich_or_sculk else
                "純灰暗調" if (bs < 12.0 and hs < 12.0) else
                "標準深色偏移"
            )
            note12 = f"[{mode_tag}] 亮階 H={hh:.0f}°/S={hs:.0f}% → 基色 H={bh:.0f}°/S={bs:.0f}% → 暗階 H={lh:.0f}°/S={ls:.0f}%"
        out.append(("[12] 相對色相偏移 / Relative hue shift", "✅" if good else "⚠️", note12))
    else:
        out.append(("[12] 相對色相偏移 / Relative hue shift", "ℹ️", "主色組少於 3 色，無法判斷"))

    # [13] 低飽和中間調橋接：ramp 中段至少一色比兩側更不飽和（或主色本身 S ≤ 65%，或深色濃彩模式）
    if len(main) >= 3:
        ramp = sorted(main, key=lambda kv: luminance(*kv[0]))
        sats = [rgb_to_hsv_deg(*rgb)[1] for rgb, _ in ramp]
        bridge = any(sats[i] < sats[i - 1] and sats[i] < sats[i + 1] for i in range(1, len(sats) - 1)) or max(sats) <= 65 or dark_mode
        out.append(("[13] 低飽和中間調橋接 / Desaturated midtone bridge", "✅" if bridge else "ℹ️",
                    f"S 由暗到亮 {[round(s) for s in sats]}" + ("" if bridge else "：可在暗部與亮部之間插一個降飽和的過渡色")))

    # [13b] 飽和度上限：排除 V < 15% 且絕對彩度 C < 8% 的極暗量化假性高飽和（如 obsidian #000001）
    real_max_s = max(
        (rgb_to_hsv_deg(*rgb)[1] for rgb, _ in info["palette_sorted"]
         if not (rgb_to_hsv_deg(*rgb)[2] < 15.0 and chroma_pct(*rgb) < 8.0)),
        default=0.0,
    )
    if real_max_s >= 98.0 and not (dark_mode and mean_lum <= 0.12):
        out.append(("[13b] 飽和度上限 / Saturation cap", "⚠️", f"有真實 S={real_max_s:.0f}% 的高明度純色，請避免 100% 純色"))

    # [14] 禁止棋盤格混色：3x3 範圍內兩種顏色完全交錯（自然雜點偶爾碰出的 2x2 交錯不算）
    dith = 0
    for y in range(h - 2):
        for x in range(w - 2):
            a, b = px[x, y], px[x + 1, y]
            if a[3] < 16 or b[3] < 16 or a[:3] == b[:3]:
                continue
            if all(px[x + dx, y + dy][3] >= 16 and px[x + dx, y + dy][:3] == (a if (dx + dy) % 2 == 0 else b)[:3]
                   for dx in range(3) for dy in range(3)):
                dith += 1
    out.append(("[14] 棋盤格混色 / Checkerboard dithering", "✅" if dith == 0 else "⚠️",
                f"{dith} 處 3x3 交錯" + ("" if dith == 0 else "：改用 2~4 px 像素簇做明暗，不要用棋盤格混色")))

    if is_item:
        # [15] 置中範圍與留白：一般物品 12x12~14x14、四周 1~2 px 透明
        xs = [x for x in range(w) for y in range(h) if opaque(x, y)]
        ys = [y for x in range(w) for y in range(h) if opaque(x, y)]
        if xs:
            bw, bh_ = max(xs) - min(xs) + 1, max(ys) - min(ys) + 1
            margin = min(min(xs), min(ys), w - 1 - max(xs), h - 1 - max(ys))
            scale = w / 16
            if kind == "handheld":
                ok = True
                note = f"外框 {bw}x{bh_}（手持工具可貼滿對角線）"
            else:
                ok = 12 * scale <= max(bw, bh_) <= 14 * scale and margin >= 1 * scale
                note = f"外框 {bw}x{bh_}、最小留白 {margin} px（建議 12~14、留白 1~2）"
            out.append(("[15] 置中範圍與留白 / Centring & margin", "✅" if ok else "⚠️", note))

        # [16] 2x2 L 形雙角：外框在斜線轉角多塞了一格（應該角對角相接）
        edge = {(x, y) for x in range(w) for y in range(h) if opaque(x, y)
                and any(not opaque(x + dx, y + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))}
        doubled = 0
        for y in range(h - 1):
            for x in range(w - 1):
                cells = [(x, y), (x + 1, y), (x, y + 1), (x + 1, y + 1)]
                on = [c for c in cells if c in edge]
                off = [c for c in cells if not opaque(*c)]
                if len(on) == 3 and len(off) == 1:
                    # 三格外框排成 L、第四格透明，而且 L 的轉角那格往外沒有延伸 → 階梯上的多餘轉角
                    corner = next(c for c in on if abs(c[0] - off[0][0]) + abs(c[1] - off[0][1]) == 2)
                    ox, oy = 2 * corner[0] - off[0][0], 2 * corner[1] - off[0][1]
                    if not opaque(ox, corner[1]) or not opaque(corner[0], oy):
                        doubled += 1
        out.append(("[16] L 形雙角 / Doubled corners", "✅" if doubled <= 2 else "⚠️",
                    f"{doubled} 處" + ("" if doubled <= 2 else "：斜線與曲線的外框要角對角相接，拿掉轉角內側多的那一格")))

        if kind == "handheld":
            # [17] 45° 主軸：像素集中在 y = 15 - x 附近（縮放到 16 格）
            scale = w / 16
            pts = [(x / scale, y / scale) for x in range(w) for y in range(h) if opaque(x, y)]
            near = sum(1 for x, y in pts if abs(x + y - 15) <= 2.5) / max(1, len(pts))
            out.append(("[17] 45° 對角主軸 / 45° diagonal axis y=15-x", "✅" if near >= 0.45 else "⚠️",
                        f"{near * 100:.0f}% 的像素落在主對角線 ±2 px 內（握柄、刃身應沿 1:1 對角線）"))
    else:
        # [15] 環面直線：和上方（或左方）不同色、本身同色、長度 > 4 px 的直線段（環繞掃描，跨邊界的也算；
        #      整列貫穿的縫是刻意的，不計）。平鋪後這種直線會變成明顯的格線
        long_runs = 0
        for horizontal in (True, False):
            n_lines, n_along = (h, w) if horizontal else (w, h)
            for i in range(n_lines):
                cell = (lambda j, i=i: (j % n_along, i)) if horizontal else (lambda j, i=i: (i, j % n_along))
                run, start = 0, 0
                for j in range(2 * n_along):
                    x, y = cell(j)
                    ax, ay = (x, (y - 1) % h) if horizontal else ((x - 1) % w, y)
                    c = px[x, y][:3]
                    edge = c != px[ax, ay][:3]
                    if edge and run and c == px[cell(j - 1)[0], cell(j - 1)[1]][:3]:
                        run += 1
                    elif edge:
                        run, start = 1, j
                    else:
                        if 4 < run < n_along and start < n_along:
                            long_runs += 1
                        run = 0
        out.append(("[15] 環面直線 / Long straight torus edges (> 4 px)", "✅" if long_runs <= (6 if kind in ("planks", "bricks", "chiseled") else 2) else "⚠️",
                    f"{long_runs} 條" + ("（木板／磚／雕紋的縫本來就是直線，僅供參考）" if kind in ("planks", "bricks", "chiseled")
                                       else "：自然方塊避免超過 4 px 的筆直邊界，平鋪後會出現格線")))

        lum = lambda x, y: luminance(*px[x % w, y % h][:3])
        rows = [sum(lum(x, y) for x in range(w)) / w for y in range(h)]
        cols = [sum(lum(x, y) for y in range(h)) / h for x in range(w)]
        mean = sum(rows) / len(rows)
        if kind == "planks":
            # [16] 木板：4 列 × 4 px，每列底部（y=3,7,11,15）是較暗的接縫
            seam = [rows[y] for y in range(h) if y % (h // 4) == h // 4 - 1]
            ok = all(s < mean - 0.02 for s in seam)
            out.append(("[16] 木板 4 列拓撲 / Planks 4-row topology", "✅" if ok else "⚠️",
                        f"接縫列明度 {[round(s, 2) for s in seam]} vs 平均 {mean:.2f}（每 4 px 一條較暗的接縫，相鄰列接頭錯開）"))
        if kind == "bricks":
            # [16] 磚：水平縫每 4 或 8 px 一條；上下兩層的直縫錯開 50%
            dark_rows = [y for y in range(h) if rows[y] < mean - 0.03]
            period = sorted({(b - a) for a, b in zip(dark_rows, dark_rows[1:]) if b - a > 1})
            out.append(("[16] 磚塊錯縫拓撲 / Brick running-bond topology", "✅" if any(p in (h // 4, h // 2) for p in period) else "ℹ️",
                        f"較暗的水平縫在 y={dark_rows}（建議每 4 或 8 px 一層、層與層直縫錯開 8 px，縫的右下側較暗）"))
        if kind == "chiseled":
            # [16] 1 px 斜面外框：x=0、y=0 亮；x=15、y=15 暗
            top, left = rows[0], cols[0]
            bottom, right = rows[h - 1], cols[w - 1]
            inner = sum(lum(x, y) for x in range(1, w - 1) for y in range(1, h - 1)) / ((w - 2) * (h - 2))
            bevel = top > inner and left > inner and bottom < inner and right < inner
            out.append(("[16] 1 px 斜面外框 / 1 px bevel frame", "✅" if bevel else "⚠️",
                        f"上 {top:.2f}／左 {left:.2f}／下 {bottom:.2f}／右 {right:.2f}，內部 {inner:.2f}（上左應比內部亮、下右應比內部暗）"))
            # [17] 中央 14x14 的鏡像對稱（左右或上下，至少一軸）
            def sym(mx: bool) -> float:
                """中央 14x14 的結構邊緣（和四周鄰居的明度差最大的 30% 格子）鏡像吻合率。左上光源讓刻痕一側亮、
                一側暗，亮暗本身不對稱，但刻痕兩側都是強邊緣，邊緣強度的位置是對稱的。"""
                grad = {(x, y): abs(lum(x, y) - (lum(x - 1, y) + lum(x + 1, y) + lum(x, y - 1) + lum(x, y + 1)) / 4)
                        for y in range(1, h - 1) for x in range(1, w - 1)}
                cut = sorted(grad.values())[int(len(grad) * 0.7)]
                edge = {k for k, v in grad.items() if v >= cut and v > 0.02}
                if not edge:
                    return 0.0
                hit = 0
                for x, y in edge:
                    x2, y2 = (w - 1 - x, y) if mx else (x, h - 1 - y)
                    hit += (x2, y2) in edge
                return hit / len(edge)

            lr, tb = sym(True), sym(False)
            # 校準（原版 26.x）：雕紋／金屬方塊較佳的一軸 47~68%，石頭、泥土、鵝卵石只有 30~37%
            out.append(("[17] 中央鏡像對稱 / Central mirror symmetry", "✅" if max(lr, tb) >= 0.45 else "⚠️",
                        f"結構邊緣左右 {lr * 100:.0f}%、上下 {tb * 100:.0f}% 吻合（至少一軸 ≥ 45%；原版雕紋 47~68%、自然石材 30~37%）"))
        if kind == "ore":
            if base is None:
                out.append(("[16] 礦石外圍保留原石 / Ore rim keeps base stone", "ℹ️", "加上 --base <原石貼圖> 才能比對（例如 --base block/stone.png）"))
            else:
                bpx = base.convert("RGBA").resize((w, h), Image.Resampling.NEAREST).load()
                ring = [(x, y) for x in range(w) for y in range(h) if min(x, y, w - 1 - x, h - 1 - y) < max(1, w // 16)]
                same = sum(px[x, y][:3] == bpx[x, y][:3] for x, y in ring) / len(ring)
                out.append(("[16] 礦石外圍保留原石 / Ore rim keeps base stone", "✅" if same >= 0.85 else "⚠️",
                            f"最外圈 {same * 100:.0f}% 和原石相同（建議 ≥ 85%，平鋪時才不會露出礦石接縫）"))
                ore = {(x, y) for x in range(w) for y in range(h) if px[x, y][:3] != bpx[x, y][:3]}
                # 陰影像素本身也和原石不同色（算在變更區域裡），所以看每一欄變更區域的最下緣那格是否比原石暗
                bottom = [(x, y) for x, y in ore if (x, y + 1) not in ore]
                darker = sum(lum(x, y) < luminance(*bpx[x, y][:3]) - 0.01 for x, y in bottom) / max(1, len(bottom))
                out.append(("[17] 礦簇下方 1 px 陰影 / 1 px shadow under ore clusters", "✅" if darker >= 0.5 else "⚠️",
                            f"礦簇最下緣 {darker * 100:.0f}% 的像素比原石暗（建議 ≥ 50%，讓礦物嵌在岩石裡）"))

        # [18] 表面微紋理與色階過渡檢核（反 AI 平塗塑膠感 & 反跨階硬切斷層，以原版 26.x 十二張 Jappa 方塊校準）
        top_cnt = max((c for _, c in info["palette_sorted"]), default=0)
        top_share = top_cnt / max(1, info["total_opaque"])
        adj_pairs = 0
        diff_pairs = 0
        soft_pairs = 0
        max_adj_dlum = 0.0
        for yy in range(h):
            for xx in range(w):
                if not opaque(xx, yy):
                    continue
                c1 = px[xx, yy][:3]
                l1 = luminance(*c1)
                for dx, dy in ((1, 0), (0, 1)):
                    nx, ny = xx + dx, yy + dy
                    if opaque(nx, ny):
                        adj_pairs += 1
                        c2 = px[nx, ny][:3]
                        if c1 != c2:
                            diff_pairs += 1
                            dl = abs(l1 - luminance(*c2))
                            if dl > max_adj_dlum:
                                max_adj_dlum = dl
                            if dl < 0.10:
                                soft_pairs += 1
        edge_density = diff_pairs / max(1, adj_pairs)
        soft_ratio = soft_pairs / max(1, diff_pairs)
        flat_ok = top_share <= 0.55 and edge_density >= 0.45
        trans_ok = soft_ratio >= 0.20
        ok18 = flat_ok and trans_ok
        hints18: list[str] = []
        if not flat_ok:
            hints18.append("過於平滑／平塗塑膠感：請圍繞固有色增設 1~2 個 ΔLum≈0.03~0.06 微差副色打散單色死區")
        if not trans_ok:
            hints18.append("顏色缺少過渡／硬切貼紙感：請在深縫與亮面間補上 1 px 次暗／中間調緩衝色階")
        out.append((
            "[18] 表面微紋理與色階過渡 / Micro-grain & soft transitions",
            "✅" if ok18 else "⚠️",
            f"最大單色佔比 {top_share * 100:.0f}%（≤55%）、紋理變化率 {edge_density * 100:.0f}%（≥45%）、"
            f"柔和微過渡 {soft_ratio * 100:.0f}%（≥20%，最大單步 ΔLum={max_adj_dlum:.2f}）"
            + ("" if ok18 else " → " + "；".join(hints18)),
        ))
    return out


def print_advanced_report(results: list[tuple[str, str, str]]) -> None:
    print("🧭 [進階規則檢核 / Advanced rules (Cotufa + Jappa vanilla standard)]:")
    for name, status, note in results:
        print(f"  {name}: {status} {note}")
    print()


def print_analysis_report(info: dict) -> None:
    w, frame_h = info["frame_size"]
    kind_str = "方塊/滿版材質 (Full Block)" if info["is_full_block"] else "物品/透空材質 (Item / Cutout)"
    print("=" * 78)
    print(f"🎨 材質檢核報告 / Texture report: {info['label']}  [{w}x{frame_h}]  類型 / Type: {kind_str}")
    print("=" * 78)

    # ASCII structure preview
    frame = info["frame"]
    px = frame.load()
    print("\n📐 [結構與明度 ASCII 階層圖 / ASCII value map] (空白/blank=透明/transparent, .=極暗/darkest, @=極亮/brightest):")
    header = "    " + "".join(f"{x:2d}" for x in range(min(w, 32)))
    print(header)
    for y in range(min(frame_h, 32)):
        row_chars = []
        for x in range(min(w, 32)):
            r, g, b, a = px[x, y]
            if a < 16:
                row_chars.append("  ")
            else:
                lum = luminance(r, g, b)
                idx = min(len(ASCII_RAMP) - 1, max(1, int(round(lum * (len(ASCII_RAMP) - 1)))))
                ch = ASCII_RAMP[idx]
                row_chars.append(f" {ch}")
        print(f"{y:2d} |{''.join(row_chars)}")

    # Palette table
    print(f"\n🎨 [色盤 HSV 軌跡表 / HSV palette] (共 {len(info['palette_sorted'])} 色 / colours，依明度由亮至暗 / bright to dark):")
    print(f"  {'#':>2}  {'HEX':<8} {'Count':>5}   {'Hue(°)':>7}  {'Sat(%)':>7}  {'Val(%)':>7}  {'Lum':>5}")
    print("  " + "-" * 54)
    for idx, ((r, g, b), cnt) in enumerate(info["palette_sorted"][:20], start=1):
        h_deg, s_pct, v_pct = rgb_to_hsv_deg(r, g, b)
        lum = luminance(r, g, b)
        hex_code = f"#{r:02X}{g:02X}{b:02X}"
        print(f"  {idx:>2}  {hex_code:<8} {cnt:>5}   {h_deg:>6.1f}°  {s_pct:>6.1f}%  {v_pct:>6.1f}%  {lum:>5.2f}")
    if len(info["palette_sorted"]) > 20:
        print(f"  ... (其餘 {len(info['palette_sorted']) - 20} 色省略)")

    # 8-point checklist summary
    print("\n🛠️ [繪師隨身 8 點檢核表 / Texture Artist's 8-point Checklist]:")
    # 1. Grayscale (深色材質門檻為 0.11，一般材質為 0.22)
    dark_mode = is_dark_palette(info["palette_sorted"])
    min_span_req = 0.11 if dark_mode else 0.22
    print(
        f"  [1] 灰階明度跨度 (Value Contrast): {info['min_lum']:.2f} ~ {info['max_lum']:.2f} "
        f"(跨度 Δ={info['lum_span']:.2f}{', 深色模式門檻 ≥0.11' if dark_mode else ''}) -> "
        f"{'✅ 結構對比充足' if info['lum_span'] >= min_span_req else '⚠️ 明度跨度偏窄，請確認灰階圖是否清晰'}"
    )
    # 2. Hue shifting
    if len(info["palette_sorted"]) >= 2:
        top_rgb = info["palette_sorted"][0][0]
        bot_rgb = info["palette_sorted"][-1][0]
        th, ts, tv = rgb_to_hsv_deg(*top_rgb)
        bh, bs, bv = rgb_to_hsv_deg(*bot_rgb)
        hue_diff = min(abs(th - bh), 360.0 - abs(th - bh))
        print(
            f"  [2] 色相與飽和度偏移 (Hue Shifting): 最亮階 H={th:.0f}°/S={ts:.0f}% vs 最暗階 H={bh:.0f}°/S={bs:.0f}% "
            f"(ΔH={hue_diff:.1f}°) -> {'✅ 具備色相偏移' if hue_diff >= 8.0 else '⚠️ ΔH 較小，注意避免死板直線加白加黑'}"
        )
    # 3. Pure black / white
    pb = len(info["pure_black_coords"])
    pw = len(info["pure_white_coords"])
    status_3 = "✅ 完全排除 #000000 與 #FFFFFF" if (pb == 0 and pw == 0) else f"❌ 發現純黑 {pb} 顆、純白 {pw} 顆！"
    print(f"  [3] 拒絕純黑純白 (No #000000/#FFFFFF): {status_3}")

    # 4. Orphan pixels
    orphans = len(info["orphan_coords"])
    orphan_ratio = (orphans / info["total_opaque"] * 100.0) if info["total_opaque"] else 0.0
    print(
        f"  [4] 孤兒像素檢測 (Orphan Pixels): {orphans} 顆 ({orphan_ratio:.1f}%) "
        f"-> {'✅ 像素簇聚合良好' if orphan_ratio <= 25.0 else '⚠️ 單立像素偏多，方塊材質請整合成 2~6 像素簇'}"
    )

    # 5. Top-left lighting
    tl_in = info["interior_tl_lum"]
    br_in = info["interior_br_lum"]
    print(
        f"  [5] 左上角光源一致性 (Top-Left Light): 左上半部均亮={tl_in:.2f} vs 右下半部均亮={br_in:.2f}"
    )

    # 6. Selective outlining
    if info["outline_tl_lum"] is not None and info["outline_br_lum"] is not None:
        otl = info["outline_tl_lum"]
        obr = info["outline_br_lum"]
        print(
            f"  [6] 選擇性外框 (Sel-Out 物品檢測): 左上受光外框均亮={otl:.2f} vs 右下背光外框均亮={obr:.2f} "
            f"-> {'✅ 外框具備受光層次' if otl >= obr else 'ℹ️ 可考慮讓左上受光側外框比右下亮一階'}"
        )
    else:
        print("  [6] 選擇性外框 (Sel-Out): 滿版方塊無外框（跳過）")

    # 7 & 8. Seamless & Grid effect
    if info["is_full_block"]:
        print(
            f"  [7] 無縫邊界連續性 (3x3 Tiling): 左右接縫平均明度差={info['border_diff_h']:.3f}, "
            f"上下接縫平均明度差={info['border_diff_v']:.3f} (請檢視預覽圖中的 3x3 放大平鋪)"
        )
        print("  [8] 網格效應測試 (Grid Effect): 請檢視預覽圖右側的 4x4 遠景平鋪陣列是否視覺均衡")
    else:
        print("  [7 & 8] 無縫與網格測試: 物品材質請重點檢視預覽圖中的 1x 原尺寸剪影辨識度")
    print()


def render_checkerboard(w: int, h: int, cell: int = 8) -> Image.Image:
    bg = Image.new("RGBA", (w, h), (36, 38, 44, 255))
    draw = ImageDraw.Draw(bg)
    for y in range(0, h, cell):
        for x in range(0, w, cell):
            if ((x // cell) + (y // cell)) % 2 == 1:
                draw.rectangle([x, y, x + cell - 1, y + cell - 1], fill=(48, 52, 60, 255))
    return bg


def build_audit_sheet(analyses: list[dict], out_path: Path) -> None:
    """
    Render a visual audit sheet combining:
    - Panel 1: 10x Color Zoom + 1x Silhouette
    - Panel 2: 10x Grayscale Value Test (Check #1)
    - Panel 3: 10x Orphan Pixel & Outline Map (Check #4 & #6)
    - Panel 4: 3x3 Seamless Tiling at 4x Zoom + 4x4 Zoom-Out Grid Test at 2x Zoom (Check #7 & #8)
    - Panel 5: Palette Ramp Swatches (Brightest -> Darkest)
    """
    row_h = 240
    canvas_w = 960
    canvas_h = max(1, len(analyses)) * row_h
    sheet = Image.new("RGBA", (canvas_w, canvas_h), (24, 26, 30, 255))
    draw = ImageDraw.Draw(sheet)

    for idx, info in enumerate(analyses):
        y0 = idx * row_h
        frame: Image.Image = info["frame"]
        fw, fh = info["frame_size"]
        scale_main = max(1, min(10, 160 // max(fw, fh)))
        up_w, up_h = fw * scale_main, fh * scale_main

        # Header bar
        draw.rectangle([0, y0, canvas_w, y0 + 26], fill=(38, 42, 50, 255))
        draw.text(
            (12, y0 + 6),
            f"[{idx + 1}] {info['label']} ({fw}x{fh}) | Colors: {len(info['palette_sorted'])} | "
            f"Value Span: {info['lum_span']:.2f} | Orphans: {len(info['orphan_coords'])} | "
            f"Rule warnings: {sum(1 for _, st, _ in info.get('advanced', []) if st == '⚠️')}",
            fill=(230, 235, 245, 255),
        )

        panel_y = y0 + 36

        # --- Panel 1: 10x Color + 1x & 2x Silhouette ---
        p1_x = 16
        draw.text((p1_x, panel_y - 4), "1. Color (10x + 1x/2x)", fill=(180, 190, 205, 255))
        bg1 = render_checkerboard(up_w, up_h, cell=max(4, scale_main // 2))
        up_color = frame.resize((up_w, up_h), Image.Resampling.NEAREST)
        bg1.alpha_composite(up_color)
        sheet.paste(bg1, (p1_x, panel_y + 12))

        # 1x and 2x actual inventory size preview next to Panel 1
        s1_bg = render_checkerboard(fw, fh, cell=4)
        s1_bg.alpha_composite(frame)
        sheet.paste(s1_bg, (p1_x + up_w + 8, panel_y + 12))
        s2_bg = render_checkerboard(fw * 2, fh * 2, cell=4)
        s2_bg.alpha_composite(frame.resize((fw * 2, fh * 2), Image.Resampling.NEAREST))
        sheet.paste(s2_bg, (p1_x + up_w + 8, panel_y + 12 + fh + 8))

        # --- Panel 2: Grayscale Value Test (Check #1) ---
        p2_x = 236
        draw.text((p2_x, panel_y - 4), "2. Grayscale Value Test", fill=(180, 190, 205, 255))
        gray_frame = Image.new("RGBA", (fw, fh), (0, 0, 0, 0))
        gpx = gray_frame.load()
        fpx = frame.load()
        for yy in range(fh):
            for xx in range(fw):
                r, g, b, a = fpx[xx, yy]
                if a >= 16:
                    gv = int(round(luminance(r, g, b) * 255))
                    gpx[xx, yy] = (gv, gv, gv, a)
        bg2 = render_checkerboard(up_w, up_h, cell=max(4, scale_main // 2))
        bg2.alpha_composite(gray_frame.resize((up_w, up_h), Image.Resampling.NEAREST))
        sheet.paste(bg2, (p2_x, panel_y + 12))

        # --- Panel 3: Orphan Pixels (Red) & Pure Black/White (Yellow) Map ---
        p3_x = 420
        draw.text((p3_x, panel_y - 4), "3. Clusters (Red=Orphan)", fill=(180, 190, 205, 255))
        bg3 = render_checkerboard(up_w, up_h, cell=max(4, scale_main // 2))
        dim_frame = Image.new("RGBA", (fw, fh), (0, 0, 0, 0))
        dpx = dim_frame.load()
        orphan_set = set(info["orphan_coords"])
        pb_set = set(info["pure_black_coords"]) | set(info["pure_white_coords"])
        for yy in range(fh):
            for xx in range(fw):
                r, g, b, a = fpx[xx, yy]
                if a >= 16:
                    if (xx, yy) in pb_set:
                        dpx[xx, yy] = (255, 230, 0, 255)
                    elif (xx, yy) in orphan_set:
                        dpx[xx, yy] = (255, 75, 85, 255)
                    else:
                        dpx[xx, yy] = (int(r * 0.65), int(g * 0.65), int(b * 0.65), a)
        bg3.alpha_composite(dim_frame.resize((up_w, up_h), Image.Resampling.NEAREST))
        sheet.paste(bg3, (p3_x, panel_y + 12))

        # --- Panel 4: 3x3 Seamless Tiling (3x zoom) & 4x4 Zoom-Out Grid Test (2x zoom) ---
        p4_x = 604
        draw.text((p4_x, panel_y - 4), "4. 3x3 Seamless & 4x4 Grid", fill=(180, 190, 205, 255))
        tile_3x3 = Image.new("RGBA", (fw * 3, fh * 3), (0, 0, 0, 0))
        for ty in range(3):
            for tx in range(3):
                tile_3x3.paste(frame, (tx * fw, ty * fh))
        t3_scale = max(1, min(3, 144 // max(fw * 3, fh * 3)))
        t3_w, t3_h = fw * 3 * t3_scale, fh * 3 * t3_scale
        bg4 = render_checkerboard(t3_w, t3_h, cell=6)
        bg4.alpha_composite(tile_3x3.resize((t3_w, t3_h), Image.Resampling.NEAREST))
        sheet.paste(bg4, (p4_x, panel_y + 12))

        # 4x4 zoom-out grid next to 3x3
        tile_4x4 = Image.new("RGBA", (fw * 4, fh * 4), (0, 0, 0, 0))
        for ty in range(4):
            for tx in range(4):
                tile_4x4.paste(frame, (tx * fw, ty * fh))
        t4_scale = max(1, min(2, 128 // max(fw * 4, fh * 4)))
        t4_w, t4_h = fw * 4 * t4_scale, fh * 4 * t4_scale
        bg4_small = render_checkerboard(t4_w, t4_h, cell=4)
        bg4_small.alpha_composite(tile_4x4.resize((t4_w, t4_h), Image.Resampling.NEAREST))
        sheet.paste(bg4_small, (p4_x + t3_w + 12, panel_y + 12))

        # --- Palette Swatch Bar at bottom of row ---
        pal_y = y0 + row_h - 24
        draw.text((16, pal_y + 2), "Palette (Bright->Dark):", fill=(170, 180, 195, 255))
        sx = 175
        sw_w = min(28, max(10, (canvas_w - sx - 20) // max(1, len(info["palette_sorted"]))))
        for (r, g, b), _ in info["palette_sorted"][:26]:
            draw.rectangle([sx, pal_y, sx + sw_w - 2, pal_y + 16], fill=(r, g, b, 255), outline=(60, 65, 75, 255))
            sx += sw_w

    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path)


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")

    parser = argparse.ArgumentParser(
        description="Minecraft 原版材質提取與 18 項檢核自動化工具 / "
                    "Vanilla Minecraft texture extractor and 18-check vanilla-style texture auditor",
        epilog="Client JAR 優先順序 / JAR priority: --jar > MC_CLIENT_JAR > auto-detect "
               "(Fabric Loom caches, NeoForge build/moddev and NeoForm caches, official launcher .minecraft/versions; newest version wins). "
               "輸出 / Output: build/previews/texture_audit_<name>.png under the Gradle project root or the cwd.",
    )
    parser.add_argument("targets", nargs="*",
                        help="原版貼圖路徑 (如 item/mace.png) 或本地貼圖檔案路徑 / "
                             "vanilla texture path (e.g. item/mace.png) or a local PNG file")
    parser.add_argument("--jar", "-j", metavar="PATH",
                        help="Minecraft Client JAR 路徑（優先於 MC_CLIENT_JAR 與自動偵測）/ "
                             "path to a Minecraft client JAR (overrides MC_CLIENT_JAR and auto-detect)")
    parser.add_argument("--search", "-s",
                        help="在原版 Client JAR 中搜尋包含關鍵字的貼圖路徑 / search vanilla texture paths by keyword")
    parser.add_argument("--extract-to", "-e",
                        help="將讀取到的第一張貼圖匯出至指定路徑 / save the first loaded texture to this path")
    parser.add_argument("--output", "-o",
                        help="自訂視覺化檢核圖輸出路徑 (預設: build/previews/texture_audit_<name>.png) / "
                             "audit sheet output path (default: build/previews/texture_audit_<name>.png)")
    parser.add_argument("--kind", "-k", choices=KINDS, default="auto",
                        help="材質類型，決定進階檢核的規則：auto（滿版=block、透空=item）、item、handheld（手持工具／武器）、"
                             "block、planks（木板）、bricks（磚）、chiseled（雕紋／金屬）、ore（礦石，搭配 --base）/ "
                             "texture type for the advanced rules: auto (opaque=block, cutout=item), item, handheld "
                             "(tools/weapons), block, planks, bricks, chiseled (chiseled/metal), ore (use with --base)")
    parser.add_argument("--base", "-b",
                        help="礦石比對用的原石貼圖（原版路徑如 block/stone.png 或本地檔案）/ "
                             "base stone texture for --kind ore (vanilla path like block/stone.png or a local file)")
    args = parser.parse_args()

    root = find_project_root()
    try:
        jar_path, jar_source = find_vanilla_client_jar(root, args.jar)
    except FileNotFoundError as exc:
        print(f"❌ {exc}", file=sys.stderr)
        return 2

    if jar_path:
        try:
            rel_jar = jar_path.resolve().relative_to(root)
        except ValueError:
            rel_jar = jar_path
        print(f"📦 已定位原版材質壓縮檔 / Vanilla client JAR ({jar_source}): {rel_jar}")
    else:
        print("⚠️ 未找到原版 Minecraft Client JAR，僅支援讀取本地檔案。/ "
              "No vanilla client JAR found; only local files can be read (see --jar / MC_CLIENT_JAR).")

    if args.search:
        if not jar_path:
            print("❌ 無法搜尋：找不到原版 Client JAR。/ Cannot search: no client JAR.\n\n" + NO_JAR_HELP, file=sys.stderr)
            return 1
        kw = args.search.lower()
        with zipfile.ZipFile(jar_path, "r") as zf:
            hits = sorted(
                n.replace("assets/minecraft/textures/", "")
                for n in zf.namelist()
                if n.startswith("assets/minecraft/textures/") and n.endswith(".png") and kw in n.lower()
            )
        print(f"🔍 搜尋 / Search '{args.search}': {len(hits)} 筆原版貼圖 / vanilla textures:")
        for h in hits[:80]:
            print(f"  - {h}")
        if len(hits) > 80:
            print(f"  ... (其餘 {len(hits) - 80} 筆省略 / more omitted)")
        if not args.targets:
            return 0

    if not args.targets:
        parser.print_help()
        return 0

    analyses: list[dict] = []
    for spec in args.targets:
        try:
            label, img = load_target_image(spec, root, jar_path)
        except FileNotFoundError as exc:
            print(f"❌ {exc}", file=sys.stderr)
            return 1
        if args.extract_to and len(analyses) == 0:
            ext_path = Path(args.extract_to).expanduser()
            if not ext_path.is_absolute():
                ext_path = root / ext_path
            ext_path.parent.mkdir(parents=True, exist_ok=True)
            img.save(ext_path)
            print(f"💾 已提取貼圖至 / Extracted to: {ext_path}")
        info = analyze_texture(label, img)
        print_analysis_report(info)
        base_img = load_target_image(args.base, root, jar_path)[1] if args.base else None
        info["advanced"] = advanced_checks(info, args.kind, base_img)
        print_advanced_report(info["advanced"])
        analyses.append(info)

    if analyses:
        if args.output:
            out_path = Path(args.output)
            if not out_path.is_absolute():
                out_path = root / out_path
        else:
            last_stem = Path(analyses[-1]["label"].split(":")[-1]).stem
            out_path = root / "build" / "previews" / f"texture_audit_{last_stem}.png"
        build_audit_sheet(analyses, out_path)
        try:
            rel_out = out_path.relative_to(root)
        except ValueError:
            rel_out = out_path
        print(f"🖼️ 已產生檢核視覺化對照圖 / Audit sheet written: {rel_out}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
