# Risk-adaptive PDCA

## Goal and scope

Replace repeated confirmation, fixed transition budgets and mandatory document/ledger ceremonies with one operating contract. Keep six independently usable methods, observable acceptance, workspace protection, high-risk engineering checks and evidence-calibrated delivery.

This cycle updates the main source and the installed single-entry skill. It does not create a release tag, publish marketplace packages or change other projects.

## Decisions

- Keep the six source skill directories and suite entry; preserve their supported package formats and platform metadata.
- Author the operating contract and risk checklist under `suite/dev-pdca/references/`. Generate identical references for each independent skill and check for drift; do not maintain divergent policy copies.
- Rewrite source-relative entry links during suite packaging. Validate reachable runtime references after flattening and in independent plugin skills.
- Update active project instructions and installation guidance so old gates cannot override the new behavior. Preserve historical audit and release records as historical evidence.
- Make this a major behavior change. Bump every affected skill major version and plugin version, recording the change in CHANGELOG.
- Keep user-visible completion, independent audit scope and read-only boundaries separate from internal workflow stages.

## Acceptance

1. Every source skill is self-contained; the suite contains one SKILL.md and all reachable support files within permitted depth.
2. Suite/plugin checks, script regression tests and shared-reference drift checks pass; intentionally missing or escaping references are rejected.
3. A fresh agent follows the installed skill on a read-only real-project audit; the sample project remains unchanged.
4. The installed skill passes the personal-skill validator, is saved successfully, and matches the audited suite behavior.
5. The main branch points to the verified change, with remote file identities checked. No release tag or plugin branch is changed.

## Prior evidence

Existing planning and evolution records establish platform field constraints, single-skill upload depth, release-only plugin distribution and evidence requirements. Those constraints remain. Existing per-cycle confirmation, forced ledger and automatic explainer-document requirements are superseded by the new operating contract; historical rows are not rewritten.

## Verification record

- `python3 scripts/sync_shared.py --check`: six standalone shared references match canonical sources byte for byte.
+- `python3 scripts/build_suite.py --check`: version 2.0.0, six methods, 23 shipped files, one skill entry, valid relative references and permitted depth.
+- `python3 scripts/build_plugin.py --check --tag v2.0.0`: source metadata and plugin references pass; no tag is created by this check.
+- `python3 scripts/check_ledger.py` and `python3 -m unittest discover -s tests`: checks pass, 46 script tests including missing shared rules, drift and escaped references.
+- YAML readback: seven source skill frontmatters and six UI metadata files parse successfully.
+- A fresh read-only auditor used the new skill on this repository, verified both in-memory package forms and found no blocking rule or runtime-reference issue. Its low-priority packaged README link finding was fixed by pointing repository-only documents at absolute source URLs.
+- Limits: no external upload/review, Claude native CLI validation or exhaustive real-task run of all six methods. Historical-tag comparison is unavailable in this verified source snapshot; all changed method majors and plugin major are explicitly increased from the baseline.
+- Remote main and installed-skill save verification are performed at delivery; do not treat source tests as proof those operations have completed.
