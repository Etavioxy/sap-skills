---
name: auto-docs-driven-loop
description: 以 plan 为唯一进度真源的实现规格——TDD 原子提交、review 循环到无严重意见、多次 e2e。触发词：按 plan 执行、review 循环、原子提交、无严重意见。
disable-model-invocation: true
---

# auto-docs-driven-loop

实现推进规格。`auto` 指流程获授权后的阶段循环自主推进，由用户明确要求触发，不得由「仓里有 plan」推断自主启动、不得递归重入；缺授权则冻结 goal 并落 plan 后报告。

如果存在没有进文档的设计决定，先落，docs 优先。

**objective 按模板写，缺项即未授权启动。**

```text
按 <plan 绝对路径> 执行阶段 <N>–<M>：
1. 每阶段 invoke [[tdd]] 先测试后实现，原子提交代码；
2. 阶段边界派 <轴清单> review 到没有轴待复核，评审报出的不符合文档之处同样修到符合；
3. 每阶段开始时把起点写进该阶段 `-commits.md` 的 fixedPoint；commits 随提交追加，`-findings.md` 的 findings 随每轮评审追加；
4. consistency.fixes 随每次文档侧修复追加、consistency.gaps 每轮重算，回写入口的阶段小节；
5. 全部阶段 review 通过后跑 <剧本数> 个 e2e 剧本到一遍过；
6. 文档改动只交付 diff 不提交；
7. 不调用需要用户在场的工具，不询问、不等待确认；
8. 每批自查：「修一条之前先查它有几处」的 grep 与阶段收尾的覆盖核对由主 agent 自己做，不派给 review；
9. 每轮评审后依次做三件：改一次文档、比一次代码与文档、跑一次 docs-review，顺序见伪代码的收敛循环。
收尾 invoke [[handoff]]。
```

阶段号、轴清单、剧本数按本 plan 填；`<plan 绝对路径>` 写全路径，不写「见 plan」。

plan 是唯一进度真源。执行期间随决策即时更新，每阶段完成写状态回 plan 再进下一阶段；不在执行时，除落 plan 那一刻外不动 plan。本规格不指定 plan 的写法与提交时机。

**一份完整的 plan 必须包含以下所有栏位：**

- Plan 级需有 `resources`、授权区、`decisions`、`reviewAxes`、`e2eRounds`。
  - 入口的阶段小节需有落点、`seams`、实现要点、验收判据、`consistency`、`status`，以及 `-commits.md` 与 `-findings.md` 的引用。
- `consistency` 属阶段级，但写在入口的阶段小节里，不进 `-findings.md`：分 `gaps` 与 `fixes` 两栏，`gaps` 记仍未闭合的文档缺口并指向 `decisions`，`fixes` 记过程中改过哪些文件约束。两者不是互补划分——`gaps` 空只说明文件与代码一致，不代表没改过文件。
- 每条 `reviewAxes` 写全 `brief`、`sourceInstruction`、`fixedSources` 与 `websearch`，字段内容用英语：`brief` 与 `sourceInstruction` 按 [[code-review]] 的对应定义写。
- `fixedSources` 是建 plan 时已能确定的源，不留给运行时再去找；它的 kind 按要核对的东西在哪决定：
  - `document`：仓内那份声明该契约的文档，按阶段改动面挑。
  - `skill`：包含与项目独立的规则或领域知识，选与轴相关的 skill，取它的名字。
  - `issue`：`issues.md` 的条目，可能包含背景上下文，取引用编号。
  - `baseline`：已成文的规则，整段直接作为源。
  - `cite`：要对齐的文档和代码在网上，且仓内某份文档已经引到它，取引用链接并附上来源文档名。
