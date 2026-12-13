# 说人话 · 仓库协作说明

中文优先。写文档时沿用 [README](README.md) 的口气，直接说改了什么，举个读者能照着用的例子。项目术语和语感样本见 [.shuorenhua.md](.shuorenhua.md)。

## 改哪里

- 完整版的入口是 [skills/shuorenhua/SKILL.md](skills/shuorenhua/SKILL.md)。相关规则和例子放在同目录的 `references/`。根目录不要放 `SKILL.md`，否则 `npx skills` 会把整个开发仓库装进去。
- [mini](dist/shuorenhua-mini.md) 供单独粘贴使用。[演武场](docs/index.html) 内嵌了 mini，更新精简版时同步这份副本。
- 评测用例和历次结果放在 `evals/`，脚本放在 `automation/`。改规则前先看[相关用例](evals/run-eval.md)，旧版结果原样保留。
- 规划、原始输出和过程笔记只放在 Git 忽略的 `tasks/` 下，按用途分到 `current/`、`archive/`、`external-inputs/`。

## 提交与发布

- 提交前在仓库根目录运行 `python3 automation/check_repo.py`。改了脚本，再按[贡献指南](CONTRIBUTING.md)跑两组单测。说明实际测了什么，区分单测、定向复查和完整模型评测。
- 只提交与本次任务相关的文件。以仓库所有者名义提交，不加 `Co-Authored-By` 等 AI 署名行。
- 手动同步完整版时，按 [runtime-files.json](runtime-files.json) 的 `files` 清单复制，保留目录结构并核对相对引用。mini 和演武场单独发布。

## 本机安装

改仓库不会自动更新本机安装。先对比 `skills/shuorenhua/` 和 `~/.codex/skills/shuorenhua/`，核对本地精简或定制后再同步。

本机的 `~/.agents/skills/shuorenhua` 和 `~/.claude/skills/shuorenhua` 都指向这份 Codex 安装。不要把整个仓库链接到 skills 扫描目录，否则 `tasks/` 里的历史快照也可能被加载为同名 skill。
