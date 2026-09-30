---
name: resource-declare
description: 声明一个实验/需求/计划占用的资源（分支与路径）。触发词：RESOURCES、资源声明、profile、占用分支、基线配对。
---

# resource-declare

为一个 plan 登记它占用的 `# RESOURCES`——登记它占用的**分支与路径**。按层给出资源与值的对应，只做登记，不写状态。
这只是一份**格式**——如果没有 plan 指定，默认写成一个新的 `RESOURCES.md`。

## 格式

`# RESOURCES - <实验/需求/计划名称>` 起头，开头说明「只登记分支与路径、不写状态」。按层分节：一层一个 `## <层名>` 标题，标题下一张 `| 资源 | 值 |` 表，一条资源一行；层数与层名照 profile，有几个层就几节：

- **各环境的层与资源名**见 `profiles/` 下的 profile。
- 以下为形态示例（非实际登记内容）：

```
## <层名>

| 资源 | 值 |
|---|---|
| <资源名> | <路径>（分支 <分支>） |
| … |

## <层名>

| 资源 | 值 |
|---|---|
| … |
```

**只登记**：分支名、路径（worktree / 挂载点）。**不写**：commit、push、checkout、进程、锁——状态去看各仓自己的 git。资源占用不受提交动作影响。

## profile

跨环境用 profile 登记：同一份资源声明在各机器的路径不同，`*.preset.profile` 与 `*.user.profile` 分开承载。

```
resource-declare/
  ├── SKILL.md
  ├── profiles.md           # 由 profiles/ 生成：各层登记什么与 skill
  └── profiles/
      ├── *.preset.profile  # 进仓的共享默认
      └── *.user.profile    # 本机专用，ignore
```

- 两种 profile 是同一份类型，只是值不同：`.preset.profile` 的路径与分支是可共享的默认，`.user.profile` 是本机自己的。
- **一个环境一份 profile**：两种 profile 的文件名都按同一套 `env` 命名，**不允许重名**——重名即两份定义打架，没有优先级可讲。

## 层类型

每层声明一个类型，规矩据此定：

| 类型 | 规矩 |
|---|---|
| `git` | 一个 git 仓库；登记分支，不在其内做其他形态的改动。 |
| `worktree` | git 分支的检出视图；分支即真源，worktree 用完即弃，摘除前确认无未提交内容。 |
| `p4` | 由 P4 管理的资产；不进 git，工作树显示为脏时按 P4 sync 处理，不当作改动。 |
| `docs-repo` | 文档子仓的挂载容器；自身不能 git，内含若干独立 doc 仓，文件在源子仓提交后才挂得出来。 |

## 规则

规则后续会扩充，逐条列。

- `p4` **修已提交的 CL 开新分支**：CL 已提交后再修（如 review 意见），不往原分支续 commit——从已提交点新开修复分支承载，并在对应登记处补登记该分支。
- `worktree` **只用活动期**：worktree 只是分支的临时检出视图，不承载任何独有状态——分支即真源。改动一旦落分支提交，worktree 就可随时 `git worktree remove` 摘除（分支保留，随时可重新检出）。不给已落分支的 worktree 做长期登记；登记的是分支与挂载点。摘除前核验两步：
  1. `git status --porcelain` 干净（无未提交/未跟踪内容）；
  2. `git status --ignored --porcelain` 扫 ignore 文件——porcelain 看不见 .gitignore 排除的内容，而其中有价值者（本地配置、密钥、数据快照、构建产物等）不进任何分支，摘除即永久丢失。发现此类文件必须先列给用户确认，不得静默删除。
