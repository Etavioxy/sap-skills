# AGENTS.md — resource-declare 编写约束

Notes 域：不被 `SKILL.md` 链接，不提供给调用本 skill 的 agent；约束的是**编辑本 skill 的 agent**。

## Skill 与 Notes 的边界

| 文件 | 域 | 说明 |
|---|---|---|
| `SKILL.md`、`profiles/` | Skill | 被调用 agent 读取 |
| `spec.md`、`AGENTS.md`、`tools/` | Notes | 编辑用；`tools/` 是生成器，不是给调用 agent 的工具 |
| `profiles.md` | 生成物 | 本地重跑即得，`.gitignore` 排除，不进仓 |
| `profiles/*.user.profile` | 本机数据 | `.gitignore` 排除，不进任何仓 |

`SKILL.md` 里那份形态模板必须自足：`profiles.md` 不进仓，只在跑过生成器的机器上存在，它只给「有哪些环境 + 各一句话描述」这个指针。

## Python 怎么跑

本机（Windows）：

```
python tools/extract-profiles.py            # 生成 profiles.md（本地）
python tools/extract-profiles.py --check    # 校验产物与来源是否一致
```

- **`python`（无 3）** 是本机可用的那个（`C:\Python312\python.exe`）；`python3` 指向 WindowsApps 的占位程序，别用。
- 只有标准库也能跑：有 PyYAML 时用它，没有则退回内置子集解析器；`--check` 的结尾会打印实际用的后端。

## 改 profile 的规矩

1. 只改 `profiles/*.preset.profile`，**不手改 `profiles.md`**——它是生成物，头注已写明。
2. 改完跑生成器（`--check` 校验是否同步），本地核对。
3. **`profiles.md` 不进仓**：进仓的只有 `profiles/` 下的 profile 本身。
4. 值只登记分支名与路径；不写 commit、push、checkout、进程、锁。
5. `.user.profile` 永不进仓：它是本机专用 profile，不是共享默认。
