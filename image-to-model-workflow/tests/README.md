# Workflow tests

运行：`python tests/validate_workflow.py --root <AI-work-pipeline>`。脚本只验证静态结构和明显的个人绝对路径，不执行 Blender、Unity 或 MCP。

| ID | 场景 | 预期 |
|---|---|---|
| T01 | 四个 Skill 的 SKILL.md 存在 | PASS |
| T02 | 七个子 Skill 的 SKILL.md 存在 | PASS |
| T03 | 核心模板和端到端流程存在 | PASS |
| T04 | 不含原作者用户目录/固定 Blender 路径 | PASS |
| T05 | 配置模板存在 | PASS |
| T06 | Codex 识别四个 Skill | 需目标机人工验证 |
| T07 | Blender 单资产处理 | 需目标机人工验证 |
| T08 | Character 捕捉/动作预览 | 需目标机人工验证 |
| T09 | Unity 导入验收 | 需目标机人工验证 |
