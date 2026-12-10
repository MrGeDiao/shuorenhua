# AGENTS.md — 说人话

中文优先，跟随仓库现有文风（直接、具体、低套路、不带翻译腔）。

## 布局

- `skills/shuorenhua/SKILL.md` 是 skill 入口，运行文件都在 `skills/shuorenhua/` 下，根目录不放 `SKILL.md`（否则 `npx skills` 会安装整个开发仓库）；`evals/` 放评测用例；`automation/` 放评测与自动化脚本。
- `tasks/` 是 gitignored 工作区（`current/`、`archive/`、`external-inputs/`），规划和过程文档只放这里，不进提交历史。

## 协作与发布

- 提交以仓库所有者名义，不加 `Co-Authored-By` 等 AI 署名行。
- 本仓库是开发源；运行安装包在 `~/.codex/skills/shuorenhua`（`~/.agents/skills/shuorenhua` 与 `~/.claude/skills/shuorenhua` 软链指向该目录），改源文件不会自动上线。
- 发布时只同步运行所需的 `SKILL.md`、参考资料、样例与元数据并核对相对引用；不要把整个开发仓库链进 Skills 扫描目录（避免 `tasks/` 下历史快照被加载为同名 Skill）。安装包可有本地精简，升级前先核对差异。
