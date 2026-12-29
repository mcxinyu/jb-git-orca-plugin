#!/usr/bin/env python3
"""
Render an Orca plugin release-notes card to a 1600x1000 webp screenshot.

Usage:
    python render_release_card.py --spec spec.json --template ../assets/release-card.html \
        --plugin-root . --out hosts/orca/media/release-notes-0.2.2.webp

The spec JSON follows this shape:
{
  "plugin_name": "JB Git",
  "version": "0.2.2",
  "tagline": "IntelliJ IDEA 风格 Git：提交、Log 提交图、差异对比与 blame 行标注",
  "date": "2026-12-29",
  "engines": "Orca >= 1.4.291 · MIT",
  "repo": "github.com/mcxinyu/jb-git-orca-plugin",
  "footer_left": "完整更新日志见 CHANGELOG.md",
  "section_label": "本次更新 · What's New",
  "icon": "hosts/orca/icons/git.png",
  "sections": [
    {"chip": "文档与本地化", "hint": "Documentation & Localization",
     "items": ["为 `orca-plugin.json` 中的 description、面板标题等字段补充中文翻译。"]}
  ],
  "rows": [
    {"field": "面板标题", "value": "Commit", "zh": "提交"}
  ]
}

Items/rows are plain Chinese text; backticks render as muted inline code.
"""

import argparse
import html
import json
import os
import shutil
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

CANVAS_W, CANVAS_H = 1600, 1000


def esc(text: str) -> str:
    return html.escape(str(text or ""), quote=False)


def rich(text: str) -> str:
    """Escape text, then turn `code` spans into muted inline code."""
    out = esc(text)
    parts = out.split("`")
    if len(parts) == 1:
        return out
    buf = []
    for i, part in enumerate(parts):
        buf.append(f'<span class="mono">{part}</span>' if i % 2 else part)
    return "".join(buf)


def find_browser() -> str:
    names = ["chrome", "msedge", "chromium", "chromium-browser"]
    for n in names:
        p = shutil.which(n)
        if p:
            return p
    candidates = [
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    ]
    for c in candidates:
        if os.path.exists(c):
            return c
    raise SystemExit("未找到 Chrome / Edge / Chromium 可执行文件")


def build_cards(sections: list) -> str:
    cards = []
    for sec in sections:
        items = "\n".join(
            f'<li><span class="dot"></span><span>{rich(item)}</span></li>'
            for item in sec.get("items", [])
        )
        hint = f'<span class="hint">{esc(sec.get("hint", ""))}</span>' if sec.get("hint") else ""
        cards.append(
            '<div class="card">\n'
            f'  <div class="card-head"><span class="chip">{esc(sec["chip"])}</span> {hint}</div>\n'
            f'  <ul class="changes">\n{items}\n  </ul>\n</div>'
        )
    return "\n".join(cards)


def build_rows(rows: list, title: str = "", hint: str = "") -> str:
    if not rows:
        return ""
    out = []
    for r in rows:
        zh = f' <span class="zh">（{esc(r["zh"])}）</span>' if r.get("zh") else ""
        out.append(
            '<div class="row">'
            f'<span class="field">{esc(r["field"])}</span>'
            f'<span class="value">{rich(r["value"])}{zh}</span>'
            "</div>"
        )
    head = ""
    if title:
        hint_html = f' <span class="hint">{esc(hint)}</span>' if hint else ""
        head = f'<div class="card-head"><span class="chip">{esc(title)}</span>{hint_html}</div>'
    return '<div class="card">' + head + '<div class="rows">' + "\n".join(out) + "</div></div>"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--spec", required=True, help="release-notes spec JSON")
    ap.add_argument("--template", required=True, help="release-card.html template")
    ap.add_argument("--plugin-root", default=".", help="plugin repository root")
    ap.add_argument("--out", required=True, help="output webp path (relative to plugin root)")
    ap.add_argument("--workdir", default=None, help="intermediate html/png dir (default: .orca/shots)")
    ap.add_argument("--quality", type=int, default=90)
    args = ap.parse_args()

    root = Path(args.plugin_root).resolve()
    spec = json.loads(Path(args.spec).read_text(encoding="utf-8"))
    template = Path(args.template).read_text(encoding="utf-8")

    workdir = root / (args.workdir or ".orca/shots")
    workdir.mkdir(parents=True, exist_ok=True)

    icon = spec.get("icon")
    icon_block = ""
    if icon:
        icon_abs = (root / icon).resolve()
        icon_block = f'<div class="icon-tile"><img src="{icon_abs.as_uri()}" alt="icon"></div>'

    rows_html = build_rows(
        spec.get("rows", []),
        spec.get("rows_title", ""),
        spec.get("rows_hint", ""),
    )
    cards_html = build_cards(spec.get("sections", []))
    if rows_html:
        cards_html += "\n" + rows_html

    page = (template
            .replace("{{PLUGIN_NAME}}", esc(spec["plugin_name"]))
            .replace("{{VERSION}}", esc(spec["version"]))
            .replace("{{TAGLINE}}", esc(spec.get("tagline", "")))
            .replace("{{DATE}}", esc(spec.get("date", "")))
            .replace("{{ENGINES}}", esc(spec.get("engines", "")))
            .replace("{{REPO}}", esc(spec.get("repo", "")))
            .replace("{{FOOTER_LEFT}}", esc(spec.get("footer_left", "")))
            .replace("{{SECTION_LABEL}}", esc(spec.get("section_label", "本次更新 · What's New")))
            .replace("{{ICON_BLOCK}}", icon_block)
            .replace("{{CARDS}}", cards_html))

    html_path = workdir / "release-card.html"
    html_path.write_text(page, encoding="utf-8")

    png_path = workdir / "release-card.png"
    browser = find_browser()
    file_url = html_path.as_uri()
    cmd = [
        browser, "--headless=new", "--disable-gpu", "--no-first-run",
        "--hide-scrollbars", "--force-device-scale-factor=1",
        f"--window-size={CANVAS_W},{CANVAS_H}",
        f"--screenshot={png_path}", file_url,
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    from PIL import Image
    im = Image.open(png_path).convert("RGB")
    im = im.crop((0, 0, CANVAS_W, CANVAS_H))

    out_path = (root / args.out).resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    im.save(out_path, "WEBP", quality=args.quality, method=6)

    kb = out_path.stat().st_size // 1024
    print(f"webp: {out_path}")
    print(f"size: {im.size[0]}x{im.size[1]}  KB: {kb}")
    if kb > 1536:
        print("WARNING: 截图超过 1536KB 上限，请降低 quality 或精简内容", file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    main()
