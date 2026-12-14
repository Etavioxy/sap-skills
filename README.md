# sap-skills

English | [中文](README.zh.md)

[![skills.sh](https://img.shields.io/badge/skills.sh-sap--skills-8A2BE2)](https://www.skills.sh/skills/etavioxy/sap-skills)

Start A Project Skills — my project-stage conventions with fail-fast DDD multi-checks.

ideas → concepts → spec → experiments → structure & src → plan & acceptance

See [VISION.md](VISION.md) for the vision and the why behind this repo.

## Install

### One-line install

```bash
# Install
npx skills add Etavioxy/sap-skills

# Uninstall
npx skills remove sap-skills
```

### Manual install

Clone this repo, then use the script to install and manage all skills (Claude example):

```bash
# Install
./install.sh ~/.claude/skills/

# Uninstall
./install.sh ~/.claude/skills/ --uninstall
```

## External dependencies

`report-from-websearch` references the research skill from [mattpocock/skills](https://github.com/mattpocock/skills) when web research is needed. It is not distributed with this repo.

`auto-docs-driven-loop` drives `tdd` and `code-review`; neither is distributed with this repo.

## Skills

- [start-a-project-outline](skills/start-a-project-outline/SKILL.md) — SAP framework: know where a project is and what to do next
- [docs-review](skills/docs-review/SKILL.md) — review documentation for structural and contract inconsistencies
- [structure-design](skills/structure-design/SKILL.md) — directory layout and workspace coordination for multi-product / multi-language repos
- [plan-analysis-matrix](skills/plan-analysis-matrix/SKILL.md) — compare options, focus on core pain points, pick a path
- [report-from-websearch](skills/report-from-websearch/SKILL.md) — turn research material into an evidence-graded markdown report
- [goals-gate-approver](skills/goals-gate-approver/SKILL.md) — manage evolving user constraints with a gate process
- [elegant-code-analysis](skills/elegant-code-analysis/SKILL.md) — evaluate refactor options before changing code: blast radius, consistency, trade-offs
- [name-full-semantics](skills/name-full-semantics/SKILL.md) — symbol names state which task and which step they belong to
- [resource-declare](skills/resource-declare/SKILL.md) — declare the resources an experiment, requirement, or plan occupies: branches and paths per layer, no state
- [auto-docs-driven-loop](skills/auto-docs-driven-loop/SKILL.md) — implementation loop with plan as the single source of progress: TDD atomic commits, review until no hard findings, repeated e2e
- [insights-journey](skills/insights-journey/SKILL.md) — write a data path into a document set: real values, real formats, and where each hop lands
- [lisp-product-model](skills/lisp-product-model/SKILL.md) — maintain a Lisp model of UI, state, behavior, and intent as a middle layer between product design and front-end implementation

## License

[MIT](LICENSE)
