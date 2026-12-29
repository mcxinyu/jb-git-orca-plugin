---
name: orca-plugin-release
description: Orca 插件发布流水线：改版本号、写 changelog、生成版本更新截图、打 git tag。适用于发布新版本、升级版本号、整理更新日志、生成 release notes 卡片、为插件仓库创建发布标签，以及校验插件 cover/screenshot/icon 图片规格。Triggers include "发布新版本", "bump 版本号", "写 changelog", "打 tag", "release notes 截图", "Orca 插件发布流程", "校验插件图片规格".
---

# Orca 插件发布流程

## 适用范围

面向含 `orca-plugin.json` 的 Orca 插件仓库，按固定顺序完成一次发布：版本号 → changelog → 版本截图 → git tag。除 `tag --apply` 外，脚本默认 dry-run 或直接写工作区，不会自动 push。

## 共用 spec JSON

版本截图与 changelog 共用一份 spec，放在 `.orca/shots/release-spec.json`：

```json
{
  "plugin_name": "JB Git",
  "version": "0.2.3",
  "tagline": "IntelliJ IDEA 风格 Git：提交、Log 提交图、差异对比与 blame 行标注",
  "date": "2026-12-29",
  "engines": "Orca >= 1.4.291 · MIT",
  "repo": "github.com/mcxinyu/jb-git-orca-plugin",
  "footer_left": "完整更新日志见 CHANGELOG.md",
  "section_label": "本次更新 · What's New",
  "icon": "hosts/orca/icons/git.png",
  "sections": [
    {"chip": "新增", "hint": "Added",
     "items": ["提交成功后清空提交信息输入框。"]}
  ],
  "rows_title": "已本地化的字段示例",
  "rows_hint": "Localized fields in this release",
  "rows": [
    {"field": "面板标题", "value": "Commit", "zh": "提交"}
  ]
}
```

- `sections[].chip` 同时作为 changelog 小节标题和截图卡片标题；`items` 支持反引号行内代码。
- `rows` 可选，只用于截图；`rows` 为空时第二张卡片不渲染。
- 条目只写本次发布包含的改动，依据 `git log <上一tag>..HEAD` 归纳，不补写未发布功能。

## 发布步骤

### 0. 查看当前状态

```bash
python scripts/release.py status --plugin-root .
```

确认清单版本、最新 tag、自上一 tag 以来的提交与未提交改动。

### 1. 改版本号

```bash
# 显式版本号，或 --bump major|minor|patch；先加 --dry-run 预览
python scripts/release.py bump --plugin-root . --version 0.2.3
python scripts/release.py bump --plugin-root . --bump patch
```

只更新 `orca-plugin.json` 的 `version`；脚本校验 semver 且新版本必须高于当前。仓库里没有第二处硬编码版本号（发布前可 grep 确认）。

### 2. 写 changelog

```bash
python scripts/release.py changelog --plugin-root . --spec .orca/shots/release-spec.json
```

在 `changelog.md` 最顶部插入 `## [x.y.z] - 日期` 块（日期默认今天，可用 `--date` 指定）；已存在同版本块时跳过。

### 3. 输出版本截图

```bash
python scripts/render_release_card.py \
  --spec .orca/shots/release-spec.json \
  --template <skill-dir>/assets/release-card.html \
  --plugin-root . \
  --out hosts/orca/media/release-notes-<version>.webp
```

然后在 `orca-plugin.json` 的 `screenshots` 追加一条：`path`、`alt`（1–160 字符）、`caption`（≤120 字符），文案风格与既有条目保持双语。校验：

```bash
orca plugin validate .
python scripts/validate_media.py --plugin-root .
```

目视检查 webp 无溢出、无裁切；超 1536 KB 时降低 `--quality` 或精简条目。

### 4. 打 git tag

先 dry-run 查看将提交的文件与命令：

```bash
python scripts/release.py tag --plugin-root .
```

确认后真正提交并打 annotated tag：

```bash
python scripts/release.py tag --plugin-root . --apply
```

- 发布提交只含 `orca-plugin.json`、`changelog.md`、对应版本截图；`.agents/`（本 skill）与 `.orca/`（中间产物）不进发布提交。
- tag 命名 `vX.Y.Z`；同名 tag 已存在则停止。
- 脚本不 push。发布后手动：`git push origin vX.Y.Z`；若需要强制升级提示，再到 `updates` 分支更新 `versions.json` 的 `latest` / `minimum` / `note`。

## 资源

- `assets/release-card.html`：截图卡片模板（配色、字号、间距已固化，不要另起风格）。
- `scripts/release.py`：status / bump / changelog / tag 子命令。
- `scripts/render_release_card.py`：spec → 1600×1000 webp。
- `scripts/validate_media.py`：cover/screenshot/icon 尺寸、体积、文案长度、数量与总量校验。
- `references/orca-image-rules.md`：图片硬性规格、配色字号表与内容取舍规则；改动卡片风格前先读它。
