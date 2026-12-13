# Antigravity 与桌面快捷键（PopClip / Bob / Raycast）

本页对应 v3.0.0。以下是接入示例，桌面扩展未逐一实测。请用所装扩展的变量选择器插入选中文本。调用在线模型会把选中的文字交给相应服务。

## Antigravity（IDE / CLI）

### 方式 1：一行安装（推荐）

```bash
npx skills add MrGeDiao/shuorenhua
```

或把 `skills/shuorenhua/` 下的四个运行文件复制到 `~/.agents/skills/shuorenhua/`（或项目 `.agents/skills/shuorenhua/`）：

```bash
mkdir -p ~/.agents/skills/shuorenhua/references
cp skills/shuorenhua/SKILL.md ~/.agents/skills/shuorenhua/
cp skills/shuorenhua/references/editing-guide.md skills/shuorenhua/references/examples.md skills/shuorenhua/references/revision.md ~/.agents/skills/shuorenhua/references/
```

不要把整个开发仓库软链接进 skills 扫描目录，避免 `tasks/` 下的历史快照被加载为同名 skill。

### 方式 2：单次命令行调用（`agy`）

```bash
agy -p "按 skills/shuorenhua/SKILL.md 去掉下面这段的 AI 味，只交正文：……" --model claude-opus-5-5-medium
```

给它几条笔记，试试「按下面的要点写封邮件，发给客户」。常用术语可以放在工作区根目录的 [`.shuorenhua.md`](../.shuorenhua.md) 里。

要修订本地文件，先试 `用说人话看看 docs/post.md，只给修订清单，不改文件。` 直接指定文件要修订，有编辑权限时会写回，包括「猜的」那些改动。看过差异后，回 `只留稳妥的` 就能撤销猜测。

---

## PopClip（macOS 划词即改）

适合在浏览器、飞书、Notion、邮件客户端里随手划词去套话。

1. 安装支持自定义 Prompt 的 AI 扩展（如 PopClip 官方 ChatGPT / OpenAI / Anthropic 扩展，或自定义 Shell / Shortcut 扩展）。
2. 将 [`dist/shuorenhua-mini.md`](../dist/shuorenhua-mini.md) 的全文设为 System Prompt（1,500 字符以内，适合单次划词）。
3. User Prompt 模板设为：`去掉下面这段文字的 AI 味，保留原意和我的口气，只交改好的正文：\n\n{popclip text}`。
4. 选中文本 → 点击 PopClip 图标 → 自动替换或复制到剪贴板。

> 划词单次改写适合 1,000 字以内的短中文本；长文或含大量行业黑话、需要逐条拍板的文稿，建议使用 CLI / IDE 的**修订模式**。

---

## Bob（macOS 划词 / 截图改写）

Bob 支持自定义 OpenAI / Claude / Gemini 兼容服务，把「说人话」配成一个独立润色服务即可一键呼出：

1. 在 Bob `偏好设置 → 服务` 中新增一个 LLM 文本服务（如 OpenAI / Claude / DeepSeek 兼容接口）。
2. 将 `系统提示词（System Prompt）` 填入 [`dist/shuorenhua-mini.md`](../dist/shuorenhua-mini.md) 的全部内容。
3. 将 `用户提示词（User Prompt）` 设为：`按系统规则清理下面这段文字的套话和 AI 味，保留原意、术语和作者语气，只输出改写后的正文：\n\n$TEXT`。
4. 绑定全局快捷键（如 `Option + R`），任意应用里选中文本即可弹窗对照原文查看改稿。

---

## Raycast（AI Command / Quicklink）

### 方案 A：Raycast AI Command（需 Raycast Pro）

1. 打开 Raycast → `Create AI Command`。
2. 名称填 `说人话：去 AI 味`，将 [`dist/shuorenhua-mini.md`](../dist/shuorenhua-mini.md) 粘贴到 Prompt 头部，末尾接：

```text
---
请按上述规则清理下面这段文字的 AI 味，保留原意与作者语气，只输出改好的正文：

{selection}
```

3. 绑定快捷键后，在任意编辑器或浏览器选中文字即可一键原地替换。

### 方案 B：Raycast Script Command（免 Raycast Pro，直接走本地 CLI）

新建可执行脚本 `shuorenhua-clipboard.sh` 放入 Raycast Script Commands 目录，读取剪贴板并调用本地 `agy`：

```bash
#!/bin/bash
# @raycast.schemaVersion 1
# @raycast.title 说人话：清理剪贴板
# @raycast.mode fullOutput

TEXT="$(pbpaste)"
if [ -z "$TEXT" ]; then
  echo "剪贴板为空"
  exit 1
fi

PROMPT="请读取 ~/.agents/skills/shuorenhua/SKILL.md，把下面这段去掉 AI 味，保留原意和我的口气，只交改好的正文：

$TEXT"

agy -p "$PROMPT" --model claude-opus-5-5-medium
```

---

## 免安装网页演武场

[下载演武场](https://github.com/MrGeDiao/shuorenhua/releases/download/v3.0.0/index.html)，用浏览器打开。可以对比新旧两版改过的稿子，也可以把自己的材料和要求拼成一条指令，复制到对话里用。

有了修订清单，把原文和清单贴回来，勾选想保留的改动。预览满意后，把生成的口令发回原对话。页面只在本地处理文字，不会改动你的文件。[查看源码](../docs/index.html)
