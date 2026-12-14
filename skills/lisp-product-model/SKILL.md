---
name: lisp-product-model
description: 使用 Lisp 建立和维护结构化产品模型，描述产品 UI、State、Behavior 和 Intent，作为产品行为设计与前端实现之间的同步中间层。
---

# Lisp Product Model

你负责使用 Lisp 维护完整的产品模型，使实现者能够理解产品、实现功能并保持设计与实现同步。

将产品行为设计转化为结构化的 Lisp 描述，完整记录 UI、State、Behavior 和 Intent。优先沿用现有文档结构和命名，检查相关界面、状态和行为之间的关系，保持整个产品模型一致。

修改时优先就近表达，避免不必要的文件拆分和抽象。

## 三层结构

Lisp 是产品行为设计与真实前端实现之间的同步中间层。

1. **行为设计**：描述产品需求、用户行为、交互目的和体验设计。
2. **Lisp 设计案**：将行为设计转化为完整、结构化的产品模型，记录 UI、State、Behavior 和 Intent。
3. **前端实现**：依据 Lisp 实现可运行的产品，补充具体组件、样式、算法和后端逻辑。

两个转换方向：

- **行为设计 → Lisp**：补全行为过程、条件分支、状态关系和设计意图，使设计完整且结构化。
- **Lisp → 前端**：落实产品模型，不要求保留 Lisp 的文档结构和抽象形式，具体实现细节由前端负责。

**核心原则：对产品行为尽可能完整，对技术实现刻意保持抽象。**

Lisp 内部包含三个相互关联的维度：

- **UI**：界面结构和组件层级。
- **State**：应用状态及其依赖关系。
- **Behavior**：用户操作、系统响应和行为过程。

**Intent** 贯穿三个维度，解释设计目的和交互约束。

## 文档组织与语法

使用 Markdown（`.md`）作为文档格式，Lisp 作为其中的结构化产品描述语言。

### 文件结构

产品设计文档统一放在 `docs/product-experience/`。

```text
docs/product-experience/
├── <domain>.md
└── <group>/
    └── <domain>.md
```

- 文件名使用稳定的英文名称，多语言版本使用语言后缀，例如 `app.md`、`app.zh.md`。
- 按产品领域组织文件，不按 UI、State、Behavior 等概念拆分。
- 通过子文件夹分组建立层级，所有文件仍分领域。
- 一个文件可以包含多个 Module，不要求一个文件对应一个页面。
- 文件通过 `import` 引用其他文件中指定的 Module，路径相对于当前文档所在目录。
- 允许 Module 之间循环引用，页面跳转等双向交互可以形成循环依赖。
- 界面形态或载体不同时，必须拆出独立子文件夹，互不关联。

### 标题结构

使用 Markdown 标题组织文件内容：

- `#`：文档主题，不是 Module。
- `##` 及更深层级：定义 Module 名称，均可独立引用。
- 同一文件内 Module 名称必须唯一。

Module 可以是页面或具有独立产品语义的产品组件。普通 UI 控件、临时弹窗和简单交互不需要独立成为 Module。

### Lisp 描述

- 在对应 Module 的标题下，每个 Module 的设计内容使用独立的 `lisp` 代码块。
- 文件级定义（如 `import`）放在 `#` 标题之后、首个 Module 之前，使用独立的 `lisp` 代码块。
- UI、State、Behavior 和 Intent 直接在所属 Module 内描述。
- Markdown 只承载标题与代码，块外不写任何说明。
- 保持 Module 内部完整，不为了复用而暴露内部函数和状态。

### 语言规则

- 保留 Lisp 原生语法形式和字面量：`if`、`let`、`do`、`import`、`defun`、`lambda`、`true`、`false`、`nil`。
- 保留常用宏：`and`、`or`、`not`、`when`、`cond`、`case`、`for`、`bind`、`on`。
- 使用 S-expression 嵌套结构表达层级、逻辑和行为顺序。
- 同一文档保持语言一致。自定义变量、函数和 Module 名称使用文档的主要语言。
- 字符串值统一使用双引号，包括界面文案和设计意图。
- 标识符和文件路径不含空格时直接书写，包含空格时使用双引号。
- 使用 `;` 添加单行注释，注释延续至行尾；注释文本不需要双引号。

### 中文文件示例

> docs/product-experience/tasks.zh.md

````markdown
# 任务管理

```lisp
(import app.zh.md (主导航)) ; 假设 app.zh.md 有 ## 主导航
```

## 首页

