#!/usr/bin/env python3
"""
Orca 插件发布流程：查状态 → 改版本号 → 写 changelog → 打 git tag。

子命令（除 tag 外默认写文件；tag 默认 dry-run，加 --apply 才真正提交打标）：

    python release.py status                         # 当前版本 / 最新 tag / 未提交改动
    python release.py bump --version 0.2.3           # 显式版本号
    python release.py bump --bump patch              # 或 patch|minor|major 自动 +1
    python release.py changelog --spec spec.json     # 按 spec 的 sections 插入 changelog 块
    python release.py tag                            # dry-run：打印将执行的 git 命令
    python release.py tag --apply                    # 真正提交并打 annotated tag

spec.json 即版本截图用的同一份 spec（见 render_release_card.py），其
sections[].chip 作为 changelog 小节标题，sections[].items 作为条目。
"""

import argparse
import json
import re
import subprocess
import sys
from datetime import date
from pathlib import Path

SEMVER = re.compile(r"^(\d+)\.(\d+)\.(\d+)$")


def parse(v: str):
    m = SEMVER.match(str(v).strip())
    return tuple(int(x) for x in m.groups()) if m else None


def compare(a, b):
    return (a > b) - (a < b)


def bump_version(cur, part):
    major, minor, patch = cur
    if part == "major":
        return (major + 1, 0, 0)
    if part == "minor":
        return (major, minor + 1, 0)
    return (major, minor, patch + 1)


def run_git(root: Path, args: list[str], check: bool = True) -> str:
    p = subprocess.run(
        ["git", *args], cwd=root, capture_output=True, text=True,
        check=check, encoding="utf-8", errors="replace",
    )
    return p.stdout.strip()


def load_manifest(root: Path) -> dict:
    return json.loads((root / "orca-plugin.json").read_text(encoding="utf-8"))


