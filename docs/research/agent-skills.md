# Agent Skill 的使用与配置

[返回索引](README.md)

## 1. SKILL.md 的基本格式

Skill 文件顶部是 YAML 格式的头信息，包含当前 Skill 的名称和描述。根据所使用平台的能力，还可以增加元数据、工具依赖项及允许使用的工具类型。

![Skill 的 YAML 头信息示意](images/skill-yaml-frontmatter.png)

头信息下方是 Markdown 格式的正文，说明不同模块需要执行的操作。

下面是原笔记收录的元数据参数示意图：

![Skill 的元数据参数示意](images/skill-yaml-metadata.png)

> **待验证：** 不同 Agent 平台对 frontmatter 字段、允许工具和额外元数据的支持方式可能不同。实际创建 Skill 时应以目标平台的规范为准，不能直接假定截图中的字段均可用。

## 2. Skill 目录结构

```text
skill-name/
├── SKILL.md
├── scripts/
├── references/
└── assets/
```

### 2.1 SKILL.md：主体流程与行为约束

用于说明 Skill 的用途、执行步骤，以及何时需要调用脚本、读取参考资料或使用静态资源。

重点是告诉 Agent **怎样执行任务**，而不是把所有领域知识都集中写入主体文件。

### 2.2 scripts/：可复用执行脚本

用于存放可执行代码，帮助 Agent 完成固定、容易出错或不值得每次重新编写的操作。

Unity 项目中的典型例子：

1. 将策划填写的 Excel 转换为 JSON 或二进制文件。
2. 根据 Excel 配置表自动生成 C# 数据结构类。
3. 将多语言 Excel 导出为适配各语言的 JSON 或二进制文件。
4. 扫描 Unity 预制体，查找缺失的 ScriptableObject（原笔记简称 Missing Scriptable）或空引用。

Agent 虽然可以临时编写代码来完成这些任务，但对于重复性高、操作链固定且容易出错的任务，可以提前编写 Python 等脚本，做好封装。之后遇到相关任务时，Agent 直接调用脚本即可。

**核心思想：** scripts/ 中放置的是 Agent 可以自行完成，但不一定做得稳定、准确，或者不值得每次重新实现的操作。

### 2.3 references/：按需加载的参考文档

用于详细说明 API、字段、领域知识和决策规则。应在 SKILL.md 中明确哪些情况下需要读取对应的文档。

原笔记中的参考目录示例：

```text
references/
├── REFERENCE.md       # 详细 API / 字段说明
├── forms.md           # 表单模板规则
├── finance.md         # 领域知识
└── decision-table.md  # 决策表
```

### 2.4 assets/：静态资源与模板

用于存放被输出或被引用的资源，例如：

1. Unity MonoBehaviour 脚本模板（含 region 和注释规范）。
2. 策划配置表模板（含表头规范及示例行）。
3. 枚举类生成模板。
4. Unity Layer 或 Tag 定义的 JSON 文件。
5. 单例模式代码片段。
6. 异步加载模板。

## 3. 职责总结

| 文件或目录 | 主要职责 |
| --- | --- |
| SKILL.md | 任务流程、行为约束、资源调用时机 |
| scripts/ | 稳定、可复用的确定性操作 |
| references/ | 按需加载的详细知识、规范、决策依据 |
| assets/ | 被引用或直接用于输出的静态资源、模板 |

后续构建图片转模型的工作流时，可将图片校验、视角选择、模型验收等过程放入主体流程；将不同模型所需视图、光照标准以及具体的建模参数作为参考规范分开维护。
