# case-runner 格式规范

case-runner 是验证产物的一种形式：`cases.*` 与 `runner.*` 两个代码文件，可运行、可复跑。形式的清单与核对清单的要求归 [experiments-stage.md](./experiments-stage.md)；README 的「验证产物表」怎么写归 [experiment-readme-format.md](./experiment-readme-format.md)。

两个文件名里的 `.*` 指本实验语言对应的扩展名，如 `cases.ts`、`runner.py`。

## cases.* — case 验收框架（代码文件）

- 根据用户的需要（命题），编写 case。
- `cases.*` ——代码文件，是可运行的验收，注意不是 `.md` 文档。
- `cases.*` 是一个文件——所有 case 及其 action（script）写在这一个文件里，不拆成多个脚本文件。
- 全部测试都要放在 `cases.*` 展示出来——直接用 cases 运行，不另建 `tests/` 目录或独立测试文件。

### caseenv（可选）

- caseenv 是 case 的运行环境，与 cases 同处（代码文件）。
- **可选**——只有需要**多个不同规模和特点**的环境时才声明。
- case 用 `envs` 声明它适用的 caseenv，可在一个或多个 caseenv 上验证。

### case 文件内部结构

每个 case 声明「一个场景下应该成立什么」。结构体 + 注释：

```
case <name> {
  type:     <case 类型>            // 不同类字段不同
  story:    <story 背景>           // 必选，用自然语言全部概括
  action:   <执行被测能力的动作序列> // 可选，通常为数组——调用 runner 提供的能力，按序执行
  scene:    <场景构造>              // 可选，构造验证场景
  data:     { ... }                // 一个序列化对象，runner 注入的输入数据，结构随 action 而定
  envs:     <caseenv 列表>         // 可选，此 case 适用的 caseenv
  expect:   <期望>                 // 可选，验证应成立的结果
  metrics:  <指标引用列表>          // 可选，声明此 case 需采集的指标
  reason:   <说明>                 // 可选，case 的补充说明
  ...                             // 可自行补充
}
```

## runner.* — 验证执行（被 cases import 的函数库）

`runner.*` 是函数库。cases 会使用 runner 的能力。作用：

1. **提供 case 的 action 所需能力**——runner 暴露能力函数，case 的 `action` 数组引用它们执行被测功能。
2. **准备基础设施函数**——起/收环境（沙盒构造）、读执行日志、场景编排等。
3. **执行验证**——runner 提供 `run_case`（构造场景 → 执行 action → 核对 expect）；涉及多 caseenv 时按 case 的 `envs` 组合验证。
4. **记录测量结果**——每次 `run_case` 输出关联 case / caseenv 的原始测量值；跨运行汇总须标明聚合方式。
