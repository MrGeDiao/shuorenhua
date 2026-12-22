# Codex 安装 / 使用

本页对应 v3.0.1。手动升级时先用新的空目录收集四个运行文件，核对本地定制后再替换旧安装；仅覆盖入口会留下旧参考文件。

## mini / lite / full 怎么选

- `mini`：只把 [`dist/shuorenhua-mini.md`](../dist/shuorenhua-mini.md) 作为一次性 prompt，适合上下文很紧时粘贴使用（不含修订稿）。
- `lite`：只加载 [`SKILL.md`](../skills/shuorenhua/SKILL.md)，适合单次快速去套话（不含修订稿）。
- `full`：加载 `SKILL.md`、`references/editing-guide.md`、`references/examples.md`、`references/revision.md` 四个文件。支持贴文字出修订稿，也支持直接修改本地文件；已在 Codex CLI 实测可用（`gpt-6.2-sol` 提的改动偏多，定稿前请重点核对清单，尤其是标「猜的」的条目）。

## 方式 0：一行安装（推荐）

```bash
npx skills add MrGeDiao/shuorenhua
```

只安装四个运行文件；加 `--global` 对所有项目生效。需要放进自定义目录或核对本地定制时，用下面的手动复制。

## 方式 1：项目内长期使用

```bash
mkdir -p shuorenhua/references
cp skills/shuorenhua/SKILL.md shuorenhua/
cp skills/shuorenhua/references/editing-guide.md skills/shuorenhua/references/examples.md skills/shuorenhua/references/revision.md shuorenhua/references/
```

在项目 `AGENTS.md` 里补清楚触发入口：

```markdown
## 写作风格
用户说「说人话」、要求去 AI 味、按材料起草或列修订清单时，遵循 `shuorenhua/SKILL.md`。
代码、日志、配置和命令输出不套用这份写作规则。
```

## 方式 2：全局安装

```bash
mkdir -p ~/.codex/skills/shuorenhua/references
cp skills/shuorenhua/SKILL.md ~/.codex/skills/shuorenhua/
cp skills/shuorenhua/references/editing-guide.md skills/shuorenhua/references/examples.md skills/shuorenhua/references/revision.md ~/.codex/skills/shuorenhua/references/
```

如需在全局 `~/.codex/AGENTS.md` 写触发提示，只写触发条件即可，不要把整份 `SKILL.md` 拼进全局规则，按需读取更稳。

## 方式 3：命令行单次改写

在源码目录直接调用（不改任何项目配置）：

```bash
# 日常去套话
codex exec -C . "读取 ./skills/shuorenhua/SKILL.md，把下面这段文字去掉套话并保留原意：..."

# 只标问题，不改写
codex exec -C . "读取 ./skills/shuorenhua/SKILL.md，只标出下面这段文字的问题，不改写：..."
```

## 第一次改文件，建议先看清单

```text
用说人话看看 docs/post.md，只给修订清单，不改文件。
```

想让 Codex 直接改，告诉它「用说人话修订 docs/post.md，给我改动清单」。有写入权限时，它会把改动写回文件，包括标着「猜的」的那几处。打开文件看一眼差异，再在原对话里选。

- `只留稳妥的` 会撤掉全部猜测。
- `撤销 2、5` 只撤掉这两处。
- `全部撤销` 恢复原稿。自己又动过文件的话，先核对差异。

把文字直接贴进对话要修订稿，会拿到清单和全文。[实测记录](../evals/results-v3.0.0.md)里有一处只差一个「的」就改反了意思。长文定稿前，别只看「猜的」。

## 也可以这样用

- 改稿 — `去掉套话，保留我的口气，不删句、不并句。代码块别动。`
- 起草 — `根据下面的 git diff 写一条更新日志。没测过的效果别写。`
- 项目偏好 — `读 README 和 CHANGELOG，帮我起一份 .shuorenhua.md。` 也可以[照着这份写](../.shuorenhua.md)。

## 手动检查

用来确认规则已加载（应去掉「值得注意的是」，保留超时从 30 秒改为 60 秒的关系）：

```text
用说人话规则改写：值得注意的是，接口超时从 30 秒改为 60 秒。
```
