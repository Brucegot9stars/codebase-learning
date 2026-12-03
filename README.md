# Codebase Learning Analyzer

让 Claude Code、Codex、Pi 或 WorkBuddy 阅读代码仓库，用源码证据解释项目做什么、如何运行，以及从哪里开始学习。

## 安装

获取本仓库源码后，在源码根目录执行一条命令即可安装到用户级。

```powershell
.\scripts\install.ps1 -Source . -Agent codex -Scope User
```

```bash
bash scripts/install.sh --source . --agent codex --user
```

| 宿主 | 参数值 | 项目目录内的安装位置 |
|---|---|---|
| Claude Code | `claude` | `.claude/skills/codebase-learning-analyzer/` |
| Codex | `codex` | `.agents/skills/codebase-learning-analyzer/` |
| Pi | `pi` | `.agents/skills/codebase-learning-analyzer/` |
| WorkBuddy | `workbuddy` | `.workbuddy/skills/codebase-learning-analyzer/` |
| OpenCode、Gemini CLI | `shared` | `.agents/skills/codebase-learning-analyzer/` |

也可以将完整的 [Skill 目录](.agents/skills/codebase-learning-analyzer/) 直接复制到宿主的 `skills/` 目录。项目级安装、指定 Git 版本、覆盖升级，以及 WorkBuddy 本地导入见 [安装与使用](docs/installation.md)。

## 使用

在目标仓库向 Agent 提出请求，或显式选择 `codebase-learning-analyzer`。

| 模式 | 示例请求 | 默认交付 |
|---|---|---|
| Survey | 查看当前仓库实现了什么 | 聊天内总览，包含主要入口和源码链接 |
| Focused topic | 只分析这个项目的启动和可观测性 | 指定专题的证据、运行链路和待验证项 |
| Deep study | 生成完整代码学习报告和学习路线 | `docs/codebase-learning/` 下的一套报告 |

例如，问「我刚接手这个模块，只有 15 分钟。带我从入口走完一次请求，并给我一个自测」，即可按时间和经验获得一条带源码链接的导读。已有学习笔记时，可以指定原先阅读的提交，请 Skill 找出需要重新验证的路径，并给出下一步。

完整报告覆盖架构、设计模式、算法、性能、故障与安全、可观测性、测试质量和学习路线。每项重要结论通过 `Evidence ID` 指向源码、配置或测试，分别标注生命周期、可达性和置信度。实际行为、静态推断和待验证假设在报告中各有标记。[报告示例](docs/output-example.md)

Deep study 默认覆盖七个审阅视角，共用同一组证据的检查可以合并。允许委派时，优先独立复核有争议、难以确认或影响较大的结论。执行方式会记录在审阅日志中。[审阅协议](.agents/skills/codebase-learning-analyzer/references/seven-round-review.md)

## 仓库目录

```text
.agents/skills/codebase-learning-analyzer/  # 唯一 Skill 源码，可独立分发
├── SKILL.md
├── agents/openai.yaml                     # Codex 可选 UI 配置
└── references/                          # 报告、生命周期和审阅指引
scripts/                                 # Bash/PowerShell 安装器与 Python 校验器
tests/                                   # 安装路径与校验器回归测试
docs/                                    # 安装契约、设计、示例和改进记录
.github/workflows/validate.yml             # 跨平台验证
```

分析输出默认位于被分析的仓库。当前仓库的 `docs/` 存放本 Skill 的维护文档。

## 验证与发布

```text
python -m unittest discover -s tests
python scripts/validate_skill.py
```

带安装冒烟的命令见 [贡献指南](CONTRIBUTING.md)。版本来自 `SKILL.md` 的 `metadata.version`，GitHub 与 SkillHub 的发布步骤见 [版本管理](docs/versioning.md)。

可用 `python scripts/validate_skill.py --report-dir <报告目录> --source-root <被分析的源码目录>` 核对证据 ID、文件路径和行号。比较教学效果时，使用[学习任务评测](docs/learning-evaluation.md)。

多 Agent 的设计取舍、开源参考和验证范围记录在 [可移植性评审](docs/improvement/03-portability-review.md)。
