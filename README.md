<p align="center">
  <img src="assets/readme/hero.svg" alt="说人话：把 AI 腔改成能直接发出去的话。删掉套话和重复铺垫，数字、条件、承诺和你的口气原样留下。" width="100%">
</p>

<p align="center">
  <a href="https://github.com/MrGeDiao/shuorenhua/stargazers"><img src="https://img.shields.io/github/stars/MrGeDiao/shuorenhua?style=flat-square&amp;label=stars&amp;color=246BFD&amp;labelColor=101318" alt="GitHub stars"></a>
  <a href="https://github.com/MrGeDiao/shuorenhua/releases"><img src="https://img.shields.io/github/v/release/MrGeDiao/shuorenhua?style=flat-square&amp;label=release&amp;color=246BFD&amp;labelColor=101318" alt="GitHub release"></a>
  <a href="LICENSE"><img src="https://img.shields.io/github/license/MrGeDiao/shuorenhua?style=flat-square&amp;color=246BFD&amp;labelColor=101318" alt="License"></a>
</p>

说人话是一份给中文去 AI 味的改稿规则，贴进 ChatGPT、Claude 等网页对话就能用，也可作为 skill 装进 Claude Code、Codex、Cursor。它删掉套话、重复铺垫和绕弯句式，交回一版能直接发出去的稿子；数字、条件、承诺和你的口气默认留着，本来没问题的文字不动。

```bash
npx skills add MrGeDiao/shuorenhua
```

不用命令行：打开 [精简规则](dist/shuorenhua-mini.md)（点右上角复制）贴进对话开头，再发要改的文字就行；长期配置见 [ChatGPT / 网页端说明](install/chatgpt.md)。

<p align="center">
  <img src="assets/readme/demo.svg" alt="改写对照：一段 130 字的工作同步改成 56 字，删掉开头的招呼和预告、重复的一句和结尾的致谢，保留每天 24 次降到 7 次和周五前的条件。" width="100%">
</p>

<details>
<summary>看不清图？这里是文字版，可以复制去试</summary>

原文：

> 大家好，下面我来给大家详细汇报一下本周的进展情况。本周我们完成了对重试策略的调整工作。重试策略已经调整过了。值得注意的是，调整之后，重复请求从每天 24 次降到了 7 次。如果周五前没有出现新的报错，我们会把这个改动合进主分支。以上就是本周的全部进展，感谢大家的关注！

改后：

> 本周我们调整了重试策略，重复请求从每天 24 次降到了 7 次。如果周五前没有出现新的报错，我们会把这个改动合进主分支。

请求是「把这段去掉套话，保留信息和我的口气」，由 GPT-6.1-sol 加载 v2.6.0 跑出，输出没有手改。同一段交给 Claude Opus 5.5，结果只多留了「调整之后，」。

</details>

## 怎么用

装好后不用记任何参数，直接贴文字或给文件路径，用日常中文说要求就行（想确保触发，带上「用说人话」）：

| 场景 | 你怎么说 | 它怎么做 |
|---|---|---|
| **日常去套话**（默认） | `把这段去掉套话，保留信息和我的口气：……` | 删招呼、预告、重复句和生硬语序，拿不准的地方留着不动，只交改好的正文 |
| **去掉宣传腔**（写平实） | `别吹，写平实点：……` | 把「极致」「完美」这类纯程度词换成平常话，删空口号；承诺、「首个」和数字照留 |
| **黑话长文把关**（修订稿） | `把 docs/post.md 的黑话都换成大白话，给我修订清单` 或贴文字说 `彻底清理，黑话都换成大白话：……` | 先列出不碰的说法（`不动：`），拿不准的黑话也改并标「猜的」；本地文件直接改好且只回清单，回复编号即可逐字还原 |
| **只审稿不改文** | `只标问题，不改写：……` | 只引用有毛病的片段并说明怎么改，不替换全文 |

默认保持原文语言（中文为主，英文也能改），程序代码块含注释默认原样保护。它不判断文章是不是 AI 写的，也不保证能通过 AI 检测。

<details>
<summary>展开看「写平实」例子与改动范围说明</summary>

### 写平实：去掉宣传腔

只有明确说了「别吹」「写平实点」「去掉营销味」，它才会把只表示程度的夸张词换成平常说法、删掉不交代内容的口号（只说「去 AI 味」「改狠一点」不会打开）：

> 这款记账软件采用全新一代同步引擎，带来极致流畅的体验，真正做到无需妥协。它是国内首个支持离线多人协作的记账工具，导入旧数据无需手动整理，同步速度提升了 3 倍。

改成：

> 这款记账软件采用新一代同步引擎，用起来很流畅。它是国内首个支持离线多人协作的记账工具，导入旧数据无需手动整理，同步速度提升了 3 倍。

「国内首个」（可核查声明）、「无需手动整理」（承诺）、「3 倍」（数字）照样保留，只降调，不加强。

### 控制改动范围

