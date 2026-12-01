# 安装与使用

## 一键安装

先获取本仓库源码。项目级安装时，在要分析的项目目录运行安装脚本，并将命令中的脚本路径换成源码副本的位置。下面以源码副本和目标项目同级、安装到 WorkBuddy 为例。

```powershell
..\018-codebase-learning\scripts\install.ps1 -Source ..\018-codebase-learning -Agent workbuddy -Scope Project
```

```bash
bash ../018-codebase-learning/scripts/install.sh --source ../018-codebase-learning --agent workbuddy --project
```

将 `workbuddy` 换成 `claude`、`codex` 或 `pi` 即可选择其他宿主。OpenCode 和 Gemini CLI 使用 `shared`，与 Codex 和 Pi 共用目录。使用 `-Scope User` 或 `--user` 安装到用户级。

| 宿主 | 参数值 | 项目级 Skill 目录 | 用户级 Skill 目录 |
|---|---|---|---|
| Claude Code | `claude` | `.claude/skills/` | `~/.claude/skills/` |
| Codex | `codex` | `.agents/skills/` | `~/.agents/skills/` |
| Pi | `pi` | `.agents/skills/` | `~/.agents/skills/` |
| WorkBuddy | `workbuddy` | `.workbuddy/skills/` | `~/.workbuddy/skills/` |
| OpenCode、Gemini CLI | `shared` | `.agents/skills/` | `~/.agents/skills/` |

Claude Code、Codex 和 Pi 的路径依据各自的发现规则。WorkBuddy 行对应桌面版目录布局。客户端或企业配置使用其他目录时，可指定 `-Dest` / `--dest`，或通过 WorkBuddy 的「添加技能 → 上传技能」导入本地包。[Claude Code](https://code.claude.com/docs/en/skills#choose-where-skills-load) · [Codex](https://learn.chatgpt.com/docs/build-skills#where-codex-loads-local-skills) · [Pi](https://github.com/earendil-works/pi/blob/main/packages/coding-agent/docs/skills.md#add-it-to-pi) · [WorkBuddy 目录](https://developer.cloud.tencent.com/article/2736484) · [WorkBuddy 导入](https://www.workbuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Skills-Market)

OpenCode 和 Gemini CLI 的共享目录兼容性依据官方发现规则。[OpenCode](https://opencode.ai/docs/skills/#discovery) · [Gemini CLI](https://geminicli.com/docs/cli/skills/#discovery-tiers)

## 直接放进 skills 目录

复制完整的 [`codebase-learning-analyzer/`](../.agents/skills/codebase-learning-analyzer/) 文件夹到上表中的 `skills/` 目录。保留目录名及其中的 `SKILL.md`、`references/` 和 `agents/`。例如，Claude Code 项目级入口是 `.claude/skills/codebase-learning-analyzer/SKILL.md`。其他支持 Agent Skills 的宿主也可用同一份目录，按该宿主的规则选择位置。

## 指定来源、位置或升级

- 默认使用安装脚本所在的源码副本。若需指定本地源，用 `-Source PATH` / `--source PATH` 指向仓库根目录或 Skill 目录。
- 若需从远端取包，用 `-Repo URL -Ref REF` / `--repo URL --ref REF`。REF 可为 Tag、分支或 commit。固定到已核对的 Tag 或 commit 可获得可复现的安装。
- 若需指定落点，用 `-Dest PATH` / `--dest PATH` 指向 **skills 父目录**。脚本会创建缺失父目录，并在末尾追加 `codebase-learning-analyzer/`。
- 如果在源码仓库根目录把项目级目标指回同一份 Skill，默认目标会回退至用户级并提示实际作用域。要安装到另一项目，可从该项目运行脚本，或显式指定目标。
- 已有安装需要 `-Force` / `--force` 才会替换。成功时会输出旧版本备份路径。[安装契约](install-contract.md)

## 调用与验证

在目标仓库开启会话，选择已安装的 `codebase-learning-analyzer`，或直接提出请求。

| 示例请求 | 默认交付 |
|---|---|
| 查看当前仓库实现了什么 | 快速总览和源码链接 |
| 只分析启动和可观测性 | 对指定专题的证据化回答 |
| 生成完整代码学习报告 | 默认保存在目标仓库的 `docs/codebase-learning/` |

多 Agent 审阅取决于宿主是否提供委派能力，以及当前会话的权限。深度分析会记录实际审阅方式。

在 Skill 源码仓库运行以下命令验证包和安装器。

```text
python -m unittest discover -s tests
python scripts/validate_skill.py --smoke --smoke-shell powershell
python scripts/validate_skill.py --smoke --smoke-shell bash
```

请运行适用于当前系统的安装冒烟命令。报告在其他目录时，可用 `python scripts/validate_skill.py --report-dir PATH` 检查证据 ID。

## 发布

Git 仓库包含安装及校验工具。SkillHub 分发的目录是单独的 Skill 包。发布流程见 [版本管理](versioning.md)。
