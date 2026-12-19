# 项目协作指令片段

将需要的约定写进项目 AGENTS.md 或对应工具的项目指令。把业务规则、验证命令和发布授权留在项目中；不要复制整套技能正文。

## 中文

```markdown
本项目采用 Tealun Dev PDCA。按任务读取其共同工作规范与必要方法：规划、实施、修复、审计、经验沉淀或代码讲解。

- 行动请求在既有授权内持续完成；普通步骤不重复确认，重大取舍、新授权或破坏性风险才询问。
- 首次写入前核对项目与工作区，保护已有修改和已确认业务行为；不擅加功能或无关重构。
- 先明确可观察的验收结果，再选择适当检查；区分构建、功能、视觉、原生运行、部署和线上验证。
- 只要求规划、解释或审计时保持只读；未要求保存就不创建报告或讲解文档。
- 任务完成与经验记录分开判断；只沉淀重要、可信且值得维护的防线。
- 提交、推送、部署和生产迁移按本项目明确授权执行。共享规则不可用时说明缺口，不伪称已读取。
```

## English

```markdown
Use Tealun Dev PDCA's shared operating contract and only the methods needed for the goal.
Reuse valid authority for necessary implementation steps; ask about material tradeoffs, new authority or destructive risk.
Confirm the target, preserve existing work and accepted behavior, and verify observable acceptance conditions.
Separate build, behavior, visual/native runtime, deployment and live verification.
Keep planning-only, explanation-only and audit-only requests read-only; save documents only when requested.
Record only worthwhile, verified lessons. Task acceptance does not require a new ledger entry.
Apply this project's explicit commit, push, deployment and production-data authority.
```

## 固定版本副本

技能在云端或其他执行环境不可用时，可将已验证版本的完整技能目录作为项目固定副本，记录来源、版本、提交标识和 MIT 许可证。通过正常文件审查与项目提交管理更新，不在运行中自动替换或执行下载内容。

六个独立技能各自包含完整 shared references；套件则通过单一 dev-pdca 入口按需加载。一个工具中选择一种安装方式，避免同版本的多个触发入口重复叠加。
