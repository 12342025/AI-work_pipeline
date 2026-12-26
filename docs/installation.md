# Installation guide

## 1. Project placement
把本仓库目录放在 Unity 工程根目录下的 `AI-work-pipeline`。正式资源目录使用 `asset/`（或你配置的其他路径）；不要把捕捉诊断图、临时 FBX 和中间文件放进 Unity Assets。

## 2. Configure paths
复制 `config/user-paths.template.yaml` 为 `config/user-paths.yaml`，填写项目根目录、正式资源目录、临时验证目录、Blender 可执行文件和 Python 解释器。个人配置不要提交到公共仓库。

## 3. Install Codex Skills
分别复制以下目录到当前用户的 Codex skills 目录（Windows 常见位置为 `%USERPROFILE%\.codex\skills\`）：
- `image-to-model-workflow`
- `unity-ai-asset-pipeline`
- `blender-modular-props`
- `character-video-animation`

每个 Skill 必须保留自己的目录名和 `SKILL.md`。安装后重启/刷新 Codex，再通过明确任务验证识别情况。

## 4. Blender and Python
设置环境变量 `BLENDER_EXE` 和 `BLENDER_PYTHON`，或确保 Blender/Python 在 PATH 中。Character 的 `pose_env` 是 Windows/Python 3.13 环境快照，不能保证在其他机器或版本上工作；若不兼容，应在新机器按模型/脚本依赖重建环境，不要覆盖原目录。

## 5. External tools
Tripo MCP、其他 MCP 和 Unity 自动化工具必须由用户在目标机器单独安装并连接。工作流会先检查工具是否存在；没有真实连接时只生成手动交接步骤，不声称调用成功。