约 1000 字以上的中文公开长文，默认保留原来的段落和句子结构。想指定幅度，直接用中文说即可：

- **可以删并重排**：允许删掉整句空话、合并或调整语序，保留有效信息和原意。
- **保留结构，不删句、不并句**：只在句内清理；整句都是空话的列在文后待确认，正文暂留。
- **只在原句内改，保留句数**：不删句、不并句、不拆句、不重排。

（旧文档里的 `structural`、`bounded`、`in-place`、`rewrite-safe`、`audit-only` 等写法仍兼容，不必专门记。）

</details>

## 修订稿：对付黑话多的长文

默认模式遇到「打通心智」「底层逻辑」这类说不清具体指什么的词会留着不动，所以长文里的黑话清得偏少。修订稿反过来做：拿不准的也改，但每一处都列在清单里标明把握，由你拍板留哪些。

只有说了「修订稿」「修订清单」「逐条列出改动」「彻底清理」或「黑话都换成大白话」才会进入这个模式。

### 两种交付方式

- **改本地文件（v2.8 新增，Claude Code / Codex 等带编辑工具的环境）**：请求里直接点文件名（如 `把 article.md 的 AI 味彻底清理，黑话都换成大白话，标出改动`），它会直接把清单写进文件，**对话里只返回改动清单，不再刷屏重抄几千字全文**；既能看编辑器的原生 Diff，也能直接按编号或按类别撤销。
- **贴文字（ChatGPT 网页端或未指定文件）**：回复里先列改动清单，再交完整的 `## 修订稿`。

### 清单长什么样、怎么撤

下面是 Claude Code（Opus 5.5）处理一篇数字化转型长文的真实清单节选：

```text
判断：黑话较多
不动：信息差、管控者、设界者、提问者、……、动销、复购、口径、订单履约周期、库存周转、中台，以及文中所有引号里的说法

## 改动清单

1. 【等义】
原文：最常见的认知偏差
改为：最常见的误解
理由：这里说的就是"想错了"，用不着心理学术语

2. 【猜的】
原文：经营逻辑才是主角
改为：怎么经营才是关键
理由："经营逻辑"这里理解成"怎么经营"；它也可能指生意背后的规则

……

这 20 处已经写进 `article.md`，没有删句、并句，也没调整段落顺序。

回复"撤销 2、5"可撤销指定条目；也可以回复"撤销所有猜的""全部撤销""全收""再过一遍"。
```

每条标一种标签：

- **【等义】**：意思没变，只换了日常说法（偶尔也会标错，定稿前扫一眼）。
- **【猜的】**：原文说不清，选了一种读法并在理由里写明，**请重点把关**。
- **【删除】**：删掉只起造势作用的成分。
- **【校对】**：错字、漏字和明显的语病。

看完直接回复就能回退（文件模式下直接还原文件，贴文字模式下交回还原后的全文）：`撤销 2、5`（指定条目逐字还原）、`撤销所有猜的`（只留等义、删除、校对）、`全部撤销`（恢复原貌）、`全收`（定稿）、`再过一遍`（找漏掉的，撤过的不再提）。

## 安装

**Claude Code**

```text
/plugin marketplace add MrGeDiao/shuorenhua
/plugin install shuorenhua@shuorenhua
```

**Codex、Cursor 和其他支持 skills 的工具**

```bash
npx skills add MrGeDiao/shuorenhua
```

只装 4 个运行文件，不带评测脚本和历史材料；加 `--global` 对所有项目生效。

**ChatGPT**：新建一个 Project，传入 4 个运行文件，步骤见 [ChatGPT 安装说明](install/chatgpt.md)。OpenAI 计划在 2026 年 12 月 11 日停用 Custom GPT，旧版说人话 GPT 届时失效。

**单文件免安装 / 手动复制**：临时使用或输入空间有限时，贴 [dist/shuorenhua-mini.md](dist/shuorenhua-mini.md)（1,500 字符以内，不含修订稿）。分工具说明见 [Claude Code](install/claude-code.md)、[Codex](install/codex.md)、[Cursor / Windsurf](install/cursor.md)、[OpenClaw](install/openclaw.md)。

## 测试结果

### 默认改写与写平实

用一套 123 条的[主集用例](evals/benchmark.md)（65 条需要清理，58 条本来没问题、不该改；另有 7 条看改完是不是更好读），按事先冻结的[编辑质量判据](evals/v2.5/criteria.md)逐条评判：

- **默认主集 123 条（`claude-opus-5`，v2.6.0）**：没问题的 58 条误改为 0，7 条正向样本里 5 条更好读，1 条丢了前半句应承（`B-33`，见已知局限）。v2.5.0 时 `grok-4.6` 另跑过定向 56 条（硬失败为 0）。
- **写平实小测（v2.6.0）**：3 篇宣传文本 + 1 篇新闻 + 4 条探针，在 `claude-opus-5` 和 `gpt-6.1-sol` 上夸饰降掉比例分别从 64%→93%、7%→79%，承诺、首次、数字和术语均未丢。
- **边界文件消融（v2.8.0）**：在 `claude-opus-5-5` 和 `gpt-6.2-sol` 上跑了 20 道边界题 A/B 消融（共 138 次调用），确认删掉 `editing-guide.md` 会导致人物口述引号题 `B-121` 出现 `2/2` 确认回归，因此保留 4 文件结构。

