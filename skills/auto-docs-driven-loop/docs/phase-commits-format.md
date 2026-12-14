# 阶段 commits 格式

一阶段一文件：`plans/<主题>-phases/<DD-phase-slug>-commits.md`。阶段开始时创建，只含标题；执行期由主 agent 追加。

## 位置与命名

目录跟主题同名 + `-phases`（`DD` 为两位数字序号，`phase-slug` 为阶段名的连字符小写写法）。与同阶段的 `-findings.md` 共用同一个 `<DD-phase-slug>`。

## 结构

| 节 | 写什么 |
|---|---|
| commits | 已落的提交，一条一行 |
| fixedPoint | 本阶段收尾的 HEAD；无代码提交时取上一阶段的点 |

## 怎么写

```markdown
# 阶段 <N> <阶段名>

## commits

- `<sha>` <该提交做了什么>
- `<sha>` <该提交做了什么>

## fixedPoint

`<sha>`
```

- `commits` 只回填已提交的记录，不预排。
- `fixedPoint` 是下一阶段 `DIFF` 的起点。
