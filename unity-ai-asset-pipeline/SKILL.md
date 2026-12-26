---
name: unity-ai-asset-pipeline
description: Plan, generate, optimize and validate Unity game assets from reference images, including character models, modular equipment and scene production. Use for 图片转3D、人物建模、场景建模、Tripo、Blender资产处理、Unity资产验收. Do not use for unrelated gameplay programming.
---
# Unity AI Asset Pipeline
默认中文交流。以当前 Codex 工作目录为项目根，不假定固定磁盘路径。先读取项目 AGENTS.md（如存在）。
## 1. 需求与环境
确定资产用途、类型、名称、风格、目标平台、动画需求、预算、参考图路径及输出位置。缺少关键项时集中询问。读取 references/tool-integration.md；检查实际工具和 MCP 列表，不猜测工具名称。运行 `python <skill目录>/scripts/check_environment.py`（Windows 可用 py -3）。脚本只检查环境，不安装软件。
## 2. 选择路线
人物读取 references/character.md；场景读取 references/scene.md；其他单体资产使用人物文档的通用视图与网格规则，不强制骨骼。所有路线读取 references/quality.md。根据用途选择整体生成、模块化、程序化或已有资产复用。输出方案、缺失视图、预算和风险。缺少必要视图时暂停；AI补图是推测，需确认一致性。
## 3. 计划与确认
使用 assets/asset-plan.json 为模板，在项目内新建独立输出目录（默认 AIAssetPipeline/<任务名>，不得覆盖已有目录），填写 plan.json。运行 `python <skill目录>/scripts/validate_plan.py <plan.json>`。修正错误。默认 dry-run，仅输出计划；用户明确批准实际生成、上传图片及费用上限后才能调用外部生成服务。不得上传未授权图片或读取密钥内容。并行任务需遵守服务限流与总预算。
## 4. 执行
人物任务必须遵守 character.md 的阶段提示词加载规则：参考图/拆分、Tripo 生产、组装动画分别按需读取对应模板，实例化后才调用工具。dry-run 也应输出当前阶段拟用提示词；不得把原始案例当作已验证接口。
仅调用已发现且参数已核实的工具。先生成一个样本并检查，再批量生产。记录工具、输入、参数、输出路径、任务状态及已知费用；失败标为 blocked 或 failed，不伪造结果。工具缺失则输出人工交接清单，等待用户提供结果。保留原始网格；减面、重拓扑、UV、纹理生成分别记录。场景先白盒验证，再生成正式资产。任何覆盖、删除、安装、付费重试均需确认。
## 5. 验收与导入
按 references/quality.md 验收。若本机 Blender 可用，可运行 `blender -b --factory-startup --python <skill目录>/scripts/inspect_mesh.py -- <可信FBX或GLB路径>`；使用实际可执行文件路径，记录输出。Unity 导入需用户批准并遵循项目约定；无 Unity 工具时只提供导入步骤。未运行的测试标记未验证。输出 report.md：计划、实际结果、失败项、待人工检查、下一步。
## 6. 反馈
记录 feedback.md，定位需要修改的部件，保留已通过资产，使用新版本文件名。不得自动修改 Skill 本身；提出规则改进建议供用户审核。

## 路径与可移植性
所有路径以当前工作目录和用户配置为准。优先读取项目根目录的 `config/user-paths.yaml`；模板见 `config/user-paths.template.yaml`。不得假定任何用户目录存在。正式资产写入 `asset_root`，临时验证写入 `validation_root`，Blender 源文件写入 `source_root`。
