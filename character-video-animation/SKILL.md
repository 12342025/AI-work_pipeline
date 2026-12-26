---
name: character-video-animation
description: Use a user-provided live-action or authorized gameplay video as reference to create, retarget, export, and validate character animations in Blender and Unity, with visible stage progress. Includes multi-view motion capture, phase alignment and missing-joint review, standard skeleton IK, foot locking, phase edits and fast previews.
---

# 角色视频参考动作工作流

默认中文交流。以用户指定的模型和 Unity 项目为准，不假定 Tripo 或其他在线生成服务可用。参考视频可以用于姿态提取或手工制作关键帧；不得把视频中的遮挡动作当作已准确恢复。

## 1. 数据准备

收集用户提供的视频、目标模型路径、目标动作及使用场景。确认视频可读取，检查帧率、时长、机位、遮挡、脚部可见性和动作是否完整。游戏录像只使用用户提供或有权访问的素材。记录参考片段的起止时间、循环需求、是否原地运动、目标平台、目标 Unity 工程和输出目录。

用 Blender 只读检查模型：网格、主骨架与附属骨架、可变形骨骼、权重、骨骼命名、已有动作、材质、单位、朝向和姿态。骨架存在不等于可直接用于 Unity，先验证网格绑定和关键关节。缺骨架、权重错误或部件需要拆分时，记录问题；待用户提供拆分 skill 后按其流程处理。拆分、绑定和动作制作是不同环节，不应把拆分视为自动完成绑定。

## 2. 动作制作

制作或局部修正时先执行下方 P0 工作流。独立预览使用 P0 输出，单机位诊断仅用于原始捕捉。

先制定动作清单与验收标准：起止姿势、节奏、接触点、循环衔接、武器/道具约束、根运动或原地运动。根据视频质量选择姿态提取加清理、手工关键帧，或两者结合。建立源动作到目标骨架的映射，保留原始模型和原始视频；在独立版本文件中制作与烘焙。针对脚滑、手部抓握、膝肘方向、肩颈过渡、关节拉伸、布料/头发和装备穿模进行检查。只承诺可观察和已验证的效果。

## P0 标准骨架、局部编辑与快速预览

默认先用轻量骨架验证动作，用户明确要求直接制作或运行时继续执行原模型和 Unity 验收。单个参考视频即可开始。已有动画优先读取原动作，复用已确认的区间和支撑脚。阶段、肢体左右、支撑顺序冲突时先核实。使用新输出目录，保留基准和每次修改的计划。

### 路径与调用
以下命令使用 PowerShell。$skillDir 为本技能目录，$work 为 Unity Assets 外已建好的版本目录，$blend 为本地动画源文件。第一步只读场景当前帧范围。默认骨名对应 V11 原始 Blender 控制架，其他绑定在 read 命令末尾传入 JSON 名称映射，键见下节。先核实真实关节中心，避免把 twist、stretch 的中段当肩髋。

```powershell
$py = if ($env:BLENDER_PYTHON) { $env:BLENDER_PYTHON } else { 'python' }
$bl = if ($env:BLENDER_EXE) { $env:BLENDER_EXE } else { 'blender' }
# 可在项目 config/user-paths.yaml 中维护路径，并在当前 PowerShell 会话中设置环境变量。
$bridge="$skillDir/scripts/p0_blender.py"
& $bl -b $blend --python-exit-code 1 -P $bridge -- read "$work/input.json"
& $py "$skillDir/scripts/p0.py" "$work/input.json" "$work/plan.json" "$work/v1"
& $bl -b --factory-startup --python-exit-code 1 -P $bridge -- rig "$work/v1/solved.json" "$work/v1/Reference.blend"
& $bl -b "$work/v1/Reference.blend" --python-exit-code 1 -P "$skillDir/scripts/p0_check.py" -- "$work/v1/solved.json"
```

仅需预览时执行第二条即可。局部修改始终用同一 input 和更新后的 plan 重跑第二条，无须再次捕捉、导出 FBX 或启动 Unity。首次可用空对象 {} 自动建议左右支撑和升降阶段，再根据原视频校正。输出 plan.json 可继续编辑，report.json 的 suggested 是接触建议。自动阶段按竖直速度与接触事件划分，喷气、护胸、收腿等语义由参考画面和用户描述决定。scripts/p0_dash.json 仅为 80 帧突进示例，不要直接套到其他动作。

