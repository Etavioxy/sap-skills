# sap-skills

[English](README.md) | 中文

[![skills.sh](https://img.shields.io/badge/skills.sh-sap--skills-8A2BE2)](https://www.skills.sh/skills/etavioxy/sap-skills)

Start A Project Skills：我的项目阶段规范，结合 fail-fast DDD 多重检查。

ideas → concepts → spec → experiments → structure & src → plan & acceptance

为什么做、愿景是什么——见 [VISION.zh.md](VISION.zh.md)。

## 安装

### 一键安装

```bash
# 安装
npx skills add Etavioxy/sap-skills

# 卸载
npx skills remove sap-skills
```

### 手动安装

先 clone 本仓库，用脚本安装管理所有 skills，以 Claude 为例：

```bash
# 安装
./install.sh ~/.claude/skills/

# 卸载
./install.sh ~/.claude/skills/ --uninstall
```

## 外部依赖

`report-from-websearch` 在需要 web 调研时引用 [mattpocock/skills](https://github.com/mattpocock/skills) 中的 research skill，不随本仓库分发。

`auto-docs-driven-loop` 驱动 `tdd`、`code-review`；两者不随本仓库分发。

## Skills

- [start-a-project-outline](skills/start-a-project-outline/SKILL.md) — SAP 流程框架：判断项目当前阶段与下一步
- [docs-review](skills/docs-review/SKILL.md) — 审查文档的结构、契约与表达问题
- [structure-design](skills/structure-design/SKILL.md) — 多产物 / 多语言仓库的目录布局与 workspace 协调
- [plan-analysis-matrix](skills/plan-analysis-matrix/SKILL.md) — 多方案梯度对比、核心痛点聚焦、推荐路径
- [report-from-websearch](skills/report-from-websearch/SKILL.md) — 把调研素材沉淀为证据分级的 markdown 报告
- [goals-gate-approver](skills/goals-gate-approver/SKILL.md) — 管理持续变化的用户约束并执行门禁
- [elegant-code-analysis](skills/elegant-code-analysis/SKILL.md) — 改代码前评估候选方案：影响面、一致性、方案取舍
- [name-full-semantics](skills/name-full-semantics/SKILL.md) — 符号命名写全归属与位置：这是哪个任务的哪一环
- [resource-declare](skills/resource-declare/SKILL.md) — 声明一个实验/需求/计划占用的资源：按层登记分支与路径，不写状态
- [auto-docs-driven-loop](skills/auto-docs-driven-loop/SKILL.md) — 以 plan 为唯一进度真源的实现推进循环：TDD 原子提交、review 收到无硬违反、多次 e2e
- [insights-journey](skills/insights-journey/SKILL.md) — 把数据链路的实际过程写成一组文档：具体取值、真实格式与落点位置
- [lisp-product-model](skills/lisp-product-model/SKILL.md) — 用 Lisp 维护产品模型，作为产品行为设计与前端实现之间的中间层

## License

[MIT](LICENSE)
