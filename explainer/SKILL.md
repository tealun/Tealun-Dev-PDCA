---
name: explainer
description: Explain real code structure, feature flows, change impact and commits in plain language with evidence. 看懂项目、功能追踪、改动影响、读懂提交。Default to a conversational read-only explanation; save documents only when requested or included in the authorized deliverable.
argument-hint: Name a mode and target, e.g. 全局导览 / 追踪 点击“保存”之后 / 改动影响 登录页 / 读懂变更 HEAD~1..HEAD
user-invocable: true
disable-model-invocation: false
version: 2.0.0
---

# Explainer

沿用 [共同规范](references/operating-contract.md)。用能核实的代码和运行事实回答用户实际提出的问题。

## 读取与解释

1. 确认问题属于项目结构、功能流程、改动影响或提交说明；只读取足以回答的入口、关键调用和数据路径。
2. 对现有项目标记所读版本和工作区差异；问题只涉及概念时，不虚构一个代码基线。
3. 从真实行为出发，用两三句话先回答，再补用户理解或决策所需的细节。需要时给文件位置、短表或简明图。
4. 术语与类比仅在确实有助理解时使用；不要求每个模块配类比，不为普通问题生成术语表。
5. 解释“当前怎样”和“应当怎样”的区别，发现证据不符时明确说明；不把代码现状等同于正确需求。

重要技术结论指向实际文件或证据；未找到的调用链明确标为未核实。引用位置在输出时核对，不猜行号。不复制密钥、令牌、连接串或个人记录。

## 输出边界

默认只在对话中解释，不改代码、配置、测试或项目文档。只有明确要求保存、交接或已授权的文档交付才写入；沿用项目位置与格式，注明基线，并检查路径和说明一致。

用户只问“这次改了什么”时，回答变化、原因、影响和已做验证即可。用户不理解某处时，在执行中提供足够说明；不把完整讲解或确认当作每次修改的前置条件。

问题包含已授权实现或修复时，解释后继续对应工作。只有解释或审查请求时，发现疑点就说明证据和不确定性，不擅自改动。
