<p align="center">
  <img src="assets/readme/hero.svg" width="100%" alt="说人话 3.0。删掉套话，留下你的口气。划掉「接下来，我将为大家展开详细分享」，留下「写到一半我就后悔了。真的，后悔了。」">
</p>

<p align="center">
  <a href="dist/shuorenhua-mini.md"><strong>复制精简版</strong></a> &nbsp;·&nbsp; <a href="https://github.com/MrGeDiao/shuorenhua/releases/download/v3.0.1/index.html">下载演武场</a> &nbsp;·&nbsp; <a href="#安装">安装</a> &nbsp;·&nbsp; <a href="evals/results-v3.0.1.md">实测</a>
</p>

**说人话** 是个帮你去 AI 味的写作 skill。能改中英文稿子，3.0 也能拿几条笔记写初稿。

在 ChatGPT、Claude、DeepSeek 里，把[精简版](dist/shuorenhua-mini.md)和原文一起发过去。用 Codex、Claude Code、Cursor 的，直接装。

```bash
npx skills add MrGeDiao/shuorenhua
```

## 为什么要说两遍「后悔」？

封面上那几句，出自这次测试。

> ~~接下来，我将为大家展开详细分享。~~ 写到一半我就后悔了。真的，后悔了。

开头那句，删了就删了。最后一句看着也多余，一起删掉呢？

> 写到一半我就后悔了。

意思还在。人好像冷静多了。

我给这个项目起名叫「说人话」，越改越觉得这三个字挺好。人说话会啰嗦，会犹豫，有时还得把一句话说两遍才过瘾。哪句是套话，哪句是我偏要这么说，这是改稿时最难分清的地方。

<details>
<summary>看一段工作周报，130 字改到 56 字</summary>

**原文**

> 大家好，下面我来给大家详细汇报一下本周的进展情况。本周我们完成了对重试策略的调整工作。重试策略已经调整过了。值得注意的是，调整之后，重复请求从每天 24 次降到了 7 次。如果周五前没有出现新的报错，我们会把这个改动合进主分支。以上就是本周的全部进展，感谢大家的关注！

**改后**

> 本周我们调整了重试策略，重复请求从每天 24 次降到了 7 次。如果周五前没有出现新的报错，我们会把这个改动合进主分支。

这里的重复就可以删。「如果周五前没有出现新的报错」得留着，少了这半句，同事可能就当你已经答应合并了。

这是 GPT-6.1-sol 用 2.6.0 改的，原样保留。

</details>

## 交付日到底填哪天？

会上说 8 号，会后表格里写的却是 10 号。偏偏还得写一份项目进展，交付日必填。

<img src="assets/readme/demo.svg" width="100%" alt="纪要写着会上说 4 月 8 日交付，会后表格写 4 月 10 日，负责人还没确认。初稿保留这两个说法，交付日一栏写着 [待补：请确认最终交付日期]。">

这是 3.0 新加的起草功能。把纪要、提纲、聊天记录贴进来，告诉它写给谁看。像上面这样，日期还没定准，先空着，等问过负责人再填。

<details>
<summary>也可以直接给一段 git diff，让它写更新日志</summary>

比如这两行。

```diff
- max_jobs = 2
+ max_jobs = 4
```

写成「将 `max_jobs` 从 `2` 调整为 `4`」就够了。测试时有一版添了「并发」两个字。光看这两行，还真看不出来它管的是不是并发。

</details>

## 改长文，先看它猜了哪几处

以前中文稿一过千字，默认就不删整句。碰上开头铺垫三段、结尾又总结三段的文章，改完还是长。3.0 允许在段内删掉空话，把重复的句子合起来。想按老办法改，说一句「不删句，不并句」就行。

有次测试，一篇稿子列了 70 条改动，其中 13 条是猜的。要是混着排，找出这 13 条就够费劲了。现在它们全排在最前面。

```text
用说人话清理 article.md 里的黑话。
给我一份修订清单。
```

比如「边做边对齐」，下面是 Claude Code 给的一条修改。

> **3. 【猜的】**<br>
> 原文：边做边对齐<br>
> 改为：边做边确认彼此理解一致<br>
> 理由：“对齐”也可能指对进度或优先级；这里取最常说的“理解一致”这一种读法

