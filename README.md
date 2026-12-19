# Tealun Dev PDCA

中文 | [English](https://github.com/tealun/tealun-dev-pdca/blob/main/README.en.md)

以明确目标和可验证成果组织 AI 辅助开发，按任务风险选择必要流程。

Tealun Dev PDCA 保留六种方法：规划、实现、修复、审计、经验沉淀和代码讲解。共同工作规范统一授权、范围保护、验收和交付；普通改动直接实施并检查，高风险路径增加针对性审查。无需每次完整运行所有阶段，也不以文档数量证明质量。

## 六种方法

| 方法 | 用途 |
|---|---|
| planner | 明确需求、架构、重大取舍及可交付切片 |
| tasker | 完成授权范围内的修改和必要验证 |
| bugfixer | 从症状和证据追查原因，修复必要因果链 |
| auditor | 只读检查实际风险，报告已证实问题和覆盖缺口 |
| evolver | 将重要且可信的经验转成成本相称的防线 |
| explainer | 根据真实代码解释行为与影响，默认只在对话中回答 |

## 2.0 的协作规则

- 已有明确授权覆盖必要普通步骤，不重复请求确认；重大取舍、新授权和破坏性风险仍须决定。
- 核对目标项目，保护用户修改、数据和已确认业务行为，不夹带功能膨胀。
- 使用直接相关证据验收，区分构建、业务、视觉、原生运行和线上结果。
- 只读请求保持只读；任务完成与是否新增经验记录分别判断。
- 不设置固定状态切换上限，不强制台账、讲解文档、置信度模板或收尾问句。

## 安装与更新

Claude Code 使用已有插件市场：

```text
/plugin marketplace add tealun/tealun-plugins
/plugin install dev-pdca@tealun
```

更新已发布插件使用 `/plugin marketplace update tealun`。其他方式见 [QUICKSTART.md](https://github.com/tealun/tealun-dev-pdca/blob/main/QUICKSTART.md)：从 [Release](https://github.com/tealun/tealun-dev-pdca/releases/latest) 获取适合平台的插件或单技能包，不把源码主分支更新视为已发布版本。单独复制技能时连同其 references 文件夹一起复制。

本源码已升级到 2.0.0；只有发布 tag 并完成 Release 流程后，公开下载和 plugin 分支才会更新。

## 项目配置与维护

参阅 [项目指令片段](https://github.com/tealun/tealun-dev-pdca/blob/main/docs/agent-instructions-snippet.md)。按具体项目记录业务边界、验证命令、提交和部署授权，不把其他项目的约定带入。

共同规范与专项检查的 canonical 来源在 `suite/dev-pdca/references/`。六个独立技能的副本由 `scripts/sync_shared.py` 确定性生成；校验会拒绝副本漂移、遗漏文件和越界相对引用。历史规划、发布和经验记录保留供追溯，不作为新版本的额外运行门槛。

Maintenance uses Python standard-library build and regression checks. Run the shared-reference check, suite check, plugin check and script tests before saving a change. Release packaging keeps its existing metadata, depth, single-entry and archive-integrity requirements. Publishing remains a separate authorized operation; this source update alone does not publish a marketplace release.

详见 [CONTRIBUTING.md](https://github.com/tealun/tealun-dev-pdca/blob/main/CONTRIBUTING.md)、[SECURITY.md](https://github.com/tealun/tealun-dev-pdca/blob/main/SECURITY.md)、[PRIVACY.md](https://github.com/tealun/tealun-dev-pdca/blob/main/PRIVACY.md) 和 [CHANGELOG.md](https://github.com/tealun/tealun-dev-pdca/blob/main/CHANGELOG.md)。本项目采用 [MIT](LICENSE) 许可证，作者 Tealun。
