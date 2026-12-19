# Tealun Dev PDCA

[中文](https://github.com/tealun/tealun-dev-pdca/blob/main/README.md) | English

Organize AI-assisted software work around clear goals, bounded authority and observable acceptance. Choose the workflow depth from the task's actual risk.

Six methods remain available: planner for requirements and architecture; tasker for implementation; bugfixer for evidence-led diagnosis; auditor for read-only review; evolver for worthwhile durable guards; and explainer for plain-language code explanations. One shared contract defines authority, scope protection, verification and delivery. Routine changes do not require all six stages.

## Version 2.0

- Reuse valid authority for necessary ordinary steps; ask about material tradeoffs, new authority and destructive risk.
- Verify the target and preserve existing work, data and accepted behavior.
- Verify observable outcomes; distinguish build, behavior, visual/native runtime, deployment and live checks.
- Keep audit-only and explanation-only requests read-only. Save documents only when requested or included in an authorized deliverable.
- Separate task completion, guard effectiveness and institutional learning. Do not require new ledgers or global rules for every delivery.
- Remove fixed transition budgets, mandatory closing questions and repetitive workflow reports.

## Installation

For Claude Code, use the existing marketplace:

```text
/plugin marketplace add tealun/tealun-plugins
/plugin install dev-pdca@tealun
```

See [QUICKSTART.md](https://github.com/tealun/tealun-dev-pdca/blob/main/QUICKSTART.md) for other supported package formats. Public downloads come from [Releases](https://github.com/tealun/tealun-dev-pdca/releases/latest). Source changes on main do not update those downloads or the plugin branch until the release-tag workflow completes. Copy a standalone skill together with its references directory.

## Project integration

Use the [project instruction snippet](https://github.com/tealun/tealun-dev-pdca/blob/main/docs/agent-instructions-snippet.md) and add the project's business invariants, checks and publication authority. Do not copy the entire workflow into every project.

The canonical contract and risk checklist live in `suite/dev-pdca/references/`. `scripts/sync_shared.py` generates identical references for the six independently usable skills. Validation rejects drift, missing files and relative references escaping the runtime package. Historical plans and records remain historical evidence rather than additional version-2 gates.

Run the shared-reference check, suite check, plugin check and script regression tests when changing the skill. Existing platform metadata, archive layout, release-only distribution and privacy requirements remain in force.

See [CONTRIBUTING.md](https://github.com/tealun/tealun-dev-pdca/blob/main/CONTRIBUTING.md), [SECURITY.md](https://github.com/tealun/tealun-dev-pdca/blob/main/SECURITY.md), [PRIVACY.md](https://github.com/tealun/tealun-dev-pdca/blob/main/PRIVACY.md) and [CHANGELOG.md](https://github.com/tealun/tealun-dev-pdca/blob/main/CHANGELOG.md). Licensed under [MIT](LICENSE), by Tealun.
