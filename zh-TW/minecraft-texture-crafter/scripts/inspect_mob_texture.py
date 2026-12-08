#!/usr/bin/env python3
"""生物（實體）貼圖檢核：用原版生物貼圖校準過的門檻，檢查一張生物貼圖像不像原版。
Mob (entity) texture checker: thresholds calibrated on vanilla mob textures (Minecraft 26.3).

用法 / Usage:
  python -I scripts/inspect_mob_texture.py <texture.png>                         # 檢核一張 / check one texture
  python -I scripts/inspect_mob_texture.py <texture.png> --ref cow/cow_temperate  # 並排原版參考 / show a vanilla reference
  python -I scripts/inspect_mob_texture.py <new.png> --compare <old.png>          # 升級前後比對 / before-after comparison
  python -I scripts/inspect_mob_texture.py --vanilla cow/cow_temperate pig/pig_warm   # 只量原版 / measure vanilla only
  python -I scripts/inspect_mob_texture.py --search frog                         # 在原版 JAR 找 / search the vanilla JAR

原版 JAR 的尋找方式和 inspect_vanilla_texture.py 相同（--jar > MC_CLIENT_JAR > 自動偵測 Loom／NeoForge／啟動器）。
The vanilla JAR is located exactly like inspect_vanilla_texture.py does (--jar > MC_CLIENT_JAR > auto-detect).
放大對照圖輸出到 build/previews/mob_audit_<name>.png（或 --output）。
Writes a zoomed comparison sheet to build/previews/mob_audit_<name>.png (or --output).

門檻 / Thresholds (references/mob_texture_guide.md §2):
  尺寸 16 的倍數、色數 8~48、最大單色 ≤ 35%、同色相鄰 25~75%、柔和過渡 ≥ 45%、硬跳 ≤ 25%、
  孤兒像素 ≤ 35%、明度跨度（p2~p98）≥ 0.25；純黑白與暗部飽和度只提示（ℹ️）。⚠️ 才算不合格（exit 1）。
  size multiple of 16, 8-48 colours, top colour <= 35%, same-colour neighbours 25-75%, soft steps >= 45%,
  hard jumps <= 25%, orphans <= 35%, value span >= 0.25; pure black/white and dark saturation are hints only.
"""
from __future__ import annotations

import argparse
import colorsys
import io
import math
import os
import sys
import zipfile
from collections import Counter
from pathlib import Path

from PIL import Image, ImageDraw

ENTITY = "assets/minecraft/textures/entity/"


# ----------------------------------------------------------------------------------------- loading
def _vanilla_tool():
    """載入同資料夾的 inspect_vanilla_texture.py，共用它的 JAR 偵測。/ Reuse the JAR finder of the sibling script."""
    import importlib.util
    path = Path(__file__).resolve().with_name("inspect_vanilla_texture.py")
    spec = importlib.util.spec_from_file_location("_mtc_inspect_vanilla_texture", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def find_jar(explicit: str | None = None) -> Path | None:
    tool = _vanilla_tool()
    jar, _ = tool.find_vanilla_client_jar(tool.find_project_root(), explicit)
    return jar


def load(spec: str, jar: Path | None) -> tuple[str, Image.Image]:
    p = Path(spec)
    if p.is_file():
        return p.stem, Image.open(p).convert("RGBA")
    if jar is None:
        raise SystemExit(f"找不到檔案 {spec}，也找不到原版 JAR（用 --jar 或 MC_CLIENT_JAR）/ file not found and no vanilla JAR (use --jar or MC_CLIENT_JAR)")
    s = spec.removesuffix(".png")
    with zipfile.ZipFile(jar) as z:
        names = set(z.namelist())
        for c in (f"{ENTITY}{s}.png", f"{ENTITY}{s}/{s.split('/')[-1]}.png", f"assets/minecraft/textures/{s}.png"):
            if c in names:
                return s.replace("/", "_"), Image.open(io.BytesIO(z.read(c))).convert("RGBA")
    raise SystemExit(f"原版 JAR 裡沒有 {spec}；用 --search 找路徑 / not in the vanilla JAR; try --search")


# ----------------------------------------------------------------------------------------- metrics
def lum(c) -> float:
    return (0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]) / 255


def hsv(c):
    return colorsys.rgb_to_hsv(c[0] / 255, c[1] / 255, c[2] / 255)


