---
name: asset-specification
description: 资产规格规划，作为 image-to-model-workflow 的阶段模块按需调用。
---

# 资产规格规划

将需求拆为资产清单和模块清单，记录用途、尺寸、单位、面数预算、贴图分辨率、材质槽、UV、骨骼/动画、LOD、碰撞体和依赖。明确整体生成、模块化、程序化或复用路线及预算。

## 输出与验收
输出文件、工具版本、输入来源、参数、状态和风险必须记录到当前任务目录。测试状态只允许 `PASS`、`FAIL`、`BLOCKED`、`NOT_RUN`。未实际执行不得标记 PASS。
