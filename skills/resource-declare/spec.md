# spec — resource-declare 的 profile 与生成流程

Notes 域：不被 `SKILL.md` 链接，不提供给调用 skill 的 agent；仅供编辑本 skill 的 agent 读。

## profile 的 YAML 类型

`profiles/*.preset.profile`、`profiles/*.user.profile` 都是这份类型。只有 `.preset.profile` 进仓，`.user.profile` 被 `.gitignore` 排除。

```
Profile = {
    env:         str,                  # 环境名，必填；须等于文件名去 `.preset.profile` / `.user.profile` 后的部分
    metadata:    Metadata,             # 必填；进制品
    layers:      { LayerName: Layer }, # 按声明顺序；层名可改
    rules:       [str],                # 可选；本 profile 自己的规矩，可引用本 profile 的层名
}

Metadata = {
    description: str,                  # 这个环境的身份声明；进制品，规矩见「metadata.description 写什么」
}

Layer = {
    type:             TypeName,             # 必填；取值见 SKILL.md 的层类型清单
    description:      str,                  # 该层登记什么，必填
    referenceSkills:  [str],                # 可选；该层用到的 skill 名，登记时按需 invoke
    items:            [Item],
}

Item = {
    name:  str,                        # 资源名（如「引擎树」「SSOT 路径」）
    value: str,                        # 登记值：路径、分支，或二者组合；不写状态
}
```

## metadata.description 写什么

每份 profile 配一条描述，它由 `profiles.md` 列出。这一节只管**写什么**——挑环境的机制（拿 env 去取哪份文件）见「生成器契约」。描述是读的人在看到各层登记值之前的唯一判断依据，**用来挑环境，不是用来当目录**。规矩：

1. **写环境能干什么，不写它有什么**。读者读完能回答「我这活是不是落在它里面」。
2. **给出用它的理由**：这个环境里会同时动到哪些对象、由此产生什么约束。缺了这句，描述就只剩名字。
3. **不得复述 `layers`**：不列层名、不列资源名、不写路径与分支、不写层数。那是同一事实的第二份家，改一次层就漂一次。
4. **不写机器差别**：盘符、绝对路径、本机覆盖项——换台机器就变的一律不进。
5. **不写状态与流程**：不含 commit、push、checkout、进程、锁，也不叙述步骤；状态看各仓自己的 git。

一句通顺的话就够，不必分点、不必起标题。

**规矩分三层归属，各写各的家**：

- **通用规矩** → `SKILL.md` 的规则节，跨环境不变；
- **类型的规矩** → `SKILL.md` 的层类型清单，按类型写一遍，同类型的层共享；
- **本 profile 的规矩** → `rules`，只在环境内成立（如「客户端与反射域禁止用基线分支」——它引用的是层名，不是类型）。

## 为什么分成 profile

同一份资源声明在不同机器上的路径不同，因此拆两类：两者是同一份类型（`env`、`metadata`、`layers`、`rules` 全都一样），差别只在值能不能共享。

- `*.preset.profile` 进仓，承载该环境的共享默认；
- `*.user.profile` 本机专用，ignore，不进任何仓。

**一个环境一份 profile**：两类文件共用同一套 `env` 命名，**不允许重名**。重名不是「谁覆盖谁」——两份定义打架，按错处理。

## 生成器契约

`tools/extract-profiles.py` 读 `profiles/*.profile`，写出一份「环境 → 各层登记什么 + skill 总和」的清单。

- 输入：`profiles/` 下全部 `*.profile`（preset 与 user 同类同读），按文件名排序。
- 输出：仓根 `profiles.md`，本地生成物，不进仓（`.gitignore` 排除）。
- 提取规则：每个 profile 出 `env`、`metadata.description`，然后每层一行「层名 + 该层 `description`」，最后一行该 profile 涉及的全部 skill（各层 `referenceSkills` 去重汇总，输出成 `[[skill-name]]`）。
- 标题：`## [<env>](./profiles/<file>)`，环境名链到定义它的那份 profile 文件。
- 数据源：一个环境的 profile 就是定义它的那一份（preset 或 user），**两类不重名**；同一 `env` 出现两份即校验不过。制品两类都渲染——user 只是不进仓，不是不进制品。
- `Item.name` 与 `Item.value` 不进制品——登记值随机器变，留在 profile 里；层的 `type` 与 profile 的 `rules` 同样不进制品。
- 制品是**投影**不是副本：内容全部出自 profile，改了 profile 重跑即同步；`profiles.md` 本身不进仓。
- 确定性：同一输入必得同一输出，顺序不随运行变化；输出文件带「生成物」头注，禁止手改。
- `--check` 只校验产物与输入是否一致，不写文件；不一致时非零退出（可用于提交前检查）。

## 运行

```
python3 tools/extract-profiles.py            # 重新生成 profiles.md
python3 tools/extract-profiles.py --check    # 校验是否同步
```

改了 profile 就要重跑；`profiles.md` 不进仓，无需与来源同批提交。

## 依赖

标准库即可；有 PyYAML 时走完整解析，无则退回内置的最小解析器（本文件用到的子集：映射、两空格缩进、`key:` / `key: value`、`- ` 列表、`#` 注释）。
