# Cursor / Windsurf 安装

本页对应 v3.0.0。手动升级时先用新的空目录收集四个运行文件，核对本地定制后再替换旧安装；仅覆盖入口会留下旧参考文件。

## mini / lite / full 怎么选

- `mini`：把 [`dist/shuorenhua-mini.md`](../dist/shuorenhua-mini.md) 粘贴进单次聊天或临时 Rule（不含修订稿）。
- `lite`：只加载 [`SKILL.md`](../skills/shuorenhua/SKILL.md)，适合日常去套话和轻量审稿（不含修订稿）。
- `full`：加载 `SKILL.md`、`references/editing-guide.md`、`references/examples.md`、`references/revision.md` 四个文件。支持贴文字出修订稿，也支持用编辑工具直接修改本地文件（目前尚未在 Cursor / Windsurf 内单独跑测试，使用时请核对改动清单与文件 Diff）。

## 方式 0：一行安装（推荐）

```bash
npx skills add MrGeDiao/shuorenhua
```

先试这条；需要把文件手动放进 `.cursor/rules` 或 `.windsurf/rules` 目录时，用下方命令。

## 方式 1：项目 Rules

只装入口（`lite` 用法）：

```bash
# Cursor
mkdir -p .cursor/rules
cp skills/shuorenhua/SKILL.md .cursor/rules/shuorenhua.md

# Windsurf
mkdir -p .windsurf/rules
cp skills/shuorenhua/SKILL.md .windsurf/rules/shuorenhua.md
```

需要使用编辑边界、改写对照或修订稿时，再把参考文件复制进去，升级为 `full` 用法：

```bash
# Cursor
mkdir -p .cursor/rules/references
cp skills/shuorenhua/references/editing-guide.md skills/shuorenhua/references/examples.md skills/shuorenhua/references/revision.md .cursor/rules/references/

# Windsurf
mkdir -p .windsurf/rules/references
cp skills/shuorenhua/references/editing-guide.md skills/shuorenhua/references/examples.md skills/shuorenhua/references/revision.md .windsurf/rules/references/
```

## 方式 2：全局 Rules

在 Cursor Settings > Rules 中粘贴 `SKILL.md`（或上下文紧张时粘贴 `dist/shuorenhua-mini.md`）的内容。

## 在编辑器里改一篇稿子

先打开稿子，在对话里点名规则。比如 `用说人话看 docs/post.md，只给修订清单，不改文件。`

想直接改，可以说 `用说人话修订 docs/post.md，给我清单。` Agent 有编辑权限时会写回文件，包括「猜的」那些改动。先看编辑器里的差异，再回 `只留稳妥的`、`撤销 2、5` 或 `全部撤销`。贴文字要修订稿时，清单和全文都在对话里。

还没写稿子，可以选中一段 diff，让它「根据这段改动写一条更新日志」。产品名总被改错，就写进项目根目录 [`.shuorenhua.md`](../.shuorenhua.md) 的「不动」一栏。

## 手动检查

用来确认规则已加载（应去掉「值得注意的是」，保留超时从 30 秒改为 60 秒的关系）：

```text
用说人话规则改写这段文本：值得注意的是，接口超时从 30 秒改为 60 秒。
```