def save_manifest(root: Path, man: dict) -> None:
    (root / "orca-plugin.json").write_text(
        json.dumps(man, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )


def cmd_status(root: Path) -> None:
    man = load_manifest(root)
    cur = man.get("version", "?")
    print(f"manifest version: {cur}")

    try:
        tags = [t for t in run_git(root, ["tag", "--list"]).splitlines() if t.strip()]
    except subprocess.CalledProcessError:
        tags = []
    tagged = []
    for t in tags:
        v = parse(t.lstrip("v"))
        if v:
            tagged.append((v, t))
    tagged.sort()
    latest = tagged[-1][1] if tagged else "(无)"
    print(f"latest tag: {latest}")

    if tagged:
        try:
            since = run_git(root, ["log", "--oneline", f"{latest}..HEAD"]).splitlines()
            print(f"commits since {latest}: {len(since)}")
            for line in since[:10]:
                print("  " + line)
        except subprocess.CalledProcessError:
            pass

    dirty = run_git(root, ["status", "--porcelain"]).splitlines()
    print(f"dirty files: {len(dirty)}")
    for line in dirty[:20]:
        print("  " + line)


def cmd_bump(root: Path, version: str | None, part: str | None, dry_run: bool) -> None:
    man = load_manifest(root)
    cur = parse(man["version"])
    if not cur:
        raise SystemExit(f"清单版本号无法解析: {man['version']}")

    if version:
        target = parse(version)
        if not target:
            raise SystemExit(f"版本号不是 semver: {version}")
    elif part:
        target = bump_version(cur, part)
    else:
        raise SystemExit("需要 --version 或 --bump")

    if compare(target, cur) <= 0:
        raise SystemExit(f"目标版本 {'.'.join(map(str, target))} 不高于当前 {man['version']}")

    target_str = ".".join(map(str, target))
    print(f"版本号: {man['version']} → {target_str}")
    if dry_run:
        print("(dry-run) 未写入 orca-plugin.json")
        return
    man["version"] = target_str
    save_manifest(root, man)
    print("已写入 orca-plugin.json")


def render_changelog_block(spec: dict, today: str) -> str:
    version = spec["version"]
    lines = [f"## [{version}] - {today}", ""]
    for sec in spec.get("sections", []):
        title = sec.get("chip") or sec.get("title")
        if title:
            lines.append(f"### {title}")
        for item in sec.get("items", []):
            lines.append(f"- {item}")
        lines.append("")
    return "\n".join(lines).rstrip() + "\n\n"


def cmd_changelog(root: Path, spec_path: Path, date_str: str | None, dry_run: bool) -> None:
    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    today = date_str or date.today().isoformat()
    block = render_changelog_block(spec, today)

    cl = root / "changelog.md"
    if not cl.exists():
        raise SystemExit("changelog.md 不存在，请先创建头部说明")

    text = cl.read_text(encoding="utf-8")
    if re.search(rf"^## \[{re.escape(spec['version'])}\]", text, re.M):
        raise SystemExit(f"changelog.md 已存在 [{spec['version']}] 块，跳过")

    m = re.search(r"^## \[", text, re.M)
    if m:
        new_text = text[:m.start()] + block + text[m.start():]
    else:
        new_text = text.rstrip() + "\n\n" + block

    if dry_run:
        print("(dry-run) 将插入以下 changelog 块：\n")
        print(block)
        return
    cl.write_text(new_text, encoding="utf-8")
    print(f"已向 changelog.md 插入 [{spec['version']}] 块")


def release_files(root: Path, version: str) -> list[Path]:
    files = [root / "orca-plugin.json", root / "changelog.md"]
    shot = root / "hosts" / "orca" / "media" / f"release-notes-{version}.webp"
    if shot.exists():
        files.append(shot)
    return [f for f in files if f.exists()]


def cmd_tag(root: Path, apply: bool, message: str | None) -> None:
    man = load_manifest(root)
    version = man["version"]
    ver = parse(version)
    if not ver:
        raise SystemExit(f"清单版本号无法解析: {version}")
    tag = f"v{version}"

    existing = run_git(root, ["tag", "--list", tag]).splitlines()
    if existing:
        raise SystemExit(f"tag {tag} 已存在，停止")

    files = release_files(root, version)
    rel_paths = [str(f.relative_to(root)) for f in files]
    msg = message or f"release: {version}"
    tag_msg = f"JB Git {version}"

    print("计划执行：")
    print("  git add " + " ".join(rel_paths))
    print(f'  git commit -m "{msg}"')
    print(f'  git tag -a {tag} -m "{tag_msg}"')

    if not apply:
        print("\n(dry-run) 未提交、未打标。确认无误后加 --apply。")
        return

    run_git(root, ["add", *rel_paths])
    run_git(root, ["commit", "-m", msg])
    run_git(root, ["tag", "-a", tag, "-m", tag_msg])
    print(f"\n已提交并打标 {tag}")
    print("后续手动步骤：")
    print(f"  git push origin {tag}")
    print("  若需要强制升级提示，在 updates 分支更新 versions.json 的 latest/minimum/note")


def main() -> None:
    ap = argparse.ArgumentParser()
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--plugin-root", default=".")
    sub = ap.add_subparsers(dest="cmd", required=True)

    sub.add_parser("status", parents=[common])

    p_bump = sub.add_parser("bump", parents=[common])
    p_bump.add_argument("--version")
    p_bump.add_argument("--bump", choices=["major", "minor", "patch"])
    p_bump.add_argument("--dry-run", action="store_true")

    p_cl = sub.add_parser("changelog", parents=[common])
    p_cl.add_argument("--spec", required=True)
    p_cl.add_argument("--date")
    p_cl.add_argument("--dry-run", action="store_true")

    p_tag = sub.add_parser("tag", parents=[common])
    p_tag.add_argument("--apply", action="store_true")
    p_tag.add_argument("--message")

    args = ap.parse_args()
    root = Path(args.plugin_root).resolve()

    if args.cmd == "status":
        cmd_status(root)
    elif args.cmd == "bump":
        cmd_bump(root, args.version, args.bump, args.dry_run)
    elif args.cmd == "changelog":
        cmd_changelog(root, Path(args.spec), args.date, args.dry_run)
    elif args.cmd == "tag":
        cmd_tag(root, args.apply, args.message)


if __name__ == "__main__":
    main()
