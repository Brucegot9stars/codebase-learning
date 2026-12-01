# Skill 可移植性与安装链路评审

本轮依据 `177c326` 的代码和实际总览请求，评审 Skill 指令、宿主适配、安装器和校验器。三个 Agent 分别检查这些环节，主 Agent 核对源码、复核各方结论，并用临时目录试跑安装。

| 发现 | 落地决策 | 证据 |
|---|---|---|
| 总览、专题和完整报告共用强制落盘与审阅规则，轻量请求会被扩展。 | 由入口按意图选择交付和审阅。保留 Deep study 默认七轮，无法委派时记录为自检。 | [Skill 入口](../../.agents/skills/codebase-learning-analyzer/SKILL.md) · [审阅协议](../../.agents/skills/codebase-learning-analyzer/references/seven-round-review.md) |
| 不同宿主的发现路径和委派能力各异。 | 维护一份同名 Skill 目录，安装器负责映射。Codex 和 Pi 共用发现目录，WorkBuddy 提供桌面布局与客户端导入方式。 | [安装矩阵](../installation.md) |
| Bash 根据现有父目录解析接收路径，父目录缺失时会解析错误。共用目录的安装还可能并发替换同一个目标。 | 先解析路径，再创建缺失目录。安装或覆盖时按目标加锁，并保留升级备份。 | [安装契约](../install-contract.md) · [Bash 安装器](../../scripts/install.sh) · [PowerShell 安装器](../../scripts/install.ps1) |
| 旧校验器把证据索引正文中的 ID 也算作定义，并受 Windows 默认编码和路径分隔符影响。 | 按证据表首列检查定义、重复和缺失引用。按统一路径格式扫描文件名，保留显式报告目录选项。 | [校验器](../../scripts/validate_skill.py) · [回归测试](../../tests/test_validate_skill.py) |

## 开源参考与取舍

- 将模式决策保留在短入口里，报告、生命周期和审阅细节按需读取。用真实的总览请求检查是否出现不必要的委派或写入。[Agent Skills 格式规范](https://agentskills.io/specification#progressive-disclosure) · [Anthropic Skill Creator](https://github.com/anthropics/skills/blob/main/skills/skill-creator/SKILL.md)
- 从可执行入口、注册、调用和配置挑选代码证据，按问题控制上下文。宿主已有代码图时可使用，普通源码读取也能完成流程。[Aider Repository Map](https://aider.chat/docs/repomap.html)
- 一份包对应多个宿主布局的思路适用于当前的双安装器。各宿主的路径以自身文档和安装矩阵为准。[Vercel Skills 的宿主映射](https://github.com/vercel-labs/skills/blob/main/docs/agents.md)

## 交叉复核与验证

- Skill 评审者用“查看当前仓库实现了什么”试跑 Survey。结果直接在聊天中交付证据链接，未产生文件。随后修订了专题模式对编号审阅轮次的引用时机。
- 安装器和校验器分开测试目录映射、源包一致性、重复拒绝、备份升级和证据表回归。手工使用本地 Git 仓库验证 Tag、分支和 SHA。
- 使用本机 Pi 0.83.0 的资源加载器，从隔离项目的 `.agents/skills/` 成功发现安装后的 Skill。其他客户端的发现和自动触发，以及各宿主的子 Agent 调用仍需按客户端版本和会话权限进行端到端验证。