- 要用仓外文档或代码作源时，先按 [[start-a-project-outline]] `docs-format.md` 在仓内某份文档里引到那条链接，再写 `cite` 指过去；没有这份引用就不成 `cite`。
- `websearch` 是联网搜索开关：依据要实时取得、或所给源里没有的，为 `true`；与有无 `cite` 无关。
- 空栏必须保留并留白（表示待补或本无内容），不得省略；`-commits.md` 与 `-findings.md` 在阶段开始时就创建，只含标题、不预排内容，执行期由对应记录回填。
- `e2eRounds` 每个剧本写明相对 plan 的文件路径。
- 禁止新增上述之外的段落。

**plan 正文中的路径**：1. plan 下的文件，例如 scenario，用相对 plan 的路径。2. 项目本身或项目里的路径，从项目名起，形如 `<项目名>/<仓内路径>` 或 `<仓内路径>` 皆可；不用绝对路径，不以 `/` 开头；collateral 的 plan 不用相对路径指向项目，不用 `../`。3. 其余路径用脱敏后的相对或绝对路径。objective 中的路径不受本条约束。

**resources 与授权区先答清再落。** 要用的外部凭据来源、现有与否、使用时的消耗性质；会撞上的 harness 或仓内禁令，撞上时申请放行还是改做法；自行启动的进程如何停止、以什么粒度；只在当前环境成立且不可逆的操作。无法确定的项不自行假定，plan 落完后向用户逐条请求，取得答复再补写。

**plan 是进度真源，不是规格真源。** 规格在 `spec.md` 与 `concepts.md`：阶段从哪来、验收够不够，都要回到这两份去对。plan 写漏一条规格要求时，plan 自己是看不出来的——评审若只拿 plan 当参照，缺口永远零 findings。

**实现要点写本阶段交付什么，不写上游怎么实现。** 每条写本阶段交付的行为与契约义务，能被 `spec.md` 或 `concepts.md` 判真假；判它要读上游源码或类型声明的，说明写到了实现层，细节归对应 `docs/*.md`。落 plan 只读 `spec.md`、`concepts.md`、`docs/*.md`，且这些契约须在落 plan 之前写完并经用户确认。落 plan 时遇到契约缺口即停下补写，补完再建 plan；阶段范围只装代码，文档不作为阶段，待补的契约条目也不进阶段范围。

**开跑前必须整份读完 [完整伪代码运行机制](./docs/pseudocode-design.md)**——它的数据段、`preparePlan` 与 trait 钩子是这套流程的准绳；这些细节不在本文展开。

## 主循环

阶段内 invoke [[tdd]] 先测试后实现，够过即停，原子提交代码。阶段开始时先建该阶段的两份记录文件，只含标题，执行期往里追加。阶段边界连续 invoke [[code-review]] 直到没有轴留在待复核集：review 轴 = plan 登记的、本阶段生效的那些，一轴一 agent（独立上下文），各轴结论互不抵消；轴只收只看 code 可判的面，需跑程序的判据归 e2e。硬违反修代码并提交，落点在别的契约上也一样修，不新增阶段，修完重派该轴复核；judgement 分两支——评审者误读契约则改文档，真问题则改代码或记入 `decisions` 写明不改的理由。「无 hard」指某一轮评审报告无 hard，不是「已修复」。没有轴待复核之后才进 e2e，跑剧本到一遍过。

**修一条之前先查它有几处。** 子 agent 各看一段 diff，同形问题常只报一处。每条 finding 动手前，从它取出可 grep 的字面——错误形状或该错误留下的疑点，可多条——在全仓各查一次，去重后逐条判断是否同一问题。grep 只给候选，形状像而无关的排除。通过的与 finding 原处一起修。取不出字面时只修原处。

**派完就停。** 轴派出去之后，本轮到此为止：不轮询状态、不列 subagent、不趁等待做别的工作。子 agent 完成会唤醒你，报告自己回来。

收敛逐轴取舍：某一轮报无 hard 的轴退出重派，只有报 hard 的轴留在待复核集里复核；该集为空即收尾进 e2e，不再多派一轮确认。同一判据第二轮又报同类 hard，说明再派一轮治不好：把判据改成可机械核查的（测试、生成、单点检查），再收尾。

