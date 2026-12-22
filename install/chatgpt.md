# ChatGPT / 通用 LLM 安装

本页对应 v3.0.1。

偶尔改一段话，直接[复制 mini](../dist/shuorenhua-mini.md)，和原文一起发过去。只有几条笔记也行，告诉它写给谁看。

也可以[下载演武场](https://github.com/MrGeDiao/shuorenhua/releases/download/v3.0.1/index.html)，在浏览器里打开。页面会把规则、你的要求和材料拼成一条指令。复制到对话里再发送，网页本身不会把稿子传出去。

## mini / lite / full 怎么选

- `mini`：粘贴 [`dist/shuorenhua-mini.md`](../dist/shuorenhua-mini.md)，适合一次性使用或字数限制严的输入框（1,500 字符以内，不含修订稿）。
- `lite`：只加载 [`SKILL.md`](../skills/shuorenhua/SKILL.md)，包含核心保真边界、写平实和交付要求（不含修订稿）。
- `full`：加载 [`SKILL.md`](../skills/shuorenhua/SKILL.md)、[`editing-guide.md`](../skills/shuorenhua/references/editing-guide.md)、[`examples.md`](../skills/shuorenhua/references/examples.md)、[`revision.md`](../skills/shuorenhua/references/revision.md) 四个文件。修订稿依赖 `revision.md`，目前尚未在 ChatGPT 上实测验证，使用时请核对改动清单与原文。

## ChatGPT

### 方案一：Projects（推荐长期使用）

1. 新建 Project。
2. 下载上面 `full` 的四个文件，上传到 Project Files；临时使用也可只放 `SKILL.md`。
3. 在 Project Instructions 中填入：

```text
按项目文件中 SKILL.md 的规则改稿，或按我提供的笔记起草。遇到语义边界或需要例子时，查阅 editing-guide.md 和 examples.md。用户要修订稿或要求彻底清理黑话时，先读 revision.md 并按其中格式交付。
```

### 方案二：直接贴进单次对话

在对话开头贴 [`dist/shuorenhua-mini.md`](../dist/shuorenhua-mini.md) 或 [`SKILL.md`](../skills/shuorenhua/SKILL.md) 的内容，再附上原文和编辑要求。只有笔记时，可以说「按下面的要点写一封邮件，发给没来开会的同事」。

### 方案三：Custom Instructions

将 `mini` 粘贴到 Settings > Personalization > Custom Instructions（以界面实际字数上限为准）。

## Claude（Web / Project）

1. 创建 Project，将 `SKILL.md` 内容放入 Project Instructions。
2. 将 `editing-guide.md`、`examples.md`、`revision.md` 放入 Project Knowledge，按需查阅。

## API / System Prompt

```python
messages = [
    {"role": "system", "content": open("skills/shuorenhua/SKILL.md").read()},
    {"role": "user", "content": "把这段去掉套话，保留信息和我的口气：..."}
]
```

没有文件读取工具的 API 调用不会自动加载路径指向的文件；若要用修订稿或参考边界，需将对应文件内容一并拼入上下文。

## 只想先看意见

用 full 时可以说 `只给我修订清单，不改文件。` 如果只想知道哪里有问题，mini 也可以，直接说「只标问题，不改写」。把清单贴进演武场预览后，记得把生成的口令发回原对话。

## 常用说法

不用记任何英文参数，直接用中文说要求：

- **日常直改（默认）**：`把这段去掉套话，保留信息和我的口气：……`（长文可以在段内删掉空话、合并重复句。没问题就交还原文，代码块默认不动）
- **按材料起草**：`根据下面要点写一段发布说明 / 群通知：……`（只用给定材料，缺必填项标 `[待补：具体项]`）
- **去掉吹捧腔**：`别吹，写平实点：……`（降掉只表示程度的夸饰、删空口号，保留承诺、首次和数字）
- **长文修订稿（需 full）**：`彻底清理，黑话都换成大白话：……` 或 `给我一份修订稿，逐条列出改动，我来决定留哪些：……`（清单置顶 `【猜的】` 分组；同一对话内可回复 `只留稳妥的`、`撤销 2、5`、`全部撤销`、`全收`、`再过一遍`）
- **只审稿不改写**：`只标问题，不改写：……`（只指出问题片段和修改方向，不交替换全文）
- **控制改动范围**：默认不按字数锁死句壳；也可直接说「可以自由删并重排」「不删句、不并句，只在句内改」或「保留原来的句数」。
- **缺来源的说法**：「研究表明」等缺出处的句子默认连归属一起保留，必要时在文后提示；想删掉无出处论断或只挑出缺出处的地方，直接在要求里说明即可。
