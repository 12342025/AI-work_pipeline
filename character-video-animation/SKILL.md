---
name: character-video-animation
description: Use a user-provided live-action or authorized gameplay video as reference to create, retarget, export, and validate character animations in Blender and Unity, with visible stage progress. 视频转动作、快速预览、局部修正、完整交付。Reuse cached rigs, IK, capture and Unity validation for incremental animation edits.
---

# 角色视频参考动作工作流

默认中文交流。以用户指定的模型和 Unity 项目为准，不假定 Tripo 或其他在线生成服务可用。参考视频可以用于姿态提取或手工制作关键帧；不得把视频中的遮挡动作当作已准确恢复。

## 执行入口

默认用 <PYTHON_EXE> 运行本技能 scripts/run_motion.py 任务.json。先复用同模型 preset、已审核轨迹和已有任务。用户只要看视频时直接从最近成功的 status.json 获取产物。按需读取下列参考，避免回传全量日志、逐帧表格或重复图片。

- 快速 --mode fast。局部调整传 --edit，已有 baseline 自动选 edit，只改计划时保留已有 edits。无基线先用原计划 preview。只看骨骼，不启动 Unity、不发布。
- 标准（默认）。新录像先选段、ROI 和人物，capture 未审核时仅捕捉并返回异常帧。查看关键帧与异常，制作原控制架动作后用 source 交付。提供参考视频时配置 comparison 的时间对齐，自动验证并合成对比。缺对齐只报告缺项，禁止猜测。仅 input 或审核后点轨迹只能预览。
- 精细 --mode fine。复杂接触、多角度或用户要求逐帧时使用。各视角分别复用或采集，任务 align 指向对齐配置。审核融合结果后把 reviewKey 写入 fusionReviewed。融合只辅助校正，执行者将修正落实到计划或原绑定。按逐帧 audit 的误差和异常回看、局部修正、复验。

成功先看摘要，frames 是重算帧数和总帧数。异常再定位 run 内 status.json、execution.log 和相应阶段日志。按实际阶段简报进度与跳过项，区分历史验证、独立 Unity 采样和实机测试。用户已要求成品时主动完成可执行的审核、修正和交付。

## 资源约定

开始前请用户提供工作根目录、输出目录、输入视频或模型及 Python 和 Blender 路径。需要 Unity 验证时另行确认 Unity 项目与编辑器路径。临时文件放 AI-work-pipeline/模型名_动作名_版本数，缓存共用 MotionCache。Dragon V11 原绑定支持 layer 为 upper、lower 或 full。分层只交付 status.animation。验收后才用 publish=true、清单和 --publish，正式运行资源及必要依赖放 Assets/long/模型名_动作名_版本数，换模型改对应目录。保留原版，不覆盖，不擅自上传。

- [配置、分层、缓存与发布](references/modes.md) 按需看相应段，旧版 motion.py 仍可用。
- [视频捕捉、P0、原绑定与验收](references/production.md) 新视频、复杂动作、跨机位或排障时只查相关节。优先套用同角色同类动作计划，重新核对时间、左右和接触。

## 角色材质验收

交付新角色或修改模型时，自动核对 Blender 图片实际可读、UV 和材质槽，按实际渲染管线和节点连接迁移纹理并生成材质。验证 Unity 重导入后的每个 Renderer、材质及纹理引用，保留带贴图的正背面预览。仅改动作时复用已验证模型和材质。FPS-demo 中 long 的 URP 示例见 AI-work-pipeline/long_Materials_v01/Assets/Editor/LongMaterials.cs，按具体角色调整路径和通道。仅检查动画的无材质工程不能作为角色外观验收结果。

## 同批动作复用

长录像先按动作事件分段，单独比较上身和下身。记录源帧范围、角色、层、起止姿态、支撑侧、持械类别与握法、节奏和复用片段。先查本批和已验证动画。确认同一动作重复出现时只制作一次，后续引用同一片段并验证衔接。恒定持枪默认复用一份上身，用握点修正枪型差异。遮挡、左右手互换、换弹、支撑或握法变化需要复核，不能仅凭相似外观合并。用户要求统计消耗时记录任务开始与结束的账户共享用量，跨重置不直接相减。
