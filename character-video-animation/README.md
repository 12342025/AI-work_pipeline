# character-video-animation

## 用途
以用户授权的视频或游戏录像为动作参考，完成姿态捕捉、诊断、动作编辑、骨架检查、Blender 导出与 Unity 验证。完整执行规范以同目录 `SKILL.md` 为准。

## 目录
- `scripts/`：捕捉、诊断、融合、标记、P0 动作求解脚本。
- `pose_landmarker_full.task`、`pose_roi.onnx`：姿态模型资源。
- `pose_env/`：原始压缩包附带的 Windows/Python 3.13 环境快照，仅供原环境参考，不保证跨机器可运行。

## 安装与路径
1. 将整个 `character-video-animation` 目录复制到用户自己的 Codex skills 目录。
2. 配置 `BLENDER_EXE` 和 `BLENDER_PYTHON` 环境变量，或确保 `blender`、`python` 在 PATH 中。
3. 先运行 `scripts/diagnostics.py --help`、`scripts/capture.py --help` 检查脚本入口；再按 `SKILL.md` 执行真实测试。
4. 不要把本目录中的绝对路径假设为其他用户的安装路径。

## 验证
- 静态：脚本存在、模型文件存在、Python 解释器可启动。
- 捕捉：使用授权短视频生成 pose.json / overlay.mp4，并检查失跟和低置信帧。
- 动作：用 P0 示例数据生成预览，检查 report.json、audit.csv 和锁定误差。
- Unity：导出后重新导入，检查 Avatar、根运动、循环、接地和穿模。

尚未在新机器上执行的步骤必须标记 `NOT_RUN`，不得视为通过。
