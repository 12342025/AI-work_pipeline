# image-to-model-workflow

## 目标
将参考图片/视频转化为可在 Unity 项目中使用的游戏资产。该目录是总调度 Skill；三个原有 Skill 保持独立安装与调用。

## 主要流程
参考接收 → 场景/风格分析 → 资产规格 → 命名规划 → 模型生成与处理 → 用户审核/Reference → Unity 验收。

## 目录说明
- `SKILL.md`：总调度规则。
- `skills/`：七个阶段子 Skill。
- `references/`：按资产类别维护经用户确认的参考。
- `schemas/`：YAML 元数据模板。
- `templates/`：用户输入、反馈和验收报告模板。
- `workflows/`：端到端流程。
- `tests/`：静态检查与人工验收用例。

## 安装
把本目录复制到用户 Codex skills 目录；并分别安装 `unity-ai-asset-pipeline`、`blender-modular-props`、`character-video-animation`。不要将个人路径写进 Skill。项目路径配置见根目录 `config/user-paths.template.yaml`。

## 验证
运行 `python tests/validate_workflow.py --root <AI-work-pipeline路径>`。该脚本只做静态检查，不会证明 Blender、Tripo MCP 或 Unity 已实际运行。完整验证层级见 `tests/README.md`。
