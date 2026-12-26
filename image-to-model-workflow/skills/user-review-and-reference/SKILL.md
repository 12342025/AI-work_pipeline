---
name: user-review-and-reference
description: 用户审核与参考迭代，作为 image-to-model-workflow 的阶段模块按需调用。
---

# 用户审核与参考迭代

每阶段提供版本、预览、差异、已知风险和明确决策点。只在用户明确接受并同意保存时将成果登记为 Reference；反馈映射到具体部件，生成新版本，不覆盖已通过资产。

## 输出与验收
输出文件、工具版本、输入来源、参数、状态和风险必须记录到当前任务目录。测试状态只允许 `PASS`、`FAIL`、`BLOCKED`、`NOT_RUN`。未实际执行不得标记 PASS。
