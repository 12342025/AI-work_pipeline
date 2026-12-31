# AI Work Pipeline

按任务选择 Skill，用于从参考图制作 3D 模型、从参考视频制作角色动作，以及在 Blender 和 Unity 中处理与验收资产。

## 按任务找 Skill

| 任务 | Skill 目录 |
| --- | --- |
| 从参考图生成 3D 模型 | [`image-to-model-workflow/`](image-to-model-workflow/) |
| 生成角色动作 | [`character-video-animation/`](character-video-animation/) |
| 制作 Unity 项目的角色、道具与场景 | [`unity-ai-asset-pipeline/`](unity-ai-asset-pipeline/) |
| 在 Blender 制作模块化道具 | [`blender-modular-props/`](blender-modular-props/) |
| 组织多 Agent 开发 | [`multi-agent-development/`](multi-agent-development/) |
| 连接并操作 Unity 编辑器 | [`unity-cli-bridge/`](unity-cli-bridge/) |
| 只执行 AI 模型生成阶段 | [`model-generation/`](image-to-model-workflow/skills/model-generation/) |

[安装说明](docs/installation.md) · [本机路径配置模板](config/user-paths.template.yaml) · [案例与验证](docs/showcase/README.md)

## 从参考图生成 3D 模型

[`image-to-model-workflow/`](image-to-model-workflow/) · [查看 SKILL.md](image-to-model-workflow/SKILL.md)

从参考接收到模型交付的总入口，按阶段调用建模、审核和 Unity 验收。

```mermaid
flowchart TD
  n0["用户需求"]
  n1["参考与资产分析"]
  n2["结构、预算和命名"]
  n3["模型制作"]
  n4["几何验证"]
  n5["视觉验证"]
  n6["使用场景验证"]
  n7["工程质量验证"]
  n8{"汇总问题并验收"}
  n9["补充参考"]
  n10["用户确认与资产沉淀"]
  n11["局部修正并复验"]
  n0 --> n1
  n1 --> n2
  n2 --> n3
  n3 --> n4
  n3 --> n5
  n3 --> n6
  n3 --> n7
  n4 --> n8
  n5 --> n8
  n6 --> n8
  n7 --> n8
  n8 -->|信息不足| n9
  n8 -->|通过| n10
  n8 -->|需修改| n11
  n9 --> n1
  n11 --> n3
```

**模型工作流 · 静态验收**

实测 20/20 个必需文件通过。演练记录了缺少视角时的补图请求、部件规格和 Unity 验收状态，生成器调用与导入均为 NOT_RUN。

[查看演练报告](validation/reports/simulated-workflow-test-2026-12-26.md)

<details>
<summary>查看建模调度器的 7 个子 Skill 和流程图</summary>

### 参考资料接收

[`image-to-model-workflow/skills/reference-intake/`](image-to-model-workflow/skills/reference-intake/) · [查看 SKILL.md](image-to-model-workflow/skills/reference-intake/SKILL.md)

```mermaid
flowchart TD
  n0["接收图片和用途"]
  n1{"关键视角与细节齐全"}
  n2["登记资料和视角"]
  n3["请求补齐参考"]
  n0 --> n1
  n1 -->|齐全| n2
  n1 -->|缺失| n3
```

演练输入只有正面图，补充项记录为侧面或斜侧面以及关键部件细节。

### 场景与风格分析

[`image-to-model-workflow/skills/scene-and-style-analysis/`](image-to-model-workflow/skills/scene-and-style-analysis/) · [查看 SKILL.md](image-to-model-workflow/skills/scene-and-style-analysis/SKILL.md)

```mermaid
flowchart TD
  n0["判断视角和使用场景"]
  n1["明确风格与比例"]
  n2["输出风格和环境约束"]
  n0 --> n1
  n1 --> n2
```

演练中的目标视角、比例和风格列为待确认项。

### 资产规格规划

[`image-to-model-workflow/skills/asset-specification/`](image-to-model-workflow/skills/asset-specification/) · [查看 SKILL.md](image-to-model-workflow/skills/asset-specification/SKILL.md)

