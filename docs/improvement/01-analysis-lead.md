# Codebase Learning Analyzer — 工程分析（Lead 独立核验）

> 状态：分析快照，记录修复前的问题。本轮完善已按 `DESIGN.md` 修复其中绝大多数问题，最终状态见 `CHANGELOG.md` 的 1.1.0 条目。文中出现的个人路径仅为历史问题证据引用，不是当前配置。
> 阶段：设计期 · 只读取证 + 隔离环境实测，未修改任何 Skill 文件。
> 核验环境：Windows / Git Bash / PowerShell 7 / Python 3。
> 证据分级：`实测` = 本机可复现；`静态` = 阅读文件确认；`规范` = 对照官方文档。

## 结论先行

这个项目的方法论设计（证据优先、生命周期分类、七轮交叉审阅）在 Agent Skill 里属于**高价值但高成本**的路线，方向正确。但作为“可分发、可自动化验证的工具”，当前存在 **2 个 blocker、5 个 major、若干 minor**，集中在三处：

1. **验证链断裂**：文档指向的校验脚本不存在；CI 的版本断言恒真。
2. **安装脚本不可用于自动化**：`install.sh` 成功安装却返回退出码 1；两端行为不对称。
3. **工作流成本与模式自相矛盾**：Survey 模式也强制七轮 ×2 Agent，与“快速总览”定位冲突。

---

## 一、项目定位（静态）

- 分发物是 `.agents/skills/codebase-learning-analyzer/`（v1.0.3），仓库其余部分是文档、安装脚本与 CI。
- 目标输出：目标仓库 `docs/codebase-learning/` 下的 10+ 份报告 + 证据索引 + 审阅日志。
- 安装矩阵：Codex/Pi（`.agents/skills`）、Claude Code（`.claude/skills`）；Project / User 两级；本地源码 / 远程 Git ref 两种来源；`-Force` 才覆盖并备份。

## 二、Lead 实测核验结果

