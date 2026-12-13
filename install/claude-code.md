# Claude Code 安装

本页对应 v3.0.0。升级时请核对本地定制，并用新的运行文件替换旧安装。

## 方式 1：plugin 一键安装（推荐）

```text
/plugin marketplace add MrGeDiao/shuorenhua
/plugin install shuorenhua@shuorenhua
```

在 Claude Code 对话里执行这两条命令即可自动发现并按需触发。升级可在 `/plugin` 面板操作或运行 `claude plugin update shuorenhua`。

Git 插件会拉取源仓库，但只加载 `skills/shuorenhua/` 下的四个运行文件，评测和历史材料不会被加载。只需要独立运行目录时，用下面的手动复制方式。

## mini / lite / full 怎么选（手动使用时）

- `mini`：把 [`dist/shuorenhua-mini.md`](../dist/shuorenhua-mini.md) 贴进单次会话，适合上下文很紧时临时用（不参与自动发现，不含修订稿）。
- `lite`：只放 [`SKILL.md`](../skills/shuorenhua/SKILL.md)，适合轻量改写和审稿（不含修订稿）。
- `full`：放 `SKILL.md`、`references/editing-guide.md`、`references/examples.md`、`references/revision.md` 四个文件。支持贴文字出修订稿，也支持直接修改本地文件；[实测记录](../evals/results-v3.0.0.md)里有 Claude Code 的改稿和修订结果。完整验收没有通过，发布前的定向复查只用了 Codex。

手动升级时先用空目录收集四个运行文件，核对本地定制后再替换旧目录，避免残留旧版词表文件。

## 方式 2：项目级或全局手动复制

先克隆本仓库，在源码目录执行。项目级（随项目进版本管理，团队共享）：

```bash
mkdir -p .claude/skills/shuorenhua/references
cp skills/shuorenhua/SKILL.md .claude/skills/shuorenhua/
cp skills/shuorenhua/references/editing-guide.md skills/shuorenhua/references/examples.md skills/shuorenhua/references/revision.md .claude/skills/shuorenhua/references/
```

全局（当前机器所有项目可用）：

```bash
mkdir -p ~/.claude/skills/shuorenhua/references
cp skills/shuorenhua/SKILL.md ~/.claude/skills/shuorenhua/
cp skills/shuorenhua/references/editing-guide.md skills/shuorenhua/references/examples.md skills/shuorenhua/references/revision.md ~/.claude/skills/shuorenhua/references/
```

若用软链接跟随本地源码更新，请链接到单独抽取的运行目录（仅含这四个文件），**不要把整个开发仓库软链接进 skills 扫描目录**。

可选：若想在项目里限定只对外部文案触发，可在项目 `CLAUDE.md` 补一段说明：

```markdown
## 写作风格
用户说「说人话」、要求去 AI 味、按材料起草或列修订清单时，遵循 `.claude/skills/shuorenhua/SKILL.md`。
代码、日志、配置和命令输出不套用这份写作规则。
```

## 改稿或起草

```text
这篇文章发给老读者。删掉开头的客套话，我自嘲的那两句留着。
按下面的会议记录写一条群通知。日期没定，先空着。
读一下 README 和 CHANGELOG，帮我整理一份 .shuorenhua.md。
```

项目根目录的 [`.shuorenhua.md`](../.shuorenhua.md) 可以写明哪些术语别动、哪些套话要改。里面的语感样本只用来参考写法。

## 修订本地文件

想先看意见，可以说 `用说人话看一下 docs/post.md，只给修订清单，不改文件。`

如果直接说 `修订 docs/post.md，给我改动清单`，有编辑权限时它会直接写回文件，连「猜的」也会写进去。清单里先列猜测。对照文件差异看过后，可以回 `只留稳妥的` 撤销所有猜测，或回 `撤销 2、5` 只撤两条。要恢复原文，回 `全部撤销`。在原对话里操作。

直接贴文字要修订稿，会收到清单和全文。长文默认可以在段内删空句、合并重复句。得保留原来的句子结构时，加一句「不删句，不并句」。

## 手动检查

用来确认规则已生效（应去掉「值得注意的是」，完整保留超时从 30 秒改为 60 秒的关系）：

```text
用说人话规则改写：值得注意的是，接口超时从 30 秒改为 60 秒。
```
