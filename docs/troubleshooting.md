# Troubleshooting

- Skill 未被识别：检查目录名、SKILL.md 文件名和 YAML frontmatter，刷新 Codex。
- Blender 找不到：检查 `BLENDER_EXE` 或 PATH；不要在 Skill 中写死用户路径。
- Character pose_env 不兼容：检查 Python 主/次版本与 Windows 二进制；在新机器重建隔离环境。
- MCP 不可用：记录 BLOCKED，提供人工步骤，不伪造结果。
- 模型贴图模糊：检查贴图分辨率、UV 占用、纹素密度和导出压缩设置。
- Unity 材质丢失：检查纹理相对路径、材质槽名称、渲染管线和贴图通道。
- 结果覆盖风险：每次创建新版本目录，不覆盖已通过资产。