`阶段 status`：`pending` → `tdd`（进测试循环）→ `review_fix`（有待复核轴）→ `terminating`（待复核集为空）→ `done`（运行循环回写）。

e2e 轮次：本轮全部 `scenarioRuns` 无未通过项即通过；否则开下一轮。

## 阶段切分

goal 轮次上限 = Σ(每阶段生效轴数) × 2 + e2e 剧本数 × 3；每阶段生效轴数 = plan 登记的轴里该阶段生效的那些。轴的两轮是首轮派发与修完后的重派复核；剧本的三轮是本轮跑通、缺陷修复后的重跑与兜底。
阶段边界是 goal 的检查点，不强制一轮只做一个阶段；可连续执行多个阶段，全部完成后，须在手头工作完成并写完 handoff 后才可停下 goal，其他情况禁止停下。

阶段按**改动面**切：一个阶段闭住一处实现面——同一批文件、同一个契约、同一个可观测行为。review 与 e2e 都是按面派发的，一个面被拆成两个阶段，等于同一份评审做两遍、两轮 goal 花在一个面上。

- 同类改动、同类风险修复并进同一阶段。风险点不是切分单位；把同类风险修复合到同一个阶段。
- 改动面重叠的阶段合并：先后两个阶段会碰同一批文件或同一个契约，先合再动手。
- 小改动并入相邻阶段：只动一列、一个字段、一段文案、一条错误的，不单开阶段。
- 阶段的验收要是一句能判真假的话——哪种失败不再可能、哪个观测现在拿得到；写不出来就先并入别的阶段，等有判据再切。
- 划分结果落 plan；估出来的阶段数明显多于改动面数，就是切细了，当场合并。
- 该阶段不触及的面不派轴，review 成本随实际改动面走。

## 计划覆盖

阶段是从规格推出来的，不是从「已经写好的 plan」推出来的。plan 里少了一个概念，所有按 plan 判的轴都会判它「符合」，缺口就这样一路 pass 到收尾。

- plan 成建时，以及每个阶段收尾时，做一次覆盖核对：`concepts.md` 的每个条目、`spec.md` 的每条要求，逐条指到一个阶段的 seams 或实现要点。指不到的在 `decisions` 里写清不做及原因，不许留在 plan 之外。
- 覆盖核对另含文档清单：清单落 `<plan>.coverage.yaml`，键名 `must_mention_docs`，只列路径；核对判清单里每份文档是否在 plan 正文出现，不判小节与落点。清单在 plan 成建时定，范围见 [docs 差别](./docs/docs-delta.md)。

  ```bash
  cd <repo>/plans && sed -n '/^must_mention_docs:/,/^[^ ]/p' <plan>.coverage.yaml | grep '^  - ' | sed 's/^  - //' | while read d; do grep -q "$(basename $d)" <plan>.md && echo "OK $d" || echo "MISS $d"; done
  ```

- 从外部文档（报告、issue、规格的一条要求）转写阶段范围时，照抄它的原句与范围。缩窄范围必须写成 decision，并留下原句对照——转写时丢掉的半句，后面没有任何一道评审能补回来。
- spec 轴的必读含 `spec.md`、`concepts.md` 全文与该阶段点名的 `docs/*.md`；后者是逐模块机制，缺了只能判「代码符合 plan」。判据按 [[docs-review]]。
- 阶段承诺的可观测行为，必须由 e2e 真跑观测到一次，plan 才算完成。`-findings.md` 记着某能力「一条都没建」「没有一条真实记录」的，不得宣告 plan 完成。

## review 派发

源（包括固定源和动态源）的 `document` 候选常是以下几份文档，按本阶段改动面挑：

