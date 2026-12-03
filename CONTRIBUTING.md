# Contributing

感谢参与 Codebase Learning Analyzer。

## 提交前检查

```powershell
python scripts/validate_skill.py
python -m unittest discover -s tests
python -m unittest discover -s tests/fixtures/learning
```

加上安装冒烟测试（需要 bash 或 PowerShell）：

```powershell
python scripts/validate_skill.py --smoke --smoke-shell powershell
```

```bash
python scripts/validate_skill.py --smoke --smoke-shell bash
```

校验脚本仅用 Python 标准库，会检查 frontmatter、必需文件、reference 链接、证据契约、版本一致性与敏感文件名；`--smoke` 会在隔离临时目录验证安装与升级行为。

同时确认：

- `SKILL.md` 的 frontmatter 有效
- 引用的 reference 文件存在
- 没有密钥、Token、私钥或生产数据
- 文档中的路径与 Skill 结构一致
- 对分析流程的修改同步更新 README 和 CHANGELOG
- 用户可见行为变化时同步更新 `docs/installation.md` 或其他相关文档
- 按 [`docs/versioning.md`](docs/versioning.md) 更新 `SKILL.md` 版本并完成发布检查
- 不把运行时假设写成静态事实

## 修改原则

- 保持 Skill 与具体语言、框架和仓库解耦
- 新增规则应说明它解决的误判或质量问题
- 保留证据和生命周期要求，以及 Deep study 的七个默认审阅视角
- 改变学习工作流时，按[学习任务评测](docs/learning-evaluation.md)重跑受影响的场景
- 规则要能指导 Agent 做出决策，避免添加泛泛的教程内容
- 改动应尽量小而明确，并补充对应文档
- `references/report-template.md` 和 `references/seven-round-review.md` 是可分发 Skill 的组成部分，必须保留在 Skill 目录内
- 本仓库的 `docs/` 用于说明 Skill；被分析项目产生的报告位于被分析项目的 `docs/codebase-learning/`，不会提交到本仓库

## Scripts

- Both installers support `codex`, `claude`, `pi`, `workbuddy`, and `shared`, with project/user scope, local source, remote Git ref, and explicit force upgrades.
- Remote installation requires an explicit ref and checks the Skill manifest before changing the destination.


请在 PR 中说明：

1. 修改了什么
2. 为什么需要修改
3. 对分析流程和输出结构的影响
4. 是否更新了参考文档
5. 如何验证
