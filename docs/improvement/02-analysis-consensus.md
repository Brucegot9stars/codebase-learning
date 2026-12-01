# 交叉裁决：三方分析共识与定级

> 输入：Lead 实测（`01-analysis-lead.md`）、架构师分析、红队审计、Anthropic 官方 Skill 规范。
> 裁决口径：**对外承诺是否可验证**优先于「用户能否勉强得到报告」。据此 M8 上调为 blocker。
> 状态：设计期，未改动任何 Skill 文件。

## 一、裁决口径声明（重要）

`SKILL.md:3` 的 frontmatter 承诺 "produce evidence-backed documents"，`README.md:1-3` 把「有证据、有规划、可复核」写进产品定义。因此：

- **证据链可回溯是产品的对外契约，不是内部代码质量项。**
- 架构师与红队在技术事实上无分歧，仅定级口径不同。本裁决采用严格口径：**承诺不可验证 = blocker**。
- 结论：M8（`SKILL.md:49` 要求 evidence IDs resolve，但 `report-template.md` 没有 Evidence ID 列，人工亦无法核对）定为 **blocker**，修复动作不变（P0-c）。

## 二、Blocker 清单（必须修，否则产品承诺不成立）

| 编号 | 问题 | 三方来源 | 裁决依据 | 修复动作 |
|---|---|---|---|---|
| B-1 | `install.sh` 成功安装退出码 1 | Lead L-01 / 红队 B1 | 隔离实测 `$?=1`；根因 `install.sh:26,46-47` EXIT trap | trap 清理函数末尾显式 `return 0`；纳入冒烟测试 |
| B-2 | 文档原始命令 `--source .` 必然失败 | 红队 B2 | 隔离副本精确复现 → `Source and destination must differ`, rc=1；Lead 此前加 `--dest` 才成功 | 改脚本：源为项目自身且未给 `--dest` 时自动选外部目标或明确报错指引；同步修文档命令 |
| B-3 | 校验脚本 `quick_validate.py` 不存在且写死个人临时路径 | Lead L-02 / 红队 B3 | 全仓库仅 `validate.yml`；路径含用户名与 run-tmp hash | 新增自包含 `scripts/validate_skill.py`，CI 与文档统一指向 |
| B-4 | 证据链断裂（模板无 Evidence ID / Reachability 列） | 红队 M8 / 架构师 | `SKILL.md:49` 承诺无法核对；触发面即承诺 | 模板加 `Evidence ID`、`Reachability` 列；topic 表格加 `Evidence ID`；校验脚本接入 |
| B-5 | Survey 模式与强制七轮审阅矛盾、无逃生舱 | Lead L-05 / 红队 M12 / 架构师 BLOCKER-1 | `SKILL.md:19` vs `SKILL.md:48`；`seven-round-review.md:3` 无豁免 | **需用户决策**：模式绑定审阅深度（破坏性，触及 versioning.md）或仅补文档说明 |

> B-5 属流程契约变更，单列待确认，不与其他 P0 混在一起实施。

## 三、Major 清单

| 编号 | 问题 | 来源 | 修复动作 |
|---|---|---|---|
| M-1 | CI 版本断言恒真（`validate.yml:42` 因 `## Unreleased` 永真） | Lead L-03 / 红队 M1 | 断言精确到 `## {v} - YYYY-MM-DD` 或校验 Unreleased+版本并存逻辑 |
| M-2 | 版本正则三处不一致，commit ref 实际不支持 | Lead L-04 / 红队 M2/M3 | 统一正则；`git clone --branch <sha>` 实测 rc=128，改用 `git init + fetch + checkout` 或文档明确只支持 tag/branch |
| M-3 | 两端安装脚本行为不对称（symlink、前缀重叠检查、name 校验） | Lead L-04 / 红队 M4/M5 | 抽取共享契约，两端对齐 |
| M-4 | README 仓库结构失配 + usage 章节断裂 | Lead L-06 / 红队 M6 | 修正结构树与 usage 标题 |
| M-5 | 生命周期 8 分类缺操作化判定过程 | 架构师 MAJOR-2 / 红队 | 补 `references/lifecycle-decision.md` 决策表 |
| M-6 | 无 token/上下文预算、检查点与失败恢复 | 架构师 BLOCKER-2 | SKILL.md 增补预算与检查点规则（设计期纳入 P1） |
| M-7 | 安全边界 CI 正则可绕过（`.env.production` 等） | 红队 M11 | 修正则为实际 git 文件扫描 |
| M-8 | 无安装脚本自动化测试 | Lead L-07 | 校验脚本增加安装冒烟测试 |

## 四、架构师三组分歧裁决

| 分歧点 | 方案 A | 方案 B | 裁决 |
|---|---|---|---|
| C1 证据链 | 轻量脚本查字段 | 结构化证据账本 + 校验器 | **B**，但分期：先补字段，校验器随 B-3 校验脚本一并落地 |
| C2 生命周期 | 单文件决策表 | 信号矩阵 + 裁定规则 | **B**，操作化附录，避免误判 dead code |
| C3 审阅深度 | 模式绑定矩阵（Survey 跳过七轮） | 自适应 + 风险升级 + 显式降级 | **交由用户决策**（B-5），因其触及 `versioning.md`「不降低七轮审阅要求」 |

## 五、共识：必须保留的机制

1. 证据优先 + 置信度标注（`SKILL.md:25-35,74-83`）——产品定义，不可删。
2. 生命周期与可达性分离（`SKILL.md:40,81`；`docs/design.md:35-37`）——纠正「文件存在即活跃」误判。
3. 静态事实与运行事实分离并给验证实验（`SKILL.md:26,78`）——防止伪造性能数据。
4. 七轮审阅的独立发现 → 冲突裁决 → 修正闭环（`seven-round-review.md:20,48-54`）——质量门槛的骨架。
5. 无证据主题显式标注「未发现」（`SKILL.md:62`）——反填充机制。

## 六、共识：明确不做（YAGNI）

- 增量重分析 / 报告 diff 引擎
- 全语言示例库与框架特化分支
- 并行调度框架与分布式审阅
- 在线服务、Web UI、报告托管
- 第三方静态分析工具深度集成（保留为验证建议即可）
