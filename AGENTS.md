# Tealun Dev PDCA 仓库的 Agent 指令

源码位于根目录的 planner、tasker、bugfixer、auditor、evolver、explainer；单技能套件入口在 `suite/dev-pdca/`。

## 工作方式

先读取 `suite/dev-pdca/references/operating-contract.md`，再读取当前任务需要的方法。按目标、已有授权和实际风险选择深度；小改动不先写一套规划文件，不要求每次展示六个阶段或声明技能可用性。

保留用户工作、真实证据、只读边界与业务不变量。已有实施授权覆盖必要的普通步骤，不重复确认；提交、推送、生产与外部操作仍核对具体授权。只读审计发现问题不自动修复，解释默认在对话中完成。

任务验收、防线验证和经验沉淀分别判断；仅在重要教训有证据且保存已获授权时记录。历史 evolution-ledger 和 compliance-log 保留为历史材料，不强制每个周期追加，也不把历史 Gate 重新作为当前执行门槛。

共享规则唯一来源为 `suite/dev-pdca/references/`。改动后运行 `python3 scripts/sync_shared.py` 生成六个独立技能的同名引用；不得直接维护不同的副本。验证 `python3 scripts/sync_shared.py --check`、套件/插件检查和脚本测试，防止路径漏打包或规则分叉。

只读样本项目不得写入；临时输出放会话 scratchpad。规则不确定时给具体证据和缺口，不按固定状态次数停止仍能有效推进的工作。

## 本仓库的硬规则


- **发布到外部平台之前，先查清它的全部规则。** 字段、长度、数量、目录结构等要求逐条登记到对照表（WorkBuddy 见 `docs/workbuddy-rules.md`），每条要么写进 `scripts/build_suite.py` 的本地校验，要么写明不校验的原因；本地通过后再上传。不要用平台的报错来逐条试规则，也不要只挑带数字的规则做校验。
- **改了任何技能目录或 `suite/dev-pdca/SKILL.md`，** 运行 `python3 scripts/build_suite.py --check`，确认套件包能通过校验并正常打出。`dev-pdca.zip` 不提交进仓库：仓库根目录就是插件文件夹，里面放 zip 会让插件目录转人工审核。这个包由 `release.yml` 构建并附到 Release 上。
- **改了技能的行为或触发描述，** 同步更新该技能的 `version` 和 `CHANGELOG.md`。
- **改了任何技能目录，** 同时升 `.claude-plugin/plugin.json` 的 `version`，并在 `CHANGELOG.md` 加一节 `## tealun-dev-pdca <版本>`。升法：任一技能升 major 或删掉技能，插件升 major；新增技能或任一技能升 minor，插件升 minor；其余改动（技能只升 patch，或只改了文档、清单）插件升 patch。插件市场清单在 `tealun/tealun-plugins`，本仓库不放 `marketplace.json`。CI 用 `build_plugin.py --check --since <上一个 tag>` 拦截没升版本的改动。
- **发布只靠推送 `v<版本>` tag，** 由 `.github/workflows/release.yml` 构建并创建 Release。不手动上传 Release 附件，不把 `.plugin` 或插件 zip 提交进仓库。
- **`plugin` 分支只由 `.github/workflows/plugin-branch.yml` 写入，** 插件目录跟踪这个分支。它只在两种情况下运行：一是作为 `release.yml` 里 `needs: release` 的作业，Release 成功后才写入；二是手动补写一个已有 Release 的 tag。它只包含打包好的插件，不要手动往里提交，也不要把开发文件放进去。
- **提交 Claude 插件目录之前，** 先把目录规则登记进 `docs/claude-directory-rules.md`。每条要么写进 `build_plugin.py --check`，要么写明不校验的原因。
- **本仓库是公开的。** 文件和提交信息里不写内部决策、会话编号、私有仓库名和商业安排；遵守率记录只写周期名称，不写会话编号。提交信息末尾只写 `Co-Authored-By`，不写 `Claude-Session` 行；PR 描述也不写会话链接（2026-11-05 起，已有提交不改写）。
- **新增技能或大改技能的工作流之后、发布之前，** 派一个只拿到该技能 `SKILL.md` 路径的全新 agent，在真实项目上按技能执行一次，要求它列出指令不清、矛盾或缺失之处；核验它的产出后按反馈迭代。用作样本的项目一律只读：规划里写明，产出写到会话 scratchpad，不写进样本仓库。