```mermaid
flowchart TD
  n0["读取用途和参考"]
  n1["规划分件、尺寸和预算"]
  n2["记录材质、碰撞和接口"]
  n0 --> n1
  n1 --> n2
```

演练列出了可替换模块、接口以及待确认的尺寸、预算与碰撞。

### 资产命名与目录

[`image-to-model-workflow/skills/asset-naming/`](image-to-model-workflow/skills/asset-naming/) · [查看 SKILL.md](image-to-model-workflow/skills/asset-naming/SKILL.md)

```mermaid
flowchart TD
  n0["检查用户命名规则"]
  n1{"规则是否明确"}
  n2["产出名称与目录映射"]
  n3["给出建议并确认"]
  n0 --> n1
  n1 -->|明确| n2
  n1 -->|待确认| n3
```

命名约束和目录结构可在命名模板中填写，演练中列为待确认。

### AI 模型生成与处理

[`image-to-model-workflow/skills/model-generation/`](image-to-model-workflow/skills/model-generation/) · [查看 SKILL.md](image-to-model-workflow/skills/model-generation/SKILL.md)

```mermaid
flowchart TD
  n0["读取规格和工具能力"]
  n1{"是否获准实际生成"}
  n2["样本生成与模型处理"]
  n3["输出执行计划"]
  n0 --> n1
  n1 -->|获准| n2
  n1 -->|待确认| n3
```

演练的生成步骤为 dry-run，执行计划待工具和输入确认。

### 用户审核与参考迭代

[`image-to-model-workflow/skills/user-review-and-reference/`](image-to-model-workflow/skills/user-review-and-reference/) · [查看 SKILL.md](image-to-model-workflow/skills/user-review-and-reference/SKILL.md)

```mermaid
flowchart TD
  n0["提交可比预览"]
  n1{"用户反馈"}
  n2["确认后归档参考"]
  n3["记录反馈并复验"]
  n0 --> n1
  n1 -->|通过| n2
  n1 -->|需调整| n3
```

演练的审核清单包括轮廓、接口位置和模块边界。

### Unity 场景验收

[`image-to-model-workflow/skills/unity-scene-validation/`](image-to-model-workflow/skills/unity-scene-validation/) · [查看 SKILL.md](image-to-model-workflow/skills/unity-scene-validation/SKILL.md)

```mermaid
flowchart TD
  n0["确认模型与 Unity 环境"]
  n1{"具备执行条件"}
  n2["核对导入、材质和尺度"]
  n3["记录未运行或受阻"]
  n0 --> n1
  n1 -->|具备| n2
  n1 -->|缺项| n3
```

演练报告中 Unity 导入状态为 NOT_RUN。

</details>

## 生成角色动作

[`character-video-animation/`](character-video-animation/) · [查看 SKILL.md](character-video-animation/SKILL.md)

从用户提供的视频提取姿态，制作或修正角色动作并按需完成 Unity 回读。

```mermaid
flowchart TD
  n0["视频、目标骨架与工具路径"]
  n1["选段与姿态提取"]
  n2{"关键帧审核"}
  n3["修正选段或捕捉"]
  n4["生成预览或局部修正"]
  n5["重定向到目标骨架"]
  n6["多视角与误差复核"]
  n7["按需导出、Unity 回读"]
  n0 --> n1
  n1 --> n2
  n2 -->|需复查| n3
  n3 --> n1
  n2 -->|通过| n4
  n4 -->|交付任务| n5
  n4 -->|预览任务| n6
  n5 --> n7
  n7 --> n6
```

**角色动作 · Unity 双视角**

8.57 秒。正面和侧面显示站姿、蹲姿、卧姿和起跳之间的过渡；第 87 帧骨骼图来自另一项搬箱行走案例。

https://github.com/user-attachments/assets/7f0b9115-cc81-4602-8c06-3de2f54eac04

![搬箱行走骨骼预览的正、侧、背三视角](docs/showcase/carry-box-frame-087.jpg)

## 制作 Unity 项目的角色、道具与场景

[`unity-ai-asset-pipeline/`](unity-ai-asset-pipeline/) · [查看 SKILL.md](unity-ai-asset-pipeline/SKILL.md)

