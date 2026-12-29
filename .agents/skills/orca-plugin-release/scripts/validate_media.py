#!/usr/bin/env python3
"""
Validate an Orca plugin manifest's images against marketplace rules.

Usage:
    python validate_media.py --plugin-root .

Checks cover / screenshots / icon dimensions, size, alt & caption lengths,
count and total bytes. Exit code 1 if any rule fails.
"""

import argparse
import json
import os
import struct
import sys
from pathlib import Path

LIMITS = {
    "screenshot": {"min_w": 1280, "min_h": 800, "max_kb": 1536, "max_count": 6},
    "cover": {"min_w": 800, "min_h": 500, "max_kb": 1024},
    "icon": {"min_side": 128, "max_kb": 256},
}
TOTAL_LIMIT_KB = 8192


def webp_size(p: Path):
    d = p.read_bytes()
    if d[12:16] == b"VP8X":
        w = 1 + ((d[24] | d[25] << 8 | d[26] << 16) & 0xFFFFFF)
        h = 1 + ((d[27] | d[28] << 8 | d[29] << 16) & 0xFFFFFF)
    elif d[12:16] == b"VP8L":
        bits = struct.unpack("<I", d[21:25])[0]
        w = (bits & 0x3FFF) + 1
        h = ((bits >> 14) & 0x3FFF) + 1
    else:
        w = struct.unpack("<H", d[26:28])[0] & 0x3FFF
        h = struct.unpack("<H", d[28:30])[0] & 0x3FFF
    return w, h


def image_size(p: Path):
    if p.suffix.lower() == ".webp":
        return webp_size(p)
    from PIL import Image
    with Image.open(p) as im:
        return im.size


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--plugin-root", default=".")
    args = ap.parse_args()
    root = Path(args.plugin_root).resolve()
    man = json.loads((root / "orca-plugin.json").read_text(encoding="utf-8"))

    items = []
    cover = man.get("cover")
    if cover:
        items.append(("cover", cover["path"], cover.get("alt", ""), ""))
    for s in man.get("screenshots", []):
        items.append(("screenshot", s["path"], s.get("alt", ""), s.get("caption", "")))
    if man.get("icon"):
        items.append(("icon", man["icon"], "", ""))

    issues = []
    total = 0
    print(f"{'kind':11} {'path':42} {'WxH':11} {'KB':>6}  alt/cap")
    for kind, rel, alt, cap in items:
        p = root / rel
        if not p.exists():
            issues.append(f"{rel}: 文件不存在")
            continue
        kb = p.stat().st_size // 1024
        total += p.stat().st_size
        w, h = image_size(p)
        lim = LIMITS[kind]
        row_issues = []
        if kind == "screenshot":
            if w < lim["min_w"] or h < lim["min_h"]:
                row_issues.append(f"尺寸 {w}x{h} 小于 {lim['min_w']}x{lim['min_h']}")
            if kb > lim["max_kb"]:
                row_issues.append(f"{kb}KB > {lim['max_kb']}KB")
            if not (1 <= len(alt) <= 160):
                row_issues.append(f"alt {len(alt)} 字符（1–160）")
            if len(cap) > 120:
                row_issues.append(f"caption {len(cap)} 字符（≤120）")
        elif kind == "cover":
            if w < lim["min_w"] or h < lim["min_h"]:
                row_issues.append(f"封面尺寸 {w}x{h} 小于 {lim['min_w']}x{lim['min_h']}")
            if kb > lim["max_kb"]:
                row_issues.append(f"{kb}KB > {lim['max_kb']}KB")
        elif kind == "icon":
            if w != h or w < lim["min_side"]:
                row_issues.append(f"图标 {w}x{h} 非正方形或小于 {lim['min_side']}")
            if kb > lim["max_kb"]:
                row_issues.append(f"{kb}KB > {lim['max_kb']}KB")
        print(f"{kind:11} {rel:42} {w}x{h:<5} {kb:>6}  alt={len(alt)} cap={len(cap)}  {'; '.join(row_issues)}")
        issues.extend(f"{rel}: {x}" for x in row_issues)

    shots = len(man.get("screenshots", []))
    if shots > LIMITS["screenshot"]["max_count"]:
        issues.append(f"screenshots {shots} 张（上限 {LIMITS['screenshot']['max_count']}）")
    total_kb = total // 1024
    if total_kb > TOTAL_LIMIT_KB:
        issues.append(f"图片合计 {total_kb}KB（上限 {TOTAL_LIMIT_KB}KB）")

    print(f"\nimages: {len(items)}  total KB: {total_kb}  screenshots: {shots}")
    if issues:
        print("\n违规项：")
        for x in issues:
            print(" -", x)
        sys.exit(1)
    print("全部图片规格通过。")


if __name__ == "__main__":
    main()
