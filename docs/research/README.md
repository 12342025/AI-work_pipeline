# AI 工作流技术调研笔记

> 来源：语雀导出的《AI工作流 (1).md》，整理日期：2026-12-24。
> 本目录用于记录技术调研、方案和提示词案例，不是已经实现或验证的 Skill 工作流。

## 阅读顺序

1. [Agent Skill 的使用与配置](agent-skills.md)：文件结构、职责划分、脚本和资产示例。
2. [人物模型构建流程](character-modeling.md)：整体建模、分块精细建模、拓扑、UV、纹理和验收。
3. [场景建模流程](scene-modeling.md)：关卡预设、HTML 快速原型、资产清单、批量制作和验收。
4. [人物视图生成与拆分提示词](prompts/character-reference-views.md)。
5. [Tripo 批量建模与角色组装提示词](prompts/tripo-character-modeling.md)。

## 文件结构

```text
docs/research/
├── README.md
├── agent-skills.md
├── character-modeling.md
├── scene-modeling.md
├── prompts/
│   ├── character-reference-views.md
│   └── tripo-character-modeling.md
└── images/
    ├── skill-yaml-frontmatter.png
    └── skill-yaml-metadata.png
```

## 整理原则

- 保留原笔记的技术方案、案例、参数及其局限，不将案例参数改写为普遍规则。
- 调整标题层级、列表缩进和 Markdown 语法；图片落地为相对路径。
- 对原文中的技术能力、版本与适用条件等不确定信息，以“待验证”标记，不把它们当作已验证事实。
- 区分调研笔记与真正的 Skill：本文档可作为后续编写 SKILL.md、references/ 等文件的知识来源，但不直接规定 Agent 的运行行为。
