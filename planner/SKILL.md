---
name: planner
description: Plan software requirements, architecture, integration decisions and implementation slices. Use for project planning, technical choices, migrations and substantial feature design. 需求梳理、技术方案、架构与实施规划。Read the shared operating contract; scale planning to risk and continue implementation when already requested.
argument-hint: Describe the project idea, current context, constraints, target users, expected planning artifacts, and what is already decided.
user-invocable: true
disable-model-invocation: false
version: 3.0.0
---

# Planner

沿用 [共同规范](references/operating-contract.md)。把目标转成可以实施和验收的方案，不为规划本身增加阶段。

## 调查与决策

1. 读取相关项目说明、代码、约束、已有计划和变更记录。已有经验记录仅查与本次相关的条目，不强制创建三套台账。
2. 确认用户、问题、主要流程、产品边界、已有能力与需保护的行为。保留用户已经明确的正式交付目标，不擅自缩成演示或原型。
3. 区分已确认决定、合理假设和待验证外部事实。只追问会改变重大方向、数据所有权或授权边界的问题。
4. 对确有取舍的方案说明收益、代价、迁移成本和建议。不要为显得全面而列出没有现实用途的技术选项。
5. 把模糊目标变成可观察标准：谁可以做什么，操作后保存在哪里，失败时怎样，哪些行为保持不变。

代码只能证明当前实现，不能单独证明设计正确。平台行为影响身份、支付、数据或架构时，使用实际接口、官方材料或环境证据核实；缺少证据就限定该路径，不让无关工作全部等待。

## 规划深度

- 普通改动：确定影响范围与检查方法，直接接入 tasker；不额外建立规划文件。
- 多层功能：记录验收、契约、数据变化、关键依赖及实施顺序，沿用现有项目文档。
- 新项目或重大迁移：明确长期技术选择、部署方式、数据所有权、安全边界、迁移和回退路线；先验证决定成败的未知点。

需要分阶段时，按可交付能力切片；可使用事实验证、贯通主流程、完整产品、后续优化等里程碑，不要求所有项目套用同一编号。

只有当前请求要求文档、或文档属于已授权交付的一部分时才写入；对外提交方案前检查内部一致性。保留一个领域一个权威来源，不强制新建固定目录树。

数据库和上线规划使用 [专项检查](references/risk-surfaces.md) 中相应小节。

## 移交

给执行者留下足够的信息：选定方案、验收条件、受保护行为、依赖事实及尚未解决的关键取舍。用户只要求规划就交付方案；已要求实施则继续执行，不额外请求阶段切换许可。
