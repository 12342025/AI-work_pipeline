# Skill 产物与验证记录

[返回首页](../../README.md)

## 从参考图生成 3D 模型

[打开 Skill 目录](../../image-to-model-workflow/)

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

[查看演练报告](../../validation/reports/simulated-workflow-test-2026-12-26.md)

## 生成角色动作

[打开 Skill 目录](../../character-video-animation/)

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

![搬箱行走骨骼预览的正、侧、背三视角](carry-box-frame-087.jpg)

## 制作 Unity 项目的角色、道具与场景

[打开 Skill 目录](../../unity-ai-asset-pipeline/)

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

![Unity 角色正面材质](character-material-front.png)

![Unity 角色背面材质](character-material-back.png)

## 在 Blender 制作模块化道具

[打开 Skill 目录](../../blender-modular-props/)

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

![模块化游戏道具 V4 成品材质渲染](modular-prop-assembly.png)

![同一道具 V4 白模接合细节](modular-prop-detail.png)

## 组织多 Agent 开发

[打开 Skill 目录](../../multi-agent-development/)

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

[打开 Skill 目录](../../unity-cli-bridge/)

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

[查看场景查询与回读命令](../../unity-cli-bridge/references/scene-commands.md)

<details>
<summary>附录 · Unity 拾箱与持箱行走</summary>

https://github.com/user-attachments/assets/4da7c14e-d13a-42b6-ab96-bed8701f0555

历史样例。142 个采样，拾箱分层检查的下肢矩阵差值为 0。

</details>
