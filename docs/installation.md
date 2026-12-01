# Installation and Usage

## 自动安装与升级

仓库提供安装脚本，支持 Codex/Pi 使用的 `.agents/skills` 和 Claude Code 使用的 `.claude/skills`。远程安装要求显式指定 Git Tag、分支或 commit（通过 `git fetch REF` 实现），推荐固定到版本 Tag。默认不会覆盖已有安装，升级必须显式指定覆盖选项，并会保留旧目录备份。两端脚本的共享行为契约见 [`install-contract.md`](install-contract.md)。

在本仓库根目录执行 `--source . --project` 时，源目录与项目默认安装目标重叠，脚本会自动回退到用户级安装并给出提示；如需项目级安装，请显式传入 `--dest` / `-Dest`。

### Windows PowerShell

```powershell
.\scripts\install.ps1 -Repo https://github.com/<owner>/018-codebase-learning.git -Ref v1.0.3 -Agent codex -Scope Project
.\scripts\install.ps1 -Repo https://github.com/<owner>/018-codebase-learning.git -Ref v1.0.3 -Agent claude -Scope User
```

升级：

```powershell
.\scripts\install.ps1 -Repo https://github.com/<owner>/018-codebase-learning.git -Ref v1.0.3 -Agent codex -Scope User -Force
```

### Linux/macOS

```bash
chmod +x scripts/install.sh
./scripts/install.sh --repo https://github.com/<owner>/018-codebase-learning.git --ref v1.0.3 --agent codex --project
./scripts/install.sh --repo https://github.com/<owner>/018-codebase-learning.git --ref v1.0.3 --agent claude --user
```

升级：

```bash
./scripts/install.sh --repo https://github.com/<owner>/018-codebase-learning.git --ref v1.0.3 --agent codex --user --force
```

本地源码测试：

```powershell
.\scripts\install.ps1 -Source . -Agent codex -Scope Project
```

```bash
./scripts/install.sh --source . --agent codex --project
```

安装前会校验 Skill 入口、报告模板、审阅协议和 Agent 元数据；安装后会输出版本与路径。安装或升级后请重启 Agent 或开启新会话。


```text
.agents/skills/codebase-learning-analyzer
```

The exact user-level directory depends on the Agent host. Keep the Skill folder name and its internal `references/` and `agents/` directories together.

## Use from Cindy SkillHub

Search the public SkillHub catalog for:

```text
codebase-learning-analyzer
```

The SkillHub package is the distributable Skill itself. The GitHub repository additionally contains documentation, contribution guidance, examples, and license information.

## Run an analysis

In the target repository, request one of these modes:

```text
快速总览这个仓库（Survey）。
```

```text
深入分析这个仓库（Deep study），生成完整学习报告并完成七轮多 Agent 交叉审阅。
```

```text
只分析架构、可观测性和性能（Focused topic），仍然先完成仓库总览和任务规划。
```

## Expected output

The report is written to the target repository under:

```text
docs/codebase-learning/
```

The analysis should not modify the target application's source code. Runtime measurements, benchmarks, profiling, or fault injection require explicit authorization and appropriate project-specific setup.

## Regenerating or publishing the Skill

Changes to `.agents/skills/codebase-learning-analyzer/` affect the Skill. Validate the folder before submitting a pull request:

```powershell
python scripts/validate_skill.py
python scripts/validate_skill.py --smoke --smoke-shell powershell
```

```bash
python scripts/validate_skill.py --smoke --smoke-shell bash
```

Use the SkillHub publishing flow only when you intend to release a new SkillHub version. A GitHub commit and a SkillHub publication are separate release channels.
