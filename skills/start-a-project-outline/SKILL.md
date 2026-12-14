---
name: start-a-project-outline
description: SAP 是从想法到落地的通用项目推进框架。在使用 SAP 推进任何项目时 invoke。获取阶段规范（spike、example-insights、experiments、elegant code、E2E scenario 等）。新建、修改任何 SAP 文档（ideas.md、concepts.md、spec.md、docs/*.md、experiments/index.md、plans/<plan>-scenarios/）时，必须先通读适用的 format 文档。
---

# Start-A-Project Outline

## 阶段与定位

| 阶段 | 完成标志 | 相关文件 |
|---|---|---|
| ideas | 一句话需求，尚无成形概念 | ideas.md |
| spike | 需求相关的系统已初步测试，概念所依赖的判断已形成 | — |
| concepts | 核心概念已提出并对齐 | concepts.md |
| spec1 | 只有基础的设计，只包含技术栈和初步的分析，初稿已产出 | spec.md |
| spec1 > tech-stack | 技术选型已定，分工未定 | spec.md |
| spec1 > example-insights | 数据从产生到消费的完整链路已用真实数据/图具体化 | docs/example-insights/ |
| experiments | 已列 fail-fast 实验清单，正在验证 | experiments/index.md |
| experiments > brainstorming | 实验清单已定，正在对比解法方案 | — |
| experiments > proposition | 实验写成一条命题，写并跑通，尚未用验证产物核对 | README.md |
| experiments > checks | 建立核对清单，用验证产物逐项核对命题中的关键路径 | 验证产物 |
| experiments > validation | 已用验证产物核对结果，生成可供展示给用户的内容，待出结论 | 验证产物 |
| spec2 | 完整规格文档（随 src 阶段持续修订，不是一次定稿） | spec.md |
| spec2 > structure | spec2 的模块结构/目录布局已定，随 src 微调 | spec.md |
| spec2 > docs | 实现层文档（docs/*.md），随 src 持续修订 | docs/*.md |
| spec2 > product-experience | 产品行为写成 Lisp 模型，界面与状态有可核对的描述 | docs/product-experience/*.md |
| docs-audit | 文档产物已回看，偏离与待问已列出并处置 | — |
| structure & src | 目录/模块结构已定，正在从实验代码迁移、跑通、强化、补文档 | spec.md |
| structure & src > first runthrough | 实验代码迁移完，连接层已搭好，跑通一次 | — |
| structure & src > elegant code | 对概念的代码设计模式优雅化：增加约束，提高抽象程度，减少耦合，可读可维护 | — |
| structure & src > decoupling & flattening | 模块解耦与调用层级压平已落地，跨模块依赖收敛 | — |
| structure & src > test framework | 测试运行器、fixture、断言与覆盖率报告已就位 | — |
| structure & src > test framework > e2e | 端到端测试已写出并跑通，链路从起点到消费的每一环都有用例 | — |
| structure & src > test framework > test-audit | 测试数量已压减，留下的每条都承重，删与留各有依据 | — |
| structure & src > sandboxing | 完成 seams 设计，多实例复用和沙箱隔离已跑通 | — |
| plan | 基础实现已完成，正在定下一版本的测试计划 | plans/*.md |
| plan > scenario | 端到端剧本完整写成并附带判据 | plans/<plan-name>-scenarios/*.md |
| plan > auto-loop | 阶段循环自主推进：tdd → review → e2e，阶段边界回写 plan | — |

## 文档结构和职责

- **concept**（concepts.md）: ① 术语与概念定义，全系统唯一术语源 ② 概念间关系（覆盖矩阵） ③ 供各文档引用标号，不重复定义
- **spec**（spec.md）: ① 技术决策 / 选型 ② 模块结构 / 目录布局，随 src 修订；文档导航与格式规范归 docs/docs-spec.md
- **docs/\*.md**（实现层文档）: ① 分模块契约，设计原则 ② 推导依据，降低复杂性的思路 ③ 确定性的实现细节，是 spec 所有决策的全面解析
- **process notes**（过程记录文档）: ① 连续记录某一时刻的过程，各自的结论只属于那一刻 ② 不随文档重构改动，也不追写后来的结论 ③ 不被正式文档引用
- **middle layer docs**（example-insights、product-experience）: ① 结在设计文档与实现代码之间，只转化设计，供实现侧落地 ② 把抽象的设计落成可核对的具体形态

## collateral repo

主仓用于 publish，过程件不进主仓。collateral repo 不是必选——用户要求时才建。

- **落点**：`.agents/<项目><版本号><名称>/`，`.agents/` 本身是容器，不是仓；每个版本建自己的 collateral 仓，各为独立私有仓，仓内可按工作主题分目录；collateral repo 路径必须先交用户确认。
- **内容**：draft、issue、friction、map/ticket、调研 report 等过程记录——这些是否放 collateral 由用户定义。仓根放 `README.md` 自述本仓承载什么、各文件是什么。
- **与主仓的关系**：主仓 `.gitignore` 排除 `.agents/`，两者各自成仓、各自提交；跨仓引用只写路径，不复制内容。
- **提交**：粒度同「原子提交」。

## 阶段细则

阶段表一行一句，展开的规则按阶段收在这里：

- `spike` → [`spike-stage.md`](./spike-stage.md)
- `experiments` → [`experiments-stage.md`](./experiments-stage.md)
- `docs-audit` → [`docs-audit-stage.md`](./docs-audit-stage.md)
- `structure & src > elegant code` → invoke [[elegant-code-analysis]]
- `spec2 > product-experience` → invoke [[lisp-product-model]]
- `plan` 及子阶段 → invoke [[auto-docs-driven-loop]] 查看

## 文档格式规范

各文档的具体格式见描述和 format（写/改文档前先通读 format 文件或 skill）：

- `ideas.md` → 文档只有一句话，写项目解决的需求，可以是用户原话补充上下文后写入；不写标题、阶段、日期、待决问题、事实、下一步，不写技术细节和讨论
- `concepts.md` → [`concepts-format.md`](./concepts-format.md)
- `spec.md` → [`spec-format.md`](./spec-format.md)
- `docs/example-insights/**/*.md` → invoke [[insights-journey]]
- `docs/*.md` → [`docs-format.md`](./docs-format.md)
- `docs/product-experience/**/*.md` → invoke [[lisp-product-model]]
- `experiments/<DD-kebab-case>/README.md` → [`experiment-readme-format.md`](./experiment-readme-format.md)
- `cases.* / runner.*` → [`experiment-case-runner-format.md`](./experiment-case-runner-format.md)
- `plans/<plan-name>-{scenarios,phases}/*` → 格式见 [[auto-docs-driven-loop]] 的 `docs/`
- Process Notes
  - `drafts/YYYY-MM-DD-<topic>.md`：一段过程的叙事性记录。根据用户约定的过程区间写：逐字用户原话、被否思路、犯错原因、尝试过的命令、踩坑过程；每隔几次在合适位置补充：阶段结论、原理归纳。读用 `tail`，追加用 `echo … >>`，不改既有行。

## 对抗收敛

相邻阶段会互相修正，允许早期结论被后期结果推翻：

- spec ↔ experiments：实验可以推翻或演化规格决定（技术选型等），规格同时约束实验边界。
- structure ↔ src：结构约束源码组织，源码实现中的真实约束会反推结构微调。
- docs ↔ middle layer docs ↔ src：docs 定下算法与取值，middle layer docs 落成这一次的具体片段，写不出的地方暴露 docs 没说清的部分；落到 src 时真实收付反过来修正它的写法。
- structure & src → experiments：实现卡住或达不到最优，拆分为实验命题独立验证。

## 原子提交

事务一致：错误与修复合并进同一次提交；迭代过程保留，不同的迭代步骤各自成一条 commit，不吞并成一个大提交。

## Markdown driven

开发过程的产物都以 Markdown 承载。

- **Markdown as Shared Memory**：人和 Agent 的共识、知识和经验积累与分发。
- **Markdown as Declarative Intent**：以声明和愿景表达本质需求，将实现空间交给模型。
- **Markdown as Dual Representation**：描述性文字表达动态过程，结构性文字表达静态布局。
- **Markdown as Agent Program**：模型解释文档，Agent 根据工作流和校验规则执行并改进自身行为。