要是你说的「对齐」指的是进度，回一句 `撤销 3` 就能把原话换回来。嫌一条条看麻烦，回 `只留稳妥的`，猜的就都撤了。想自己挑，可以把完整清单贴进[演武场](https://github.com/MrGeDiao/shuorenhua/releases/download/v3.0.1/index.html)，勾选、预览，再把生成的口令发回原对话。

**只想看清单，记得加上「不改文件」。** 指定本地文件要修订稿或修订清单，有编辑权限时，默认会把改动直接写进去，包括「猜的」。

<details>
<summary>怎么撤回、重新选，或者只标问题？</summary>

在原对话里接着说就行。

| 你说 | 结果 |
| --- | --- |
| `撤销 2、5` | 这两处换回原文，其他改动照旧 |
| `只接受第 1、3 条` | 从原稿重新应用这两条，其他全部还原 |
| `全部撤销` | 恢复原稿 |
| `只标问题，不改写` | 只指出哪里有问题、为什么、可以怎么改，不写文件 |

清单里的「等义」「删除」「校对」也可能分错。重要稿件请看一眼文件差异，特别是谁说了什么、谁给谁、承诺有没有变。

</details>

## 别再改我的术语了

有些话每次改稿都得交代一遍。现在可以在项目根目录放一份 `.shuorenhua.md`，写上你的习惯。

```md
## 不动
真实动销、库存周转

## 必改
看到「全面提升」，写清楚哪项变了，变了多少。
没数据别编。

## 语感样本
上线第一天，仓库打来三个电话。
第二天，销售也打来了。
```

最后一栏贴两三段你自己写过、读着顺口的话就行。也可以让它「读一下 README 和 CHANGELOG，帮我初始化 .shuorenhua.md」。[这个仓库也放了一份](.shuorenhua.md)。嫌麻烦就跳过。

## 安装

**网页版**　[复制 mini](dist/shuorenhua-mini.md) 就能改稿、起草。想先看几个例子，[下载演武场](https://github.com/MrGeDiao/shuorenhua/releases/download/v3.0.1/index.html)，用浏览器打开。页面在本地拼指令、预览修订，不会把稿子传出去。写稿时把指令贴进你选的对话工具。[网页端详细用法](install/chatgpt.md) · [演武场源码](docs/index.html)

**Codex、Cursor、Antigravity 等**　用页首的安装命令。完整版只有[四份 Markdown](skills/shuorenhua/)，包含分组修订和项目偏好。手动升级时四份一起换。

**Claude Code**　也可以通过插件安装。

```text
/plugin marketplace add MrGeDiao/shuorenhua
/plugin install shuorenhua@shuorenhua
```

[Codex](install/codex.md) · [Claude Code](install/claude-code.md) · [Cursor / Windsurf](install/cursor.md) · [OpenClaw](install/openclaw.md) · [Antigravity 和桌面快捷键](install/antigravity-and-shortcuts.md)

## 少了一个「的」，谁给谁钱？

有篇繁体新闻写「她家只給祖父母的壓歲錢，幾乎不往來的親戚送的一律拒收」。模型觉得「的」多余，顺手就删了。再读一遍，谁给谁钱，意思可能全反了。更麻烦的是，它把这条标成了「校对」。

发版前又改了一轮，普通改稿和修订都保住了这个「的」。所以真要发出去的稿子，哪怕只改了一个字，也值得再看一眼。

[3.0 的验证记录](evals/results-v3.0.0.md)里有各轮成绩和改错的例子。早期长文对比，29 对里新版 20 胜、6 平、3 负。加上新功能后，两条线都没过全部验收。

3.0.1 改完规则又[重新测了一遍](evals/results-v3.0.1.md)。Codex 49 题过了 48 题，Claude Code 53 题过了 52 题，没过的是同一道修订题。Claude Code 要求一题都不能错，所以完整验收还是没通过。

遇到改坏的地方，欢迎[贴一段原文和改稿](https://github.com/MrGeDiao/shuorenhua/issues/new?template=bad-case.md)，顺便说说你本来想怎么写。记得隐去私人信息。

[贡献说明](CONTRIBUTING.md) · [评测用例](evals/run-eval.md) · [更新日志](CHANGELOG.md) · [MIT 许可](LICENSE)

<details>
<summary>相关项目和 Star 曲线</summary>

[stop-slop](https://github.com/hardikpandya/stop-slop) · [humanizer](https://github.com/blader/humanizer) · [avoid-ai-writing](https://github.com/conorbronsdon/avoid-ai-writing) · [speak-human-tw](https://github.com/Raymondhou0917/speak-human-tw)

[![说人话 Star 增长曲线](https://raw.githubusercontent.com/MrGeDiao/shuorenhua/star-data/star-growth.svg)](https://github.com/MrGeDiao/shuorenhua/stargazers)

</details>
