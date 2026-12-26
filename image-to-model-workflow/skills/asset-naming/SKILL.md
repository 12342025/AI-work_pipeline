---
name: asset-naming
description: 资产命名与目录，作为 image-to-model-workflow 的阶段模块按需调用。
---

# 资产命名与目录

根据用户命名配置生成稳定名称、版本号和目录；模型、材质、贴图、动画、Prefab 使用可追踪关联。禁止覆盖旧版本；个人路径从 config/user-paths.yaml 读取。

## 输出与验收
输出文件、工具版本、输入来源、参数、状态和风险必须记录到当前任务目录。测试状态只允许 `PASS`、`FAIL`、`BLOCKED`、`NOT_RUN`。未实际执行不得标记 PASS。