- `concepts.md`
- `spec.md`
- `docs/*.md`
- `reports/*.md`
- 如果修改对象是实验：
  - `experiments/index.md`
  - 实验的 `README.md` `spec.md`
  - 核对清单 `CHECKLIST.md` 或 case-runner 的 `cases.*`

plan、commits 记录、`Harness` 与 collateral 仓不进候选，不需要 review。

约束、必读清单、判据、报告与挂位置由 [[code-review]] 定义。

轴从本阶段的改动面推出，通常至多两条，按评审最容易漏的那一面设立；下列只作参考，按缺失风险自行判断：特殊语言与运行时特性、参照物与原型的表现对照、权威领域文献的知识规范。轴要在 `fixedSources` 里点名要核对的元素：文件、代码、行为模式、元素清单都可；只写「对齐」不算。已入 spec / standards 的面不另立轴；要加第三条须写明前两条判不了什么。

## 改动的归属

实现、测试、提交、plan 回写与端到端跑程序都由主 agent 自己做，禁止派 subagent 做改动面或代替执行。独立上下文只留给 review 轴与缺陷调查，它们只出结论，不出改动、不代跑程序。

禁止主 Agent 管理上下文，上下文交给 harness：不按自估的剩余上下文决定收尾。

## 文档结构

```
plans/
├── <主题>.md                        入口：resources · 授权 · decisions · reviewAxes · e2eRounds · 阶段小节
├── <主题>.coverage.yaml             覆盖核对的文档清单
├── <主题>-phases/
│   ├── <DD-phase-slug>-commits.md    commits · fixedPoint
│   └── <DD-phase-slug>-findings.md   每轮每轴的评审结论
└── <主题>-scenarios/
    └── <DD-kebab-case>.md           剧本
```

树里的 `DD` 为两位数字序号，`<phase-slug>` 与 `<kebab-case>` 均为连字符小写写法。

入口是索引，正文按阶段与剧本分文件落同级目录，入口逐项指到它们。主题写性质、动作与对象，不指代 docs 和 impl，不写「同步」「追平」「收敛」这类无区分性的名词。阶段两份记录的格式见 [阶段 commits 格式](./docs/phase-commits-format.md) 与 [阶段 findings 格式](./docs/phase-findings-format.md)，剧本的格式见 [剧本格式](./docs/scenario-format.md)。

## trait 与钩子

trait 是类型修饰，声明一次；钩子返回 `Ok | Rejected(reason) | Purpose(action)`；钩子的 `this` 是 trait 挂在的文件实例。

| trait | 钩子 | 判据 |
|---|---|---|
| `append-only` | `onEdit(old, new)` | old 是 new 的前缀 |
| `entry-append-only` | `onEdit(old, new)` | 逐条目同 `append-only` |
| `exclusive-commit` | `onCommit(files)` | files 只含本文件 |
| `commit-now` | `onEdit` | 修完即 `Purpose(commit)` |
| `no-commit` | `onCommit(files)` | 一律 Rejected |
| `end-of-phase` | `onEdit` / `onNextPhase(phase)` | 阶段到 `terminating` / 本文件已提交 |
| `end-of-e2e-round` | `onEdit` / `onNextE2eRound(round)` | 本轮已跑完 / 本 scenario 已过 |

## 端到端验证

e2e = 任何非单元测试且需启动整个程序的过程；单元测试不属 e2e，归测试循环。

e2e 在 review 全面完成（每轴无 hard）之后才开始；e2e 里发现缺陷时，处置见下节「缺陷处置」。

e2e 只为「必须启动整个程序才观测得到」的处境立剧本；同一处境复用同一剧本，不逐阶段新开。

e2e 写**剧本**（`Scenario`），不写脚本：脚本跑命令序列，剧本跑「用户会怎么用」。剧本写完先 review。

处境取人所在的那一段：平时从进到出做完一件事，以及他撞上异常时的那一段。两者都写成人会怎么走，不写成触发条件加结果。