| # | 严重度 | 问题 | 证据（复现） | 影响 |
|---|---|---|---|---|
| L-01 | **blocker** | `install.sh` 安装/升级**成功但退出码为 1** | 隔离目录执行 `--source . --project` → 输出 `Installed ... v1.0.3`，随后 `echo $?` 得到 `1`。根因：`trap 'cleanup_stage; cleanup' EXIT` 中 `cleanup_stage` 末句 `[[ -e "$STAGE" ]] && rm -rf "$STAGE"`、`cleanup` 末句 `[[ -n "$TMP" && -d "$TMP" ]] && rm -rf "$TMP"` 在条件为假时返回 1，成为脚本退出码（`scripts/install.sh:26,46-47`） | 任何 `set -e` 的调用方、`npm script`、CI 步骤都会把成功安装判为失败 |
| L-02 | **blocker** | 文档要求的校验脚本**在仓库中不存在** | `CONTRIBUTING.md:8` 写死本机绝对路径 `C:\Users\刘柏宋\AppData\Roaming\CindyGlobal\...\quick_validate.py`；`docs/installation.md:94` 写 `<path-to-quick_validate.py>`；全仓库 `**/*validate*` 仅有 `.github/workflows/validate.yml` | 贡献者无法按文档完成“提交前检查”；路径含个人用户名，不可移植，且疑似临时目录 |
| L-03 | **major** | CI 版本一致性断言**恒真**，等于没校验 | `.github/workflows/validate.yml:42`：`assert f'## {v}' in changelog or '## Unreleased' in changelog`。`CHANGELOG.md:3` 永远存在 `## Unreleased`，所以任何版本号都通过 | 版本号与 CHANGELOG 脱节无法被发现；实测 `version=1.0.3` 恰好有对应章节，但换个版本号仍会通过 |
| L-04 | **major** | `install.sh` 与 `install.ps1` 行为不对称 | ① Bash 无符号链接/重解析点防护，PowerShell 有（`install.ps1:56-57`）；② Bash 只判断源目标**完全相等**（`install.sh:43`），PowerShell 判断双向前缀重叠（`install.ps1:53`）；③ 版本正则：Bash `([-.][0-9A-Za-z.-]+)?`（`install.sh:35`）允许 `.` 开头的预发布，PowerShell `(?:-[0-9A-Za-z.-]+)?`（`install.ps1:42`）只允许 `-` 开头，CI 则只允许 `MAJOR.MINOR.PATCH` 三段（`validate.yml:38`） | 同一份 Skill 在 Windows 与 Linux 的安装结果/校验结果不同；`1.1.0-rc.1` 会被脚本接受但被 CI 拒绝 |
| L-05 | **major** | Survey 模式与强制七轮审阅矛盾 | `SKILL.md:19` 定义 Survey 为 “fast, bounded map”；`SKILL.md:48` 与 `references/seven-round-review.md:3` 要求“完整分析后默认七轮，每轮至少 2 Agent”。未写明哪些模式豁免 | 最小成本路径也要 14 次 Agent 审阅，失去“快速总览”意义；或执行者悄悄跳过审阅，导致规则被架空 |
| L-06 | **major** | README 仓库结构与实际目录不符，且有断裂章节 | `README.md:178-184` 把 `design.md / installation.md / versioning.md / output-example.md` 画在 `scripts/` 下，实际在 `docs/`；`README.md:131-135` 出现无标题的孤立 ```text 代码块（“分析这个代码仓库…”），_usage 章节标题缺失 | 使用者按结构图找不到文件；文档观感与可信度受损 |
| L-07 | **major** | 无安装脚本自动化测试 | CI 仅检查 4 个文件存在 + 恒真版本断言 + 敏感文件名（`validate.yml:23-52`）；无 `bash -n`、无 PowerShell 语法解析、无安装/覆盖/回滚冒烟测试 | L-01、L-04 这类缺陷无法被 CI 拦截 |
| L-08 | minor | frontmatter 使用非标准 `metadata:` 嵌套 | `SKILL.md:4-6`。官方 Agent Skills 规范只要求 `name` / `description` 两个字段（`name` ≤64 字符、小写字母/数字/连字符；`description` ≤1024 字符、第三人称、含“何时使用”）。当前 `name` 合规、`description` 361 字符合规，但 `metadata.version` 属自定义扩展 | 部分宿主可能忽略或拒绝未知字段；版本唯一真源的约定依赖宿主宽容度 |
| L-09 | minor | 报告模板“可删减章节”与 SKILL “10+ 篇报告”表述张力 | `report-template.md:3` 说“删除无相关章节并明确声明未发现”；`SKILL.md:87-103` 列出固定文件清单 | 执行者可能为了凑目录生成空壳报告 |
| L-10 | minor | `openai.yaml` 无版本字段，与“版本唯一真源”文档不闭环 | `agents/openai.yaml:1-4` 仅 display_name / short_description / default_prompt | 元数据展示与 Skill 版本可能漂移 |

## 三、对照官方 Agent Skills 规范（规范）

来源：Anthropic 官方 Agent Skills 最佳实践文档（`platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices`，本次在线读取）。

| 官方要求 | 本项目现状 | 判定 |
|---|---|---|
| `name` ≤64 字符、小写字母/数字/连字符 | `codebase-learning-analyzer`，26 字符，合规 | ✅ |
| `description` ≤1024 字符、第三人称、含 what + when | 361 字符，含 “Use when...” | ✅（首句为祈使句，官方建议第三人称，属可优化项） |
| `SKILL.md` 正文 <500 行 | 105 行 | ✅ |
| references 保持**一层深**，从 `SKILL.md` 直接链接 | 两个 reference 均在 `references/` 一层 | ✅ |
| >100 行的参考文件顶部放目录 | `seven-round-review.md` 55 行、`report-template.md` 93 行 | ✅（未触发） |
| 确定性操作写成脚本，而非让模型临场生成 | 已有安装脚本，但**缺少校验脚本** | ❌ 对应 L-02 |

## 四、隔离实测命令留档

```bash
# 首次安装：输出成功，退出码 1
bash scripts/install.sh --source . --agent codex --project --dest <tmp>/skills; echo $?   # -> 1

# 重复安装：正确拒绝
bash scripts/install.sh --source . --agent codex --project --dest <tmp>/skills           # rc=2? 实测 stderr 提示，rc=1

# 强制升级：成功 + 备份，退出码仍为 1
bash scripts/install.sh --source . --agent codex --project --dest <tmp>/skills --force    # -> 1

# 参数校验：正确
--agent bogus -> rc=2；--source 与 --repo 同给 -> rc=2；--repo 无 --ref -> rc=2

# PowerShell 版本：成功且 $LASTEXITCODE 为空（正常）
& scripts/install.ps1 -Source . -Agent codex -Scope Project -Dest <tmp>/skills

# 语法检查
bash -n scripts/install.sh   # OK
```

所有临时目录已删除，工作区仅保留原始未跟踪文件。