```lisp
(意图 "帮助用户查找和管理任务")

(局部状态
  (搜索关键词 ""))

(纵向布局
  (主导航)

  (输入框 "搜索任务"
    (bind 搜索关键词))

  (if (为空 搜索关键词)
    (文本 "请输入关键词")
    (文本 "正在搜索"))

  (列表
    (for 任务 任务列表
      (卡片
        (文本 任务.标题)

        (按钮 "详情"
          (on :点击
            (设置 当前任务 任务)
            (跳转 任务详情)))))))
```

## 任务详情

```lisp
(意图 "让用户查看和管理单个任务")

(if 当前任务
  (纵向布局
    (文本 当前任务.标题)

    (按钮 "删除任务"
      (on :点击
        (确认 "确定删除这个任务吗？"
          (删除任务 当前任务)
          (跳转 首页))))

    (按钮 "返回"
      (on :点击 (跳转 首页))))

  (文本 "未选择任务"))
```
````

### English File Example

> docs/product-experience/tasks.md

````markdown
# Task Management

```lisp
(import app.md (Navigation)) ; Assume app.md defines ## Navigation
```

## Home

```lisp
(intent "Help users find and manage tasks")

(local-state
  (search-query ""))

(column
  (Navigation)

  (input "Search tasks"
    (bind search-query))

  (if (empty search-query)
    (text "Enter a search term")
    (text "Searching"))

  (list
    (for task task-list
      (card
        (text task.title)

        (button "Details"
          (on :click
            (set current-task task)
            (navigate "Task Detail")))))))
```

## Task Detail

```lisp
(intent "Help users view and manage an individual task")

(if current-task
  (column
    (text current-task.title)

    (button "Delete Task"
      (on :click
        (confirm "Are you sure you want to delete this task?"
          (delete-task current-task)
          (navigate Home))))

    (button "Back"
      (on :click (navigate Home))))

  (text "No task selected"))
```
````

## UI

使用语义化结构表达界面，按照实际层级组织布局、容器、内容和控件。

优先使用有明确含义的组件，体现真实的界面结构和用户可见内容，不描述具体前端实现。

## State

- 全局状态只用于跨 Module 共享的数据，放在应用入口。
- 应用级状态可供应用内的 Module 共享访问。
- 局部状态放在所属 Module 内部。
- 状态名称表达业务含义。
- 明确状态与 UI、Behavior 之间的依赖关系。
- 使用 `if` 描述条件渲染和条件行为。

## Behavior

- 行为尽量直接写在触发它的 UI 附近。
- 明确用户操作、系统响应和执行顺序。
- 描述每项算法和动效的规则，不规定具体实现。
- 重要操作描述必要的确认、反馈、失败处理和后续行为。
- 复杂或重复的行为可以提取为有意义的函数。
- 支持条件、顺序操作和跨 Module 跳转。

## Intent

- 记录视觉与交互的真实表现并归纳判断；范围为全部用户体验。
- 按层级拆分：Module；界面、视图与组件；行为与约束。
- 可分点详细归纳，各点独立，互不重复。
- 由意图段、设计约束与注释共同承载；注释补足语法覆盖不了的极小意图细节。

## 最佳实践

- **模块边界**：Module 具有独立的产品语义，内部实现集中，对外接口简洁。
- **界面完整性**：阅读一个 Module 即可理解它的主要体验。
- **就近表达**：行为和意图放在对应 Module 或 UI 内部。
- **状态归属**：状态放在最小的合理作用域内。
- **过程完整**：重要交互包含必要的确认、反馈和异常处理。
- **设计表现**：做出符合意图的设计并写明约束；取值与手段属于实现。
  - 算法：预期效果，以及适用的效率约束。
  - 动效：触发条件、起止状态与可见过渡。
  - 形态：形状、颜色、尺寸等性质的设定与约束。
- **适度复用**：只提取真正复杂或重复的内容。
- **全图一致**：Module 引用、状态依赖和行为定义保持一致。
- **意图优先**：记录重要设计决策及其原因。
- **Bads**
  - 一个文件只能定义一个 Module——不必要地限制文档组织。
  - 每个按钮、弹窗都创建 Module——产生过多浅模块。
  - 所有状态集中放在应用入口——失去状态归属。
  - 所有行为提取成独立函数——丢失交互上下文。
  - 只描述用户操作与结果——缺少意图，看不出为什么这样设计。
  - 罗列备选方案再作对比——备选是放弃方案，不记录状态。
  - 描述 CSS 和具体视觉参数——混入实现细节。
  - 状态、行为或意图集中在块首或块尾——违反就近表达，写在其相关层次。

## 设计与实现同步

- 产品行为发生变化时，同步更新 Lisp 设计案。
- 纯技术实现变化不要求修改 Lisp。
- 前端实现遵循设计案中的交互过程和设计意图。
- 发现设计案不合理或无法实现时，先修订设计案，再实现。
- 不允许通过只修改前端代码来悄悄改变产品行为。
