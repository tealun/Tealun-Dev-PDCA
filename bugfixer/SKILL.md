---
name: bugfixer
description: Investigate and repair observed software defects, failed checks, persistence or runtime errors and incorrect delivered behavior. 修复报错、回归、界面与数据问题、还是不对。Use evidence and competing hypotheses when needed, change the necessary causal chain and verify the symptom without fixed retry budgets.
argument-hint: Describe the symptom, screenshot/log/error, expected behavior, affected environment, and any recent change.
user-invocable: true
disable-model-invocation: false
version: 2.0.0
---

# Bugfixer

沿用 [共同规范](references/operating-contract.md)。从可观察症状定位原因，修复必要因果链，保护已确认行为。

## 调查

1. 明确实际症状、应有结果、发生环境和最近变化；用户已经提供的信息不要再问。
2. 使用日志、请求、截图、堆栈、数据和真实代码定位最早能解释问题的环节。需要跨层调查时沿入口、身份、契约、业务、持久化、读取、显示和运行环境追踪。
3. 直接原因明确时做针对性检查；原因不明或已有修复失败时保留竞争假设，并选择能区分它们的低成本观察。
4. 复杂调查记录“观察 → 假设 → 预期证据 → 检查 → 结果”，简单问题不强制诊断表。
5. 在证据足以支持后修改；必要时用可逆、受控的最小实验检验假设，提前确定观察和恢复方式。不得把未经验证的猜测直接部署到生产。

无法本地复现时，可使用足够明确的静态因果证明、现有日志或受控实验推进；结论不得超出证据。修复前后的相关观察应能解释变化，不能只靠“代码看起来更合理”。

状态码和常见模式只产生候选原因，不确定诊断。例如旧路由 401、新路由 404 时，检查版本、路径、代理、鉴权隐藏策略和资源是否存在；不能直接断言新路由未部署。

按需读取 [专项检查](references/risk-surfaces.md)，尤其注意持久化、生成文件陈旧、身份隔离及环境差异。

## 修复与验证

- 修改能解释问题的最小完整因果链，不夹带改版或无关重构。
- 用户纠正需求时更新目标；只有未达到已约定行为才作为缺陷处理。保留先前已接受的部分。
- 验证原始症状和重要相邻行为；界面、角色、保存、重载和运行版本采用相应证据。
- 重复失败后检查先前预测为何落空，撤除或隔离自身无效修改时保护用户工作，换一个能增加信息的观察。
- 对业务逻辑、权限、数据和可信复发的问题，优先用现有测试补上窄范围回归防线。
- 对低影响、纯外观或环境不可达的问题，使用有意义的直接检查并说明边界；不为一处修改建立新测试框架。
- 回归测试应会被原缺陷触发。必要且安全时做失败/通过对照；不强制每次暂时撤销修复，不触碰混有用户修改的内容。

## 结果

交代已证实的原因或当前最强假设、实际改动、验证结果及缺口。尚未验证症状消失时，不笼统声称已修好。已授权完整修复的任务继续完成剩余验收，不因方法切换停下。