def circ_mean(hues):
    sx = sum(math.cos(h * 2 * math.pi) for h in hues)
    sy = sum(math.sin(h * 2 * math.pi) for h in hues)
    return (math.degrees(math.atan2(sy, sx)) + 360) % 360


def metrics(im: Image.Image) -> dict:
    w, h = im.size
    px = im.load()
    op = [(x, y) for y in range(h) for x in range(w) if px[x, y][3] > 0]
    if not op:
        raise SystemExit("貼圖完全透明 / texture is fully transparent")
    cols = Counter(px[x, y][:3] for x, y in op)
    L = sorted(lum(px[x, y]) for x, y in op)
    same = diff = soft = hard = 0
    orphan = 0
    for x, y in op:
        c = px[x, y][:3]
        nb = [px[x + dx, y + dy] for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))
              if 0 <= x + dx < w and 0 <= y + dy < h and px[x + dx, y + dy][3] > 0]
        if len(nb) >= 3 and all(n[:3] != c for n in nb):
            orphan += 1
        for dx, dy in ((1, 0), (0, 1)):
            qx, qy = x + dx, y + dy
            if qx < w and qy < h and px[qx, qy][3] > 0:
                o = px[qx, qy][:3]
                if o == c:
                    same += 1
                    continue
                d = abs(lum(c) - lum(o))
                diff += 1
                soft += d < 0.10
                hard += d > 0.25
    sat = sorted((lum(px[x, y]), hsv(px[x, y])) for x, y in op if hsv(px[x, y])[1] > 0.15)
    dk = lt = ds = None
    if len(sat) > 40:
        k = max(1, len(sat) // 7)
        dk, lt = circ_mean([s[1][0] for s in sat[:k]]), circ_mean([s[1][0] for s in sat[-k:]])
        ds = sum(s[1][1] for s in sat[:k]) / k - sum(s[1][1] for s in sat[-k:]) / k
    return {
        "size": (w, h), "opaque": len(op), "colors": len(cols),
        "top": cols.most_common(1)[0][1] / len(op),
        "same": same / max(same + diff, 1), "soft": soft / max(diff, 1), "hard": hard / max(diff, 1),
        "orphan": orphan / len(op),
        "span": L[int(len(L) * .98)] - L[int(len(L) * .02)], "lo": L[int(len(L) * .02)], "hi": L[int(len(L) * .98)],
        "bw": sum(n for c, n in cols.items() if c in ((0, 0, 0), (255, 255, 255))),
        "dark_hue": dk, "light_hue": lt, "dsat": ds,
    }


def line(name: str, m: dict) -> str:
    hue = f" dark-hue {m['dark_hue']:.0f}° light-hue {m['light_hue']:.0f}° dS {m['dsat']:+.2f}" if m["dsat"] is not None else ""
    return (f"{name:26s} {m['size'][0]}x{m['size'][1]} colours {m['colors']:3d} top {m['top']:4.0%} same {m['same']:4.0%} "
            f"soft {m['soft']:4.0%} hard {m['hard']:4.0%} orphan {m['orphan']:4.1%} value {m['lo']:.2f}~{m['hi']:.2f}{hue}")


def checks(m: dict) -> list[tuple[str, str]]:
    """Returns (level, message); level is "ok", "warn" (counts as a failure) or "info" (worth a look, never fails)."""
    w, h = m["size"]
    lv = lambda ok, soft=False: "ok" if ok else ("info" if soft else "warn")
    out = [
        (lv(w % 16 == 0 and h % 16 == 0), f"尺寸 {w}x{h}：寬高都是 16 的倍數（原版多為 64x32、64x64、128x64、128x128；狐狸 48x32、嗅探獸 192x192）/ both multiples of 16"),
        (lv(8 <= m["colors"] <= 48), f"色數 {m['colors']}：8~48（原版中位數約 17；少於 8 是平塗，多於 48 多半是雜訊）/ colours 8-48 (vanilla median ~17)"),
        (lv(m["top"] <= 0.35), f"最大單色佔 {m['top']:.0%}：≤ 35%（原版 11~31%；監守者 58% 是整片深色身體的特例）/ top colour <= 35%"),
        (lv(0.25 <= m["same"] <= 0.75), f"同色相鄰 {m['same']:.0%}：25~75%（原版 27~72%；太低像雜訊、太高像平塗）/ same-colour neighbours 25-75%"),
        (lv(m["soft"] >= 0.45), f"柔和過渡 {m['soft']:.0%}：≥ 45%（異色相鄰中明度差 < 0.10 的比例；原版多在 50~90%）/ soft steps >= 45%"),
        (lv(m["hard"] <= 0.25), f"硬跳 {m['hard']:.0%}：≤ 25%（明度差 > 0.25；黑白斑紋的生物如羊臉、蜜蜂條紋可以到 35%）/ hard jumps <= 25%"),
        (lv(m["orphan"] <= 0.35), f"孤兒像素 {m['orphan']:.1%}：≤ 35%（四周都不同色的單點；原版 3~34%，中位數約 15%）/ orphan pixels <= 35%"),
        (lv(m["span"] >= 0.25), f"明度跨度 {m['span']:.2f}：≥ 0.25（原版多在 0.30~0.70；全身同色的末影人、幽靈除外）/ value span >= 0.25"),
        (lv(m["bw"] <= 4, soft=True), f"純黑／純白 {m['bw']} px：建議 ≤ 4，只給眼睛與亮點（原版雞的白羽毛是特例）/ pure black/white <= 4 px (eyes, glints)"),
    ]
    if m["dsat"] is not None:
        out.append((lv(m["dsat"] >= -0.05, soft=True), f"暗部飽和度 − 亮部 = {m['dsat']:+.2f}：建議 ≥ 0（原版毛皮、皮膚的暗部比亮部飽和；殭屍、蜜蜂、疣豬獸例外）/ shadows should be at least as saturated as lights"))
    return out


# ----------------------------------------------------------------------------------------- compare
def compare(new: Image.Image, old: Image.Image) -> list[tuple[str, str]]:
    if new.size != old.size:
        return [("warn", f"尺寸不同：原檔 {old.size}、新檔 {new.size}（UV 會錯位）/ size differs from the original")]
    a, b = new.load(), old.load()
    w, h = new.size
    mask_diff = sum((a[x, y][3] > 0) != (b[x, y][3] > 0) for y in range(h) for x in range(w))
    both = [(x, y) for y in range(h) for x in range(w) if a[x, y][3] > 0 and b[x, y][3] > 0]
    dl = [sum(abs(a[x, y][i] - b[x, y][i]) for i in range(3)) / 3 for x, y in both]
    mean = sum(dl) / max(len(dl), 1)
    big = sum(d >= 24 for d in dl) / max(len(dl), 1)
    # per hue family (12 bins of 30°, plus grey) mean colour drift
    fam: dict[int, list] = {}
    for x, y in both:
        hh, ss, _ = hsv(b[x, y])
        fam.setdefault(-1 if ss < 0.12 else int(hh * 12), []).append((x, y))
    worst = 0.0
    for k, pts in fam.items():
        if len(pts) < len(both) * 0.03:
            continue
        mo = [sum(b[x, y][i] for x, y in pts) / len(pts) for i in range(3)]
        mn = [sum(a[x, y][i] for x, y in pts) / len(pts) for i in range(3)]
        worst = max(worst, max(abs(mo[i] - mn[i]) for i in range(3)) / 255)
    new_hard = 0
    for x, y in both:
        for dx, dy in ((1, 0), (0, 1)):
            qx, qy = x + dx, y + dy
            if qx < w and qy < h and a[qx, qy][3] and b[qx, qy][3]:
                dn, do = abs(lum(a[x, y]) - lum(a[qx, qy])), abs(lum(b[x, y]) - lum(b[qx, qy]))
                new_hard += dn > 0.18 and dn > do + 0.06
    return [
        ("ok" if mask_diff == 0 else "warn", f"透明輪廓：{mask_diff} px 不同（必須 0，UV 位置不能動）/ alpha silhouette must not change"),
        ("ok" if worst <= 0.10 else "warn", f"色盤誤差：每種材質平均色最多偏 {worst:.0%}（≤ 10%，固有色不能跑掉）/ per-material mean colour drift <= 10%"),
        ("ok" if mean >= 20 else "info", f"平均變化 {mean:.1f}/255（≥ 20 才看得出升級；只修小地方時可忽略）/ mean change"),
        ("ok" if big >= 0.30 else "info", f"變化 ≥ 24/255 的像素 {big:.0%}（≥ 30%）/ pixels changed by >= 24"),
        ("ok" if new_hard <= max(3, len(both) // 100) else "warn", f"新增硬跳 {new_hard} 處（≤ 3 或 1%）/ new hard jumps"),
    ]


# ----------------------------------------------------------------------------------------- preview
def preview(images: list[tuple[str, Image.Image]], out: Path, scale: int = 6) -> None:
    pad, label_h = 8, 14
    cells = [im.resize((im.width * scale, im.height * scale), Image.NEAREST) for _, im in images]
    W = sum(c.width for c in cells) + pad * (len(cells) + 1)
    H = max(c.height for c in cells) + pad * 2 + label_h
    sheet = Image.new("RGBA", (W, H), (58, 58, 64, 255))
    d = ImageDraw.Draw(sheet)
    x = pad
    for (name, _), c in zip(images, cells):
        checker = Image.new("RGBA", c.size, (90, 90, 96, 255))
        cd = ImageDraw.Draw(checker)
        for yy in range(0, c.height, scale * 2):
            for xx in range(0, c.width, scale * 2):
                cd.rectangle([xx, yy, xx + scale - 1, yy + scale - 1], fill=(104, 104, 110, 255))
                cd.rectangle([xx + scale, yy + scale, xx + 2 * scale - 1, yy + 2 * scale - 1], fill=(104, 104, 110, 255))
        checker.alpha_composite(c)
        sheet.paste(checker, (x, pad + label_h))
        d.text((x, pad - 2), name, fill=(230, 230, 230, 255))
        x += c.width + pad
    out.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out)


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description="生物貼圖檢核（原版校準）/ mob texture checker (vanilla-calibrated)")
    ap.add_argument("target", nargs="?", help="要檢核的貼圖（本地檔案或原版路徑如 cow/cow_temperate）/ texture to check (file or vanilla path)")
    ap.add_argument("--ref", action="append", default=[], help="並排比較的原版貼圖，可重複 / vanilla reference to show (repeatable)")
    ap.add_argument("--compare", help="升級前的原檔 / the texture before your edit")
    ap.add_argument("--vanilla", nargs="+", help="只量這些原版貼圖 / only measure these vanilla textures")
    ap.add_argument("--search", help="在原版 JAR 的 textures/entity/ 裡搜尋 / search textures/entity/ in the vanilla JAR")
    ap.add_argument("--output", help="對照圖輸出路徑 / comparison sheet path")
    ap.add_argument("--jar", help="Minecraft client JAR 路徑（優先於 MC_CLIENT_JAR）/ client JAR path (overrides MC_CLIENT_JAR)")
    args = ap.parse_args()
    jar = find_jar(args.jar)

    if args.search:
        if not jar:
            raise SystemExit("找不到原版 JAR（用 --jar 或 MC_CLIENT_JAR）/ no vanilla JAR found (use --jar or MC_CLIENT_JAR)")
        with zipfile.ZipFile(jar) as z:
            for n in sorted(z.namelist()):
                if n.startswith(ENTITY) and n.endswith(".png") and args.search in n:
                    print(n[len(ENTITY):-4])
        return 0
    if args.vanilla:
        for v in args.vanilla:
            name, im = load(v, jar)
            print(line(name, metrics(im)))
        return 0
    if not args.target:
        ap.error("要給一張貼圖，或用 --vanilla／--search / give a texture, or use --vanilla / --search")

    name, im = load(args.target, jar)
    m = metrics(im)
    print(line(name, m))
    for ref in args.ref:
        rn, rim = load(ref, jar)
        print(line("vanilla " + rn, metrics(rim)))
    print()
    results = checks(m)
    shown = [(("after: " if args.compare else "") + name, im)]
    if args.compare:
        on, oim = load(args.compare, jar)
        results += compare(im, oim)
        shown.insert(0, ("before: " + on, oim))
    for level, msg in results:
        print({"ok": "  ✅ ", "warn": "  ⚠️ ", "info": "  ℹ️ "}[level] + msg)
    for ref in args.ref:
        rn, rim = load(ref, jar)
        shown.append(("vanilla: " + rn, rim))
    out = Path(args.output) if args.output else Path("build/previews") / f"mob_audit_{name}.png"
    preview(shown, out)
    print(f"\n對照圖 / sheet: {out}（必須打開來看，數字過關不代表好看 / open it: passing numbers is not the same as looking right）")
    return 1 if any(level == "warn" for level, _ in results) else 0


if __name__ == "__main__":
    sys.exit(main())