按资产类型选生成路线，先做样本，再处理网格与材质。

```mermaid
flowchart TD
  n0["确认用途与工具"]
  n1["制定资产方案"]
  n2{"方案与执行授权"}
  n3["交付计划或补充资料"]
  n4["生成单件样本"]
  n5["优化网格、UV 与材质"]
  n6["质量验收与 Unity 导入"]
  n7["按反馈局部修正"]
  n0 --> n1
  n1 --> n2
  n2 -->|待确认| n3
  n2 -->|获准执行| n4
  n4 --> n5
  n5 --> n6
  n6 -->|需修改| n7
  n7 --> n5
```

**Unity 角色资产 · 正背面材质验收**

同一角色导入后的正面与背面截图。验证日志记录了 5 个材质的贴图检查并输出 TEX PASS。截图展示资产导入与材质处理结果。

![Unity 角色正面材质](docs/showcase/character-material-front.png)

![Unity 角色背面材质](docs/showcase/character-material-back.png)

## 在 Blender 制作模块化道具

[`blender-modular-props/`](blender-modular-props/) · [查看 SKILL.md](blender-modular-props/SKILL.md)

制作可拆换的游戏道具，检查轮廓、插槽、穿插和材质。

```mermaid
flowchart TD
  n0["识别参考与可换模块"]
  n1["白模、模块和插槽"]
  n2{"轮廓与装配验收"}
  n3["局部修正"]
  n4["按需制作精模和 PBR"]
  n5["按需导出至 Unity"]
  n0 --> n1
  n1 --> n2
  n2 -->|需修改| n3
  n3 --> n1
  n2 -->|确认后| n4
  n4 --> n5
```

**Blender 模块化道具 · 成品与白模细节**

左图是 V4 成品材质渲染，右图是同版白模局部，可观察轮廓、分缝和接合。后续 V5 的独立审计记录了 8 个插槽和 33,176 个三角面。

![模块化游戏道具 V4 成品材质渲染](docs/showcase/modular-prop-assembly.png)

![同一道具 V4 白模接合细节](docs/showcase/modular-prop-detail.png)

## 组织多 Agent 开发

[`multi-agent-development/`](multi-agent-development/) · [查看 SKILL.md](multi-agent-development/SKILL.md)

按接口和文件所有权拆分任务，在 Git 集成后独立回归。

```mermaid
flowchart TD
  n0["定义目标与验收标准"]
  n1["划分接口与文件归属"]
  n2["隔离工作区并行执行"]
  n3["审阅差异并集成"]
  n4{"独立验证关键业务"}
  n5["交付结果"]
  n6["修正受影响模块"]
  n0 --> n1
  n1 --> n2
  n2 --> n3
  n3 --> n4
  n4 -->|通过| n5
  n4 -->|需修复| n6
  n6 --> n3
```

**多 Agent 开发 · 可复跑的业务回归**

已在独立副本运行回归：4 个入口 × 3 个时间点通过，并检查 R1–R4 状态与变异用例。演练的产物是职责划分、HTML 试验场和独立验证结果。

## 连接并操作 Unity 编辑器

[`unity-cli-bridge/`](unity-cli-bridge/) · [查看 SKILL.md](unity-cli-bridge/SKILL.md)

连接用户指定的 Unity 项目，查询场景并回读目标对象或组件。

```mermaid
flowchart TD
  n0["确认工程与运行中的编辑器"]
  n1{"发现并连接本机桥接"}
  n2["查询场景层级与组件"]
  n3["排查包安装与编辑器状态"]
  n4["执行指定场景操作"]
  n5["回读并验证结果"]
  n0 --> n1
  n1 -->|已连接| n2
  n1 -->|连接失败| n3
  n3 --> n1
  n2 -->|需要修改| n4
  n4 --> n5
```

**Unity CLI 桥接 · 连接检查**

本次只读发现检查返回 BRIDGE_CLIENT_ERROR，未取得目标编辑器的实时回读。成功的场景查询截图待补充。

[查看场景查询与回读命令](unity-cli-bridge/references/scene-commands.md)

## 案例与验证

[查看各 Skill 的产物与验收结果](docs/showcase/README.md)