### 数据约定
输入为 fps 和 frames 数组。每帧包含 Root、Chest、Head 及 L/R 前缀的 Shoulder、Elbow、Wrist、Hip、Knee、Ankle、Toe。左右按角色自身，坐标为米，依次向右、向上、向前。Blender 默认世界负 X、正 Z、负 Y。原始或多视角 pose.json 也可直接作输入，仅用于已审核且所需点齐全的数据。计划需提供逐帧 roots 世界髋中心数组和 axes 三轴符号映射，如身体坐标左、下、后为正时用 [-1,-1,-1]。先校准朝向和地面，未经校准或缺点时使用原骨架补关键帧，不能靠髋相对点臆造根运动。变帧率先重采样。不要将 solved.json 输入单视角诊断工具。

### 计划与验收
- phases 用简短英文阶段名映射到从 1 开始、含首尾的连续区间。contacts 中 L/R 分别给出 [起帧,尾帧,"flat"] 或 "toe"。flat 固定踝与脚方向，toe 锁定前掌参考点并允许抬跟。ground、flatHeight、toeHeight 为地面和踝、前掌骨距地高度，默认 0、0.125、0.049 米，按鞋底标定。自动建议只处理平地平脚，抬跟请手动指定。某侧空数组表示不锁定。
- edits 使用 phase 或 range，joint 可为 Root、左右腕踝、肘膝，delta 是三轴米偏移，fade 为两端缓入缓出帧数。肘膝控制弯曲方向，根偏移带动全身，锁定脚优先。多条编辑会叠加。直接修改锁定踝会拒绝。需要改支撑区间时先改计划并对比新旧基准。
- 默认使用源骨长中位数，lengths 按子节点名覆盖。四肢双骨 IK 按原弯曲方向求解，poles 可按肘膝名覆盖世界方向。kneeMax 和 elbowMax 为最大屈曲角，默认 155 和 160 度。不可达时保留骨长并报告末端误差。
- 交付 preview.mp4、关键帧图、audit.csv、report.json 和需要的独立参考骨架。灰色为本次编辑前的约束基准，青色左、橙色右，轨迹跟踪踝。changed 只对比同一计划去除 edits 的结果。检查 review 和 locked_error_mm，默认容差 5 毫米。超限先调整锚点、髋轨迹和弯曲方向。参考骨架只表达关节位置，未恢复手指、扭转、武器和真实鞋底。通过后再将目标应用到原控制架，重新检查实际网格脚底和前掌滑动。

## 3. Unity 测试

在项目约定的资产目录中导出独立 FBX 和动作片段，记录 Blender/Unity 版本、单位、朝向、帧率、骨骼映射与导出设置。导出时确认变形骨骼和必要的根骨，排除不需要的控制器形状及辅助骨；必要时烘焙约束。导入 Unity 后验证 Rig 类型、Avatar 映射、动画片段、根运动、循环、材质和骨骼层级。建立最小可复现的测试场景或控制器，播放完整动作并检查不同视角的接地、穿模和过渡。若 Unity 无法自动操作，明确列出已完成部分和用户在编辑器中的检查步骤，不声称已测试。

## 4. 可见进度与交付

每个阶段更新一次用户可见进度，耗时步骤定期更新。用固定阶段而非虚构百分比：`[数据准备] → [骨架检查] → [动作制作] → [导出] → [Unity 测试] → [交付]`；当前阶段标为进行中，完成阶段标为完成，阻塞阶段标为阻塞并写明缺少什么。进度可通过当前 agent 的消息展示，无需专门子 agent。保存简短状态记录，便于中断后续做。

交付原始文件不覆盖版、动作源文件、导出文件、Unity 测试结果及简要记录。记录动作名称、帧范围、循环/根运动设定、骨架版本、已验证项目和仍需人工检查的问题。外部上传、付费生成或覆盖已有资源应先取得相应授权。

