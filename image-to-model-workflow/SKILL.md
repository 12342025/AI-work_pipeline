---
name: image-to-model-workflow
description: Orchestrate an end-to-end image-to-3D game asset workflow: reference intake, scene/style analysis, asset specification, naming, model generation, user review, and Unity validation. Use for game asset creation from images and videos.
---

# Image-to-Model Workflow

默认中文沟通。先读取项目 `AGENTS.md`（如存在）和 `config/user-paths.yaml`。若配置不存在，先使用模板并询问用户项目根目录、正式资产目录、临时目录和工具路径。不得写死个人绝对路径。

## 调度规则
1. `reference-intake`：检查输入素材、视角和授权。信息不足时暂停。
2. `scene-and-style-analysis`：确认风格、场景、光照和用途。
3. `asset-specification`：生成资产清单、模块划分和规格。
4. `asset-naming`：确定命名、版本和目录。
5. `model-generation`：根据规格调用 `unity-ai-asset-pipeline`；模块化道具调用 `blender-modular-props`；人物动作/视频参考调用 `character-video-animation`。
6. `user-review-and-reference`：展示结果，收集反馈；保存 Reference 必须获得用户明确同意。
7. `unity-scene-validation`：在用户批准后导入 Unity 并执行验收。

## 安全与成本约束
- 先 dry-run，列明工具、输入、预期输出和预算；外部上传、付费生成、批量任务、覆盖和删除均需用户批准。
- 只调用已发现且参数已核实的 MCP/本地工具。工具不可用则 BLOCKED，并提供人工步骤。
- 保留源文件和通过版本；每轮输出到新的版本目录。
- 区分自动检测、人工目检、推测和未验证。

## 状态标准
`PASS`=按标准实际验证通过；`FAIL`=执行后未通过；`BLOCKED`=因依赖/权限/输入不足无法执行；`NOT_RUN`=尚未执行。最终报告必须逐项列出。

详细流程见 `workflows/end-to-end.md`，验证见 `tests/README.md`。
