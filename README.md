# JB Git for Orca

中文 | [English](README.en.md)

JB Git 是面向 [Orca](https://github.com/stablyai/orca) 的 IntelliJ IDEA 风格 Git 工具窗口：针对当前聚焦工作区的仓库，提供本地改动与提交、带提交图的 Log 日志，以及分支、合并、变基（含交互式变基）和冲突解决等功能。

JB Git fork 自 [orca-git-plugin](https://github.com/omerfarukgzr/orca-git-plugin)。此后已拆分出来独立开发；部分功能之后仍可能不时从上游同步过来。

本插件为独立项目，与 JetBrains 或 Orca 的开发者无隶属关系，也未获其背书。

## 安装

```sh
orca plugin install mcxinyu/jb-git-orca-plugin
```

插件会执行代码，因此 Orca 会以 `approval_required` 停下来，列出将授予插件的权限，并打印带 `--approve <fingerprint>` 的同一条命令。请阅读授权内容，然后运行该命令。后续升级：`orca plugin update`。

需要 Orca 1.4.248 或更高版本，以及 `PATH` 中的 `git`。已在 macOS 上开发和测试。

## 功能

- **Commit** 面板（右侧边栏）：本地改动树（含未跟踪文件）、差异预览、提交、修补提交（amend）、提交并推送、回滚。把文件在“未跟踪文件”和“改动”之间拖动，可将其加入或移出暂存。
- **Git** 面板（右侧边栏）：带提交图的 Log、筛选、提交详情与改动文件，以及分支面板。检出、新建分支、合并、变基、交互式变基、拣选（cherry-pick）、还原（revert）、重置、改写提交说明（reword）、压缩（squash）、fetch、pull、push。布局会随面板宽度自适应（单栏、双栏，或 IntelliJ 的三栏）。
- **中心标签页**：diff、某个版本的文件、文件历史、比较，或某个版本的仓库，会在 Orca 中央区域作为标签页打开。“+ ▸ Git” 会把整个工具窗口作为一个标签页打开。
- **冲突**：冲突对话框和三栏合并工具。未完成的合并、变基或拣选会始终显示，且始终可以中止。
- **标注**（blame）：在文件视图中显示，并会在你点击的那一行末尾显示行内 blame。
- **Console**：插件执行的每一条 `git` 命令，按原样显示。
- **Worktree（工作树）**：当仓库有多个工作树时（例如每个 agent 会话一个），面板头部会有一个小标签（“PR”及其数量），列出它们各自的 branch 及改动数量。选择其中一个即可在同一面板中查看其改动和 Log，而无需检出任何内容；会有一条提示条标明它，并可带你返回。它的 diff 也会在中心标签页中打开，并注明所显示的工作树。
- **Stash（暂存）**：IntelliJ 的 Stash 对话框（Git ▸ Stash Changes…）以及 Commit 旁的 Stash 标签页，可查看每个 stash 的文件、差异，以及 Apply、Pop、Unstash…（也可作为新分支）、Drop 和 Clear。被 Drop 或 Clear 的 stash 会保留 14 天，可用 Restore 恢复；Smart Checkout 自身的 stash 会按其 id 放回，绝不会用其他会话的。
- **状态栏**：当前聚焦工作区的 branch、本地改动数量以及待推送和待拉取的提交（`feature/x *5 ↑2 ↓1`）、正在进行的操作（`Pushing… 42%`），以及以警告色显示的进行中的合并、变基或冲突。点击它（或运行 “JB Git: Show Git Panel”）即可调出右侧边栏中的 Git 面板。
- **报告问题**：位于每个面板右上角的 ⋮ 菜单中。它会显示报告内容包含什么（版本、插件自身对其调用的日志、错误与耗时，以及 Orca 如何以种类和计数描述聚焦工作区；不含文件夹、项目、分支或文件名），让你在下方填写自己的描述，并打开本仓库在 GitHub 的新建 issue 页面并预填内容，或复制文本。在 macOS 上，它还可截屏，最多六张（拖到对话框、点击选择文件，或粘贴一张），并将它们作为一张图片放到你的剪贴板，以便粘贴到该页面。在你于该页面提交前，不会发送任何内容。
- **更新**：当有新版本发布时，⋮ 按钮会显示一个圆点，其菜单中会出现一行 “Update to …”。当你的版本存在某个由新版本修复的严重问题时，会弹出一个对话框提示你更新，每天最多一次。不会有任何锁定：“Later” 会关闭它，面板照常工作。
- 默认英文（未做选择时会跟随 Orca 的界面语言）；可在每个面板右上角的 ⋮ 菜单中选择 Türkçe 和简体中文，该菜单也会显示已安装的版本。
- **明暗两种主题，两套皮肤**：跟随 Orca 自身的明/暗界面，或在 ⋮ 菜单的 Appearance 组中选择（设置位于完整 Git 窗口中）：Default Dark、Default Light、IntelliJ Dark、IntelliJ Light。“Follow Orca” 为默认，会随 Orca 主题变化。IntelliJ 皮肤使用 IntelliJ 的 New UI 调色板；Default 皮肤在两种模式下都保留本插件暖色调的表面。
- **你的编辑器字体**：diff、带 blame 的文件视图和 Console 使用 Orca 文件编辑器的字体族、字号和行高（含 Settings 与编辑器缩放），并在其更改时跟随（Orca 1.4.256 或更高版本；旧版本保留插件自己的字体）。
- **Orca 的外观**：面板使用 Orca 默认界面字体 Geist，文件图标使用 Orca 自带文件浏览器所绘制的图标。Orca 不会告知插件界面字体或图标主题已更改，因此面板始终显示 Orca 的默认外观。

## 安全网

插件执行真实的 `git` 命令，包括破坏性命令（回滚、硬重置、强制检出、中止）。在某个操作丢弃内容之前，该内容会被保存到 `<repository>/.git/git-panel/trash`，通知中会提供 **Restore**。最多保留最近 30 条，最多 14 天。

若回答为“无法完成”或“请先移动这些”，则仓库中未发生任何改动。

与 git 的一个有意差别：当被*忽略*的文件挡在检出或合并的路上时，git 会静默覆盖它。本插件会先询问，若确认继续，则把该文件的内容移至上文的 trash。

## 它请求的权限

- `trusted-worker`：引擎在独立的 Node.js 进程中以你的用户身份运行 `git`。
- `workspace:read`：哪个工作区处于聚焦、工作区及其文件夹列表，以及它们的更改事件。当多个工作区同名（每个项目的主工作树都叫 `main`）而 Orca 未指明哪个处于聚焦时，会读取其终端 id 以区分它们；不读取任何终端内容。
- `workspace:write`：仅用于在 Orca 编辑区打开文件或 diff 标签页。
- 一个状态栏条目和一个命令（“JB Git: Show Git Panel”）；有了状态栏条目，Orca 会在插件启用期间保持插件的 worker 运行。点击会运行 Orca 自身的命令行工具（`orca plugin open … --panel log`）来显示该面板。

网络：`git` 与你的远程仓库之间的通信，以及插件自身的一次请求。启动时以及每 6 小时，它会从本仓库读取一个小文件（`https://raw.githubusercontent.com/mcxinyu/jb-git-orca-plugin/updates/versions.json`），以了解最新版本以及仍应使用的最旧版本。该请求不携带关于你、你的机器或你的仓库的任何信息：无标识符、无查询参数、固定 User-Agent。没有网络时不会发生任何变化。“Update Now” 会为本插件运行 Orca 自身的 `orca plugin update`。“Report a Problem” 会在你点击时于浏览器中打开一个页面（插件打开网站前 Orca 会询问一次）；插件本身不发送任何内容。你添加到报告中的截图（macOS）会在该页面打开时通过系统的 `osascript` 放到你的剪贴板，供你粘贴到该页面；它会在 `~/.config/git-panel/report/` 下作为一个文件保留至多两分钟。

## 它把东西存放在哪里

| 位置 | 内容 |
|---|---|
| `<repository>/.git/git-panel/` | 上文的 trash、小型状态文件、diff 标签页背后的注释文件；被 Drop 的 stash 位于 `stash-trash/` 下，其 ref 为 `refs/git-panel/stash-trash/…`，用于 Restore |
| `~/.config/git-panel/` | 设置、某个终端 id 最近一次出现的文件夹（至多 300 条，用于区分同名工作区），以及 `log/`，每天一个文件（保留 7 天，每天至多 20 MB） |

日志保存 git 命令及其耗时和退出码、操作与页面错误。它不保存任何文件内容、diff 或提交说明文本，且会移除 URL 中的用户名和密码。

不会向任何工作树写入内容。

## 限制

- 不支持位于另一台机器上的工作区（SSH、WSL）；此时面板会显示仓库选择器。
- 当聚焦的工作区本身是一个链接工作树时，diff 会在面板内打开，而非中心标签页（Orca 仅对工作区内的文件打开中心标签页，且不会向工作树写入任何内容）。
- 工作树可以列出和查看，但不能创建、删除、锁定或清理（prune）。
- Orca 插件无法装饰 Orca 的 Source 编辑器，因此行内 blame 位于插件自己的文件视图（从 Git 或 Commit 面板打开的文件）中，而非文件的 Source 标签页。
- 不包含：changelists、shelve UI、补丁、拉取请求、管理工作树、提交检查、GPG、子模块 UI、按行提交文件。

## 本仓库

它按 Orca 加载插件时的原样保存该插件，发布自一个包含测试和构建工具的开发树。

| 路径 | 内容 |
|---|---|
| `orca-plugin.json` | 插件的清单 |
| `core/` | 引擎：Node.js，运行真实的 `git`，无 npm 依赖 |
| `ui/` | Web UI。`ui/orca-bundle.js` 和 `ui/css/orca-bundle.css` 是其纯脚本和样式表按顺序拼接而成，未压缩也未改动：每个部分位于一行 `/* ==== <file> ==== */` 之下（唯一压缩的部分是 highlight.js，按其作者分发时的形式）。`ui/git/boot.js` 启动 UI |
| `hosts/orca/` | worker 以及把两者连接到 Orca 的面板 |

许可证：MIT（[LICENSE](LICENSE)）。第三方文件保留各自的许可证：[NOTICE.md](NOTICE.md)。