### 修订稿（贴文字全量 + 本地文件实测）

- **本地文件修订（v2.8.0，3 篇长文 + 3 种文件撤销 + 粘贴探针，共 14 次冻结调用 + 1 次补验，Gemini 4 Carbon 逐条审阅）**：
  - **Claude Code（`claude-opus-5-5`）全项通过**：定位 `46/46`，3 份磁盘文件与程序应用清单**逐字节完全一致**，对话重抄全文 `0/3`，三种文件撤销 `3/3` 逐字节还原，每篇改错 `1.00` 处（过关线 `≤1.8`）。
  - **Codex（`gpt-6.2-sol`）落盘与撤销通过，语义超线**：三种文件撤销 `3/3` 逐字节还原，粘贴探针通过；首轮 `AI-GEN-KIMI` 因清单套反引号触发解析报警（离线剥反引号后磁盘实际逐字节一致；补规则后单篇复验 `63/63` 定位且逐字节一致），但每篇改错 `3.33` 处未过 `1.8` 线（把繁体新闻判成黑话较多，提了 74 条）。
- **贴文字 11 篇全量基线（v2.7.0，Claude Fable 5.2 盲审，拿不准的一律算错）**：Claude Code（`claude-opus-5-5`）六项全过（定位 `312/312`、清单外实质改动 `0`、撤销 `3/3`、每篇改错 `1.62` 处）；Codex（`gpt-6.1-sol`）过四项（清单外实质改动 `1`、每篇改错 `2.5` 处，v2.7.1 修删除格式后 3 篇定向复测实质差异归 `0`）。

<details>
<summary>展开评测折扣与历次验证记录链接</summary>

- **读这些数字要知道的事**：长文每篇只跑了一次，换一次运行数字会变；v2.7.0 的 11 篇全量主审与 Claude 同属一家，且当时过关标准在看过前几轮结果后调整过三次；v2.8.0 文件模式只跑了 3 篇代表样本，未重跑全部 11 篇；Gemini、DeepSeek、Grok、ChatGPT 网页端与 Cursor 未跑过完整修订稿验收。
- **详细记录**：[v2.8.0 验证记录](evals/results-v2.8.0.md)、[v2.7.1 定向测试](evals/results-v2.7.1.md)、[v2.7.0 评测](evals/results-v2.7.0.md)、[v2.6.0 评测](evals/results-v2.6.0.md)、[v2.5.0 评测](evals/results-v2.5.0.md)。

</details>

## 已知局限

- **默认模式改得保守。** 「为后续发展奠定了坚实的基础」这类评价默认算作者判断留着；去宣传腔要明确说「别吹」，清长文黑话请用修订稿（见 [#16](https://github.com/MrGeDiao/shuorenhua/issues/16)）。写平实偶尔误降正常评价（测试中把新闻里的「慷慨捐助」改成了「捐助」）；代词应承加重复预告的短句 `B-33` 曾在 v2.6.0 被误删前半句。
- **修订稿会改错，标「等义」的也会。** 定稿前请把清单扫一遍，重点看标「猜的」的条目。AI 味重的长文清单较长（Claude Code 每千字约 9 到 19 条，Codex `gpt-6.2-sol` 更高），不想逐条挑时可先回一句 `撤销所有猜的`。
- **请求说法影响清理力度。** 同时带上「彻底清理，黑话都换成大白话」改得最彻底；只说「给我一份修订稿」时提的条目会少很多。其他未实测模型不建议用修订稿，`mini` 和 `lite` 不含这个模式。

## 反馈

改坏了或者改得不够，请用 [Bad Case 模板](.github/ISSUE_TEMPLATE/bad-case.md)贴出原文、你的请求原话和实际输出。不要贴未授权的聊天记录、密钥或个人信息。想参与改规则，先看 [贡献说明](CONTRIBUTING.md)。历次改动见 [CHANGELOG](CHANGELOG.md)。

## 相关项目

- [stop-slop](https://github.com/hardikpandya/stop-slop)：英文冗余表达规则
- [humanizer](https://github.com/blader/humanizer)：英文 AI 写作模式整理
- [avoid-ai-writing](https://github.com/conorbronsdon/avoid-ai-writing)：AI 写作问题分类
- [speak-human-tw](https://github.com/Raymondhou0917/speak-human-tw)：繁体中文编辑规则

## Star 增长

[![说人话 star 增长曲线](https://raw.githubusercontent.com/MrGeDiao/shuorenhua/star-data/star-growth.svg)](https://github.com/MrGeDiao/shuorenhua/stargazers)