## 视频重建与逐帧验收
制作前先按原始时间戳解码动作区间，保留源帧号与目标帧号映射，检查重复帧、镜头运动和变速。锁定同一人物，跟踪裁剪并检查遮挡。检查本地姿态估计器与模型权重，能用时提取身体关键点、置信度和三维姿态，按骨长、接触与时间连续性校正，低置信帧用邻帧和人工标注修正。缺工具时用逐帧参考和手工关键姿势，明确说明推演范围。别把插值或画面漂移当作测量值。
优先在原始绑定副本上操作，保存骨名、层级和权重。先测试 IK/FK、空间约束、极向量和附属装备，再制作。分别记录瞬时手势开始、峰值、撤回，落地接触、左右支撑、骨盆横移、膝屈曲和回正时刻。区分画面左右与角色左右。
同时间轴输出逐帧对照图或视频，匹配观察角度与比例，记录无法对齐的机位。逐帧比对轮廓、手腕相对胸部、足底与膝髋轨迹，修正后重验。区分自动测量、实际目检和未验证项。
需要分层时先烘焙约束，按实际骨骼路径划分，根位移只归一层。独立控制骨和扭转骨不能单凭脊柱子树划分。导出后重新导入，逐帧比较合成与完整姿态，提供分层清单、时间轴、测试文件和剩余偏差。

多段同动作录像默认执行文末的多角度互补捕捉。单机位结果先保留用于比对。

## 本机自动人体姿态捕捉
接到真人或游戏第三人称视频时，先看全片缩略帧选人和动作区间，默认实际运行本节工具。脚本使用技能目录下的独立 pose_env 和 pose_landmarker_full.task，本地运行。设 $skillDir 为本文件所在目录。
1. 用 & $py "$skillDir/scripts/capture.py" $video $newOutput --start 350 --end 430 --roi $roiJson 。示例帧号需按片段替换，零基左闭右开，输出用不存在的新目录。单人全画面可省略 --roi。多人、远景先以人物中心和全身高度约 1.3 倍边长设置 ROI 文件，JSON 形如 [[350,970,710,1100],[358,1040,730,1080]]，按源帧升序线性插值，切镜分段。躯干方向过滤适合直立、跑跳，不适合翻滚和卧姿。
2. 检查 report.json 和 overlay.mp4，绿色为过阈值，橙色低置信，LOST 表示失跟。pose.json 的 rows 保存源帧、毫秒、裁剪区与 MediaPipe 33 点，单点为 [原图x,原图y,髋中心相对X米,Y米,Z米,可信度]，缺失为 null。15/16 腕、23/24 髋、25/26 膝、27/28 踝，奇数为人物左侧。重新定位或增强重试仍失败的片段按参考补关键帧，记录推演，不跨长缺口平滑。检查装备遮挡、错人、左右反转和骨长跳变。髋相对坐标不能推断实际世界位移。
3. 用 & $bl -b --factory-startup --python-exit-code 1 -P "$skillDir/scripts/markers.py" -- "$newOutput/pose.json" "$newOutput/Markers.blend" 生成独立三维参考点，低可信点隐藏。变帧率按 ms 重采样后再制作。只把审核通过的点转为目标骨架空间的 IK 参考，结合原始骨长和关节范围制作，保留原始绑定。武器使用实际挂点校正。起势和落地按每只鞋底最低点核对 FBX，区分支撑期和主动抬脚。

## 捕捉诊断图片（每次捕捉后默认生成）
只要生成了单机位 pose.json，就在骨骼重定向之前运行以下命令，包括失跟时。已有捕捉可直接复用，无须重新推理。
& $py "$skillDir/scripts/diagnostics.py" "$newOutput/pose.json"
默认输出到同级 diagnostics 新目录。重复生成用 --out 指向新的版本目录。原视频移动后用 --video 指定同一视频的本地副本。保持原始尺寸和帧序。
每个源帧生成 frame_XXXXXX.png，左右对照原始裁剪与骨架，并列出双侧肩肘腕、髋膝踝和脚尖可信度。每 20 帧一张 overview_XXX.jpg。frames.csv 支持按帧号、失跟、低可信、跳变或越界筛选。源帧从 0 开始。绿色表示通过阈值，橙色表示低可信，红点表示相邻有效检测在裁剪框内的位移超过框宽 16%。快速运动或机位变化也可能触发。失跟表示没有通过筛选的候选，禁止用插值冒充实测点。单候选无法证明画面只有一人。
检查总览与关键帧原图，优先核对起跳、护胸、接地、左右侧及异常区间。输出时提供总览、异常帧和 CSV 链接，说明实测现象、可能原因和修正建议。仅在证据支持时判断原因。诊断图与参考帧放在 Unity Assets 以外。

## 多角度互补捕捉

