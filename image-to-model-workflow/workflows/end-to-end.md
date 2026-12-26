# End-to-end workflow

## Phase 0 — 初始化
读取项目配置；确认工作目录、正式资产目录和临时验证目录可写。为每项任务创建唯一目录，禁止覆盖。

## Phase 1 — Reference Intake
接收多视图/视频/已有模型，登记来源、授权、视角、遮挡和置信度。一般角色优先正、侧、背三视图；非对称、装备遮挡或特殊结构按需增加四视图/局部图。

## Phase 2 — Scene & Style
确认资产在场景中的尺寸、镜头距离、光照和风格。先灰盒/示意预览并让用户确认。

## Phase 3 — Asset Specification
建立资产清单，明确模块、面数预算、贴图尺寸、材质、UV、骨骼、碰撞、LOD 和输出格式。判断整体建模或部件拆分。

## Phase 4 — Naming & Plan
按命名配置生成 plan.json，运行原有 `validate_plan.py`。计划通过不代表模型生成通过。

## Phase 5 — Generation
先单件样本验证。复杂人物或遮挡严重资产可拆为独立部件，各部件使用补全且无遮挡的多视图。记录生成平台、参数、耗时、额度和结果。

## Phase 6 — Review & Iterate
展示预览与问题清单。用户反馈绑定具体模块；新版本另存。只有用户明确同意才保存为长期 Reference。

## Phase 7 — Unity Validation
用户批准后导入 Unity。检查模型尺度、朝向、法线、材质、贴图、骨骼/Avatar、动画、Prefab、场景表现。

## Phase 8 — Archive
通过资产写入 asset_root；临时文件和报告留在 validation_root。交付 README/报告、源文件位置、版本号和未解决风险。
