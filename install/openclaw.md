# OpenClaw 安装

本页对应 v3.0.0。手动升级时先用新的空目录收集四个运行文件，核对本地定制后再替换旧安装；仅覆盖入口会留下旧参考文件。

## mini / lite / full 怎么选

- `mini`：把 [`dist/shuorenhua-mini.md`](../dist/shuorenhua-mini.md) 放进一次性 prompt 或 `SOUL.md` 的风格段；它不含 skill 元数据，不参与自动发现，也不含修订稿。
- `lite`：只放 [`SKILL.md`](../skills/shuorenhua/SKILL.md)，适合 token 紧张或只做基础改写。
- `full`：放 `SKILL.md`、`references/editing-guide.md`、`references/examples.md`、`references/revision.md` 四个文件。修订稿依赖 `revision.md`，目前尚未在 OpenClaw 实测验证，使用时请核对改动清单与原文。

## 1. 把 skill 放进 workspace

```bash
mkdir -p workspace/skills/shuorenhua/references
cp skills/shuorenhua/SKILL.md workspace/skills/shuorenhua/
cp skills/shuorenhua/references/editing-guide.md skills/shuorenhua/references/examples.md skills/shuorenhua/references/revision.md workspace/skills/shuorenhua/references/
```

## 2. 触发方式选一个

**方式 A：按需触发（默认）**

放进 `workspace/skills/` 后，OpenClaw 会按 `name` 和 `description` 自动识别。对话里说「用说人话规则改写」即可触发。

**方式 B：设为对外文本默认规则**

在 `workspace/SOUL.md` 中添加：

```markdown
## 说人话
所有对外文本（消息、文档、摘要、公开写作）遵循 `skills/shuorenhua/SKILL.md` 的规则。
内部技术输出（代码、日志、配置）不受约束。
```

## 3. 如果 OpenClaw 跑在另一台虚拟机上

只在通过 Git 同步工作区时需要这一步。

```bash
git add workspace/skills/shuorenhua
git commit -m "feat: add shuorenhua skill"
git push
```

虚拟机上再执行 `git pull`，或等它自动拉取。

## 常用说法

- `用说人话改这段，删掉套话，保留我的口气。不要合并句子。`
- `根据下面的要点写一条群通知。时间和地点都要写，没定的标待补。`
- `只标出这段话里读不懂的地方，先别改写。`

有文件工具时，可以在工作区根目录放一份 [`.shuorenhua.md`](../.shuorenhua.md)，写上不能改的术语。

**想先看清单**，请说 `用说人话修订 docs/post.md，只给清单，不改文件。` 直接指定文件要修订时，有编辑权限就会写回文件，包括标为「猜的」的改动。核对后在同一对话里回 `只留稳妥的`、`撤销 2、5` 或 `全部撤销`。

## 手动检查

用来确认规则已生效（应去掉「值得注意的是」，保留超时从 30 秒改为 60 秒的关系）：

```text
用说人话规则改写这段文本：值得注意的是，接口超时从 30 秒改为 60 秒。
```