当同一动作有多个机位或多次录像时，默认先做本节，再决定如何重定向。选取主体连续、起落清晰的一段为主时间轴。把不同次表演视为辅助证据。检查镜像、左右脚起步和动作分支，排除不同步的局部动作。不对未标定机位直接三角化，不混合像素坐标。

1. 按单机位步骤分别生成 pose.json 和 overlay.mp4。多人、烟雾、远景或失跟时，先修正 ROI 跟踪框，再运行以下命令重检。脚本以框中心为目标，多尺度检测，不依赖全图找人。比较两版叠图，逐段选择正确素材。每个入选原始视角都生成 diagnostics。
```powershell
$py = if ($env:BLENDER_PYTHON) { $env:BLENDER_PYTHON } else { 'python' }
& $py "$skillDir/scripts/roi_detect.py" "$capture/pose.json" $retry
& $py "$skillDir/scripts/diagnostics.py" "$retry/pose.json"
```
2. 给 2 至 4 段素材制作 align.json。第一项是主视角，path 相对配置文件目录，内含连续源帧的 pose.json 与同序 overlay.mp4。anchors 为严格递增的零基源帧号，首尾都包含，逐项对应 events。逐帧标注喷气开始、护胸峰值、撤手、离地、触地、单膝最深、回正等能看清的共同事件，按实际顺序设置。找不到共同事件时分段或排除该区间。切镜、变速处增加锚点。facing 仅对明确正面 1 或背面 -1 的区间给出提示，侧身省略。exclude 整帧排除，mask 屏蔽指定身体侧的点，区间均含两端。
```json
{"events":["ready","jet","land","end"],"views":[
 {"name":"main","path":"rear","anchors":[350,358,402,429],"facing":[[410,429,-1]]},
 {"name":"alt","path":"front","anchors":[28,34,81,139],"exclude":[[43,61]],"mask":[[82,90,[15,16]]]}
]}
```
3. 运行并查看总览和关键帧，修订配置后用新目录重跑。
```powershell
& $py "$skillDir/scripts/fuse.py" $alignJson $newReview
& $bl -b --factory-startup --python-exit-code 1 -P "$skillDir/scripts/markers.py" -- "$newReview/pose.json" "$newReview/Markers.blend"
```
4. review.mp4 和 frames 中左侧是对齐的原检测图，绿色过阈值，橙色较弱。最右为髋中心相对骨架，颜色对应各视角标题，红圈需复核。swap? 表示按肩线推测左右对调及深度翻转，侧身可能误判。conflict 表示骨段方向差异大，jump 表示相邻方向突变。看 sources.csv 的源帧、关节编号、骨段方向来源、置信度和标记，同时向上追溯父节点。遇到疑点回看原图，先修框、锚点或 mask，无法确认就保留空缺。仅将审核通过的点用于 IK。
5. 工具用分段线性时间映射选最近帧，按肩髋横轴统一朝向，躯干归一至 0.5，采用示意骨长。主视角置信门槛 0.55，辅助肢段 0.68，躯干锚点 0.55。保留合格主方向，缺失时才参考其他机位，辅助方向严重冲突且无支持或突跳时留空。每帧检查双侧肩肘腕、髋膝踝、足跟和脚尖共 16 点。report 的 primary 是仅靠主视角可连通的点数，available 包含候选，覆盖率不能表示准确率。融合 pose.json 前两列为空，仅用于三维标记与审核，禁止送入单机位 diagnostics。不可从中直接推断地面、根位移、真实骨长或腕部扭转。交付配置、逐帧图、来源和残余风险。

本地 pose_roi.onnx 来源为 OpenCV Zoo 的 pose_estimation_mediapipe_2023mar.onnx，见 https://github.com/opencv/opencv_zoo/tree/main/models/pose_estimation_mediapipe 。


## 可移植路径约定
本 Skill 不再假定 Blender 安装在固定磁盘位置。执行前从 `BLENDER_EXE` 与 `BLENDER_PYTHON` 环境变量读取可执行文件；未设置时使用 PATH 中的 `blender` / `python`。Windows 用户可按 `config/user-paths.template.yaml` 配置并设置环境变量。`pose_env` 是随原包提供的 Windows/Python 3.13 运行环境，不保证跨操作系统或 Python 版本可用；新机器应按 `README.md` 的环境检查结果重建环境，不要直接复制旧机器的虚拟环境。