- Bads
  - 按状态分支逐条填成步骤——剧本只验一个单点，形态是单元测试。
  - 拿契约取值表反推剧本清单——条目是系统自己的分块，人的路径横穿它。

剧本由主 agent 自己跑，不派 subagent 代跑。

卡点三条：agent 无法观测、无法调用、调用超时。任何超时都不算一遍过，记为卡点。

## 缺陷处置

发现一个缺陷 ⇒ 派一个独立上下文的 agent **后台**深入调查该代码问题（仍是 review，复用 `code-review`，入参 = 缺陷 + 现场说明 + 已知形状）；**调查不阻塞 e2e**，结论回来即处置，本轮结论把在飞调查计入。结论按处置对象分类：

- **`defect`**：代码与契约不符。修复 + 原子提交，该剧本回 pending（下一轮重跑）—— e2e 之后允许改代码；
- **`ambiguity`**：契约没说清或存在设计取舍。改文档；若判定为真问题则改代码或记入 `decisions` 写明不改的理由；
- **`coverage`**：剧本没覆盖到该行为。立为新的 e2e 剧本（e2e 期间不得新增 review 轴：轴只在 review 阶段由 `建模评审轴` 定）。

## 收尾

运行循环结束必然 invoke [[handoff]]，无论在收尾那一轮还是被打断时；「被打断」只由用户或 harness 判定。

交接需要写的：做到哪——阶段状态、已落 commit、`consistency.gaps` 里仍未闭合的项、接下来做什么。收尾不开新阶段、不产生代码提交。

收尾必须写一份**新的** handoff 文件，不复用、不覆盖旧 handoff；旧 handoff 只作历史参考，不作为续跑依据。新文件写到系统临时目录，回复里给出路径。

## 时间与超时

**超时必须最小且尽快触发**：禁止 sleep、timeout 从小起步逐级增大、任何超时都记为卡点。

理由：auto 流程没有人在场。卡点如果不能自己暴露，就会静默消耗 goal 轮数。

timeout 推荐值回写剧本文件的对应步骤里。

等待循环必须绑定终止条件并设有限次数。

**seam 要把时间抹掉**：当前时刻、定时器、超时与空闲判定都属于 seam，实现要能被注入或推动，测试推进时间而不是等它过去。测试或剧本里出现「等够某个时长才成立」的判据，说明 seam 没切在时间上——回测试循环补接缝，而不是调小时长或把等待留在测试里。真实时长的验收只留给 e2e，并以最小 timeout 兜底。

## Auto 规则

| 情景 | 规则 | 依据 |
|---|---|---|
| AskUserQuestion | 不调用 AskUserQuestion harness tool | 刻意无人值守 |
| 需用户选择方案 | [[elegant-code-analysis]] 判断取最优，产出 report，派 subagent review，落盘 spec / docs（不引用 report） | 无人应答时由 agent 代裁，故须独立上下文复核 |

## 规格与对账

实施内容归 [[start-a-project-outline]]（SAP）与 `docs-format.md` 管辖；本规格定对账关系：每轮 review 核对代码与文档描述，不一致则改其中一方，结果进该阶段的 `consistency`。review 读 spec、docs、concepts；可改 spec 与 docs。每轮收敛都请 invoke [[docs-review]] 审本轮文档 diff；主动 docs 修改另记决策。

`consistency` 的更新时机：`gaps` 在阶段收尾与 review 修复后重算，`fixes` 在每次文档侧修复时追加——judgement 判定为「评审者误读契约」而改文档、以及主动改文档，都算文档侧修复。`fixes` 是流水，同一文件可多次出现；`gaps` 是快照，只记当下仍不一致的。

凡遇 docs 增删——用户递来 diff、docs 提交落盘、review 改文档——先读 [docs 差别](./docs/docs-delta.md)。

## 提交边界

可提交类别仅代码。文档、review 记录、决策与歧义 diff 均不进提交，仅用户同意时提交；docs 全程不提交，只交付 diff。
