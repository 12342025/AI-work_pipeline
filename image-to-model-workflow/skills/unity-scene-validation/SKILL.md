---
name: unity-scene-validation
description: Unity 场景验收，作为 image-to-model-workflow 的阶段模块按需调用。
---

# Unity 场景验收

确认 Unity 工程根目录具有 Assets、Packages/manifest.json、ProjectSettings/ProjectVersion.txt。导入后验证比例、朝向、网格、法线、材质、贴图通道、骨骼、Avatar、动画、Prefab 和场景表现。不能实际运行的项目标记 NOT_RUN。

## 输出与验收
输出文件、工具版本、输入来源、参数、状态和风险必须记录到当前任务目录。测试状态只允许 `PASS`、`FAIL`、`BLOCKED`、`NOT_RUN`。未实际执行不得标记 PASS。
