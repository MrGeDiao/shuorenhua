# Cursor / Windsurf 安装

本页对应 v2.8.0。手动升级时先用新的空目录收集四个运行文件，核对本地定制后再替换旧安装；仅覆盖入口会留下旧参考文件。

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

## 常用说法

Rules 放进目录不等于会自动改写所有输出，使用时不用记英文参数，直接用中文说要求：

```text
用说人话规则把这段去掉套话，保留信息和我的口气：……
用说人话规则改写，别吹，写平实点：……
用说人话把 docs/post.md 的黑话都换成大白话，给我一份修订清单
用说人话彻底清理下面这段，黑话都换成大白话：……
先不要改写，只标出下面这段文字的问题：……
```

- **修订稿与撤销**：指定本地文件路径时，有编辑工具的 Agent 模式下会直接改文件并在对话里只返回改动清单；贴文字时则在回复里返回清单和完整修订稿。同一对话可回复 `撤销 2、5`、`撤销所有猜的`、`全部撤销`、`全收` 或 `再过一遍`。
- **控制改动范围**：程序代码块（含注释和文档字符串）默认逐字保留；约 1000 字以上的中文长文默认保留句段结构。也可直接说「可以删并重排」「不删句、不并句，只在句内改」「保留句数」，或说明缺出处的「研究表明」要不要删。

## 手动检查

用来确认规则已加载（应去掉「值得注意的是」，保留超时从 30 秒改为 60 秒的关系）：

```text
用说人话规则改写这段文本：值得注意的是，接口超时从 30 秒改为 60 秒。
```
