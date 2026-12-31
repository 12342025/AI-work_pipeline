# AI Work Pipeline

从图片或视频参考出发，为 Unity 项目规划资产，在 Blender 制作或修正，最后用可复核的产物验收。工作流和执行 Skill 可以分别安装。

![工作流验证概览：20 项静态文件、174 帧骨骼预览、8 个游戏道具插槽](docs/showcase/validation.svg)

## Skills

| Skill | 使用场景 | 主要产物或验证 |
| --- | --- | --- |
| [图像到模型工作流](image-to-model-workflow/SKILL.md) | 接收图片，判断参考是否够用，编排建模与评审 | 资产规格、命名规则、反馈和 Unity 验收报告模板 |
| [Unity 资产制作](unity-ai-asset-pipeline/SKILL.md) | 从参考规划角色、道具和场景 | 资产方案、网格与材质检查、导入验收 |
| [Blender 模块化道具](blender-modular-props/SKILL.md) | 制作游戏道具白模、可换部件与多套材质 | 模块插槽、轮廓 IoU 工具、装配穿插审计 |
| [角色视频动画](character-video-animation/SKILL.md) | 从授权视频提取姿态，复用缓存，局部修正或重定向动作 | 多视角预览、帧级误差报告和可选 Unity 回读 |
| [多 Agent 开发](multi-agent-development/SKILL.md) | 将软件变更按接口和文件所有权拆分 | 并行任务约定、Git 集成和独立业务回归 |
| [Unity CLI 桥接](unity-cli-bridge/SKILL.md) | 检查已打开的 Unity 编辑器及场景 | 场景层级查询、组件操作和结果回读 |

## 使用案例

![搬箱行走骨骼预览，第 87 帧的正面、侧面和背面](docs/showcase/carry-box-frame-087.jpg)

搬箱行走案例保留了 **174 帧**骨骼预览。第 87 帧展示三个视角。求解报告的最大可达误差为 **128.47 mm**，适合定位需要复查的片段。动画、道具和总调度的证据口径见[案例与验证记录](docs/showcase/README.md)。

### Unity 搬箱动作分层演示

[![Unity 采样网格的正面和侧面预览，点击打开 MP4](docs/showcase/pickup-box-unity.jpg)](docs/showcase/pickup-box-unity.mp4)

这段 **4.73 秒**视频展示拾箱时上半身动作与固定下肢，以及随后的持箱行走。画面由 Unity 采样的网格离线绘制。拾箱分层验证记录了 **142 个采样**。

## 开始使用

1. 安装需要的 Skill。使用总调度器时，同时安装它调用的执行 Skill。
2. 将 [路径模板](config/user-paths.template.yaml) 复制为同目录的 `user-paths.yaml`，填写自己的项目根、输入和输出路径，以及本机工具位置。动画任务的 Blender、Unity 和字体路径按对应 Skill 文档填写。
3. 根据 [安装说明](docs/installation.md) 检查环境。可以先运行 `python image-to-model-workflow/tests/validate_workflow.py --root .`，再做一个小规模的实际任务。

## 维护与发布

需要 Python 3.10+、Git 和已授权的 GitHub 凭据。Windows 可右键单击仓库根的 `Publish-Skills.ps1`，选择「使用 PowerShell 运行」。脚本默认使用自身所在的仓库。

```powershell
.\Publish-Skills.ps1
.\Publish-Skills.ps1 -CheckOnly
```

第一条检查导出内容和仓库已跟踪的文本，通过后同步、提交并推送。第二条只检查。可通过 `-Python`、`-SkillsRoot` 或 `-Repository` 指定环境。启动器也读取本地 Git 配置 `skillPublisher.python`，可用它保存本机 Python 位置。

默认同步清单内的 Skill 文本和脚本。残留绝对路径或凭据模式会阻止发布，并报告文件和行号。发布已审核的展示更新时加 `-IncludeShowcase`。其他平台可直接运行 `python tools/publish_skills.py --push`。

推送在本地提交后失败时，先检查该提交及失败原因。若远端仍处在该提交的父提交，使用常规 `git push` 重试。
