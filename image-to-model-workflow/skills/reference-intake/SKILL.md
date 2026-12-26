---
name: reference-intake
description: 参考资料接收，作为 image-to-model-workflow 的阶段模块按需调用。
---

# 参考资料接收

接收用户图片、视频、现有模型和约束。检查文件可读性、视角覆盖、分辨率、遮挡、来源授权及目标用途。缺少关键视角时暂停并提出明确补充请求；不得把 AI 补图当作真实参考。输出 reference-metadata.yaml 和待确认项。

## 输出与验收
输出文件、工具版本、输入来源、参数、状态和风险必须记录到当前任务目录。测试状态只允许 `PASS`、`FAIL`、`BLOCKED`、`NOT_RUN`。未实际执行不得标记 PASS。
