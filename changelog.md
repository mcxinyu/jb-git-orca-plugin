# 更新日志（Changelog）

根据 Git tags 整理，按版本倒序排列。`0.1.x` 为上游 [orca-git-plugin](https://github.com/omerfarukgzr/orca-git-plugin) 的发布记录；自 `0.2.0` 起，项目更名为 **JB Git** 并作为独立 fork 开发。

## [0.2.2] - 2026-12-29

### 文档与本地化
- 为 `orca-plugin.json` 中的 description、cover alt、screenshots 的 alt/caption、面板 title、命令 title、状态栏 tooltip 等字段补充中文翻译
- 版本号由 0.2.1 升至 0.2.2，JSON 格式统一展开为多行书写

## [0.2.1] - 2026-12-29

### 新增
- 提交成功后清空提交信息输入框

### 修复
- 切回 Log 和 Commit 面板时保留页面内容，避免闪烁
- 在样式表注入前预设主题属性，消除首帧闪色

### 变更
- 将 Git 面板重命名为 Log
- 为预发布更新插件版本号（0.2.1）

## [0.2.0] - 2026-12-03

### 变更
- 将 Hay Git 更名为 **JB Git**，产品名、插件 id、作者与仓库地址统一更新为 `jb-git-panel` / `mcxinyu/jb-git-orca-plugin`，确立为独立 fork；版本号升至 0.2.0
- 新增 `README.en.md`（英文），原 `README.md` 改为中文并互链；`NOTICE.md` 同步更名；更新 URL 与 catalog 示例指向新仓库；`.gitignore` 增加 `*.gitpanel`

### 新增
- 简体中文界面（zh-CN）：新增完整翻译表（面板、编辑器及全部 UI 字符串）、`ymd` 日期格式；未显式选择语言时跟随 Orca 界面语言（中文默认简体中文，其余默认英文），用户可随时更改
- 浅色主题：新增 IntelliJ Light 与 Default Light 两套皮肤，覆盖面板、弹窗、diff、合并、分支图与代码高亮；图标表拆分为暗/亮两套，主题检测按 light → dark → 系统偏好三级回退；`NOTICE.md` 补充 IntelliJ 浅色资源与图标来源

### 修复
- 修正 zh-CN 翻译并修复 CJK 竖排标签渲染：统一术语（cherry-pick「挑选」、stash「暂存」、tag「标签」），修正多处误译，中文环境下取消 `.gl-bstrip-label` 的 180° 旋转
- 修复 Windows 下调用 SSH 失败：在 win32 平台为 git 注入 `core.sshCommand=ssh` 以使用 Git 自带 ssh.exe，并补全 `HOME`、`USERPROFILE`、`APPDATA`、`LOCALAPPDATA` 及 `HTTP(S)_PROXY` 等环境变量

## [0.1.14] - 2026-11-19

- 插件本体无变更；此版本用于验证从 0.1.13 升级的更新路径

## [0.1.13] - 2026-11-19

- Changes 行显示新增与删除行数（`+n −n`）
- 从 Orca 社区 catalog 读取最新版本，Options 菜单新增「Check for Updates…」
- 在关联 worktree 中也可于中心标签页打开其他 worktree 的 diff
- Worktrees 标签去掉圆点
- 缩短 Report a Problem 链接，避免 GitHub 登录页拒绝跳转

## [0.1.12] - 2026-11-17

- 窄面板头部改为两行，避免项目名与分支名被截断
- worktrees 标签显示「PR」及其数量
- 显示其他 worktree 的提示条不再截断名称
- 分支菜单改为单击打开，而非指针悬停时打开

## [0.1.11] - 2026-11-17

- 更名为 **Hay Git**
- 新增 Report a Problem：可附带截图、插件自身日志，并预填 GitHub issue 内容
- 有新版本时提示更新；Options 菜单显示语言与版本
- 加快 worktree 列表

## [0.1.10] - 2026-11-17

- 其他 worktree 的 diff 在中心标签页打开
- 多个项目的主工作区可通过终端加以区分
- 窄 Log 的提交图连线跟随指针

## [0.1.9] - 2026-11-16

- 新增 Stash 标签页
- 状态栏显示当前聚焦的仓库
- 对已在其他位置检出的分支提供 Show Worktree

## [0.1.8] - 2026-11-16

- 修复无分支仓库的 Log 不显示提交说明的问题（提交图宽度为 `NaN`）

## [0.1.7] - 2026-11-16

- 移除 Blame 自定义编辑器（大幅缩短插件所请求的权限列表），并精简插件描述

## [0.1.6] - 2026-11-16

- 更名为 HayBrains Git
- worktree 列表支持就地查看另一个 worktree
- 支持列出图片

## [0.1.5] - 2026-11-16

- 移除 Seti 图标主题，改用 Orca 自带的文件图标

## [0.1.4] - 2026-11-16

- Blame 视图的文件类型列表与 Orca catalog 可显示的类型保持一致

## [0.1.3] - 2026-11-16

- 采用 Orca 文件图标与 Geist 字体
- 在 Source 旁新增 Blame 视图
- 减小插件包体积

## [0.1.2] - 2026-11-16

- 添加 MIT 许可证

## [0.1.1] - 2026-11-15

- diff 与文件视图跟随 Orca 的编辑器字体

## [0.1.0] - 2026-11-15

- 首个版本：Git Panel for Orca 0.1.0
