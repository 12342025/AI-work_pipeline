# 安装与测试 v0.1.0
将整个 unity-ai-asset-pipeline 文件夹复制到项目根/.agents/skills/ 或用户目录 ~/.agents/skills/。新开 Codex 会话，输入 $unity-ai-asset-pipeline 进行显式调用。首次建议只做 dry-run。无需安装MCP即可测试规划和脚本；实际建模需要对应工具。参考 references/test-cases.md。Python脚本使用标准库；inspect_mesh.py需要Blender。当前未在真实Codex/Unity/Tripo环境端到端验证。

## v0.1.1
补充原始语雀提示词存档及三个阶段执行模板，明确按需加载规则。原有脚本不变。未在本机 Codex/Tripo 执行验证。


## 可移植安装与验证

将整个目录复制到用户自己的 Codex skills 目录。项目路径从 `config/user-paths.yaml` 读取，不使用固定磁盘路径。运行 `python scripts/check_environment.py` 检查依赖；使用 `python scripts/validate_plan.py <plan.json>` 验证计划；对可信 FBX/GLB 运行 `blender -b --factory-startup --python scripts/inspect_mesh.py -- <model>` 检查网格。实际生成、付费调用、覆盖和 Unity 导入仍需用户授权。详细说明见工作流根目录 README。
