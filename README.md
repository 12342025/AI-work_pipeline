# AI-work-pipeline

面向 Unity 游戏资产的可移植 AI 建模工作流。当前版本基于三个用户提供的 Skill 包整理：`unity-ai-asset-pipeline`、`blender-modular-props`、`character-video-animation`。原有脚本、参考资源、模型文件和主要执行规范予以保留；本次增加统一调度器、路径模板、阶段子 Skill、README 和验证框架。

## 项目目录建议

```text
FPS-demo/
├── asset/                         # 正式验收资产
└── AI-work-pipeline/              # 工作流定义与验证工程
    ├── README.md
    ├── config/
    ├── image-to-model-workflow/
    ├── unity-ai-asset-pipeline/
    ├── blender-modular-props/
    ├── character-video-animation/
    ├── validation/                 # 临时输入/中间结果/报告
    └── docs/
```

## 快速开始
1. 将 `AI-work-pipeline` 放入项目根目录。
2. 复制 `config/user-paths.template.yaml` 为 `config/user-paths.yaml`，修改为本机路径。
3. 将四个 Skill 目录分别复制到自己的 Codex skills 目录：总调度器 + 三个执行 Skill。
4. 按 `docs/installation.md` 检查工具与运行环境。
5. 先运行静态验证，再执行一个低成本单资产测试。

## Skill 职责
- `image-to-model-workflow`：总调度与流程状态管理。
- `unity-ai-asset-pipeline`：资产规划、生成调度和 Unity 资产验收。
- `blender-modular-props`：模块化道具/武器建模、接口和材质交付。
- `character-video-animation`：视频姿态捕捉、动作编辑、骨架与 Unity 动画验证。

## 验证边界
静态脚本通过只说明目录和文档结构符合预期，不代表外部 MCP、Blender、Unity 或在线生成服务已真实执行。报告必须区分 PASS、FAIL、BLOCKED、NOT_RUN。

## 原始资源说明
`character-video-animation/pose_env` 是上传包内的 Windows/Python 3.13 环境快照（体积较大且含平台专用二进制）；新机器不应假定可直接复用。保留它是为了不丢失用户原始环境文件，跨机器安装请按 `docs/installation.md` 重建。
