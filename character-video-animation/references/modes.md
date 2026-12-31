# 视频转动作的三种模式

## 日常入口

使用 run_motion.py，参数顺序为任务路径、可选 --mode fast|standard|fine、--edit 或 --publish。交付任务保留同一 source、range、plan 和已校准 comparison。--edit 只做局部修改，不发布。快速模式若配置 baseline 自动进入编辑。标准和精细模式在有 source 时执行交付验证。仅在要求正式发布且清单已审核时同时给 --publish 和 publish=true。旧脚本直接调用不受新入口的开关保护。

新视频按捕捉配置先跑默认入口，查看 summary.capture.inspect 指定的源帧及关键事件。精细模式可以填写 "align":"align.json"，每个 view 的 path 指向各自捕捉目录。先检查 fusion.directory 中 overview.jpg、review.mp4、sources.csv，再按审核结果制作或更新控制架动作。fusionReviewed 绑定所审核的 reviewKey，素材变更需重新核对。不要将融合结果直接当作真实世界根位移。完整参数见 [制作说明](production.md)。

## 底层操作

请用户提供工作根目录、Unity 项目路径和工具路径。新任务创建独立配置目录。示例中的尖括号占位符由用户填写。

```powershell
$py='<PYTHON_EXE>'
$entry='<SKILL_DIR>/scripts/motion.py'
$work='<JOB_DIR>'
& $py $entry preview "$work/job.json"
& $py $entry edit "$work/edit.json"
& $py $entry deliver "$work/compare.json"
```

三条命令是不同入口。按用户需求选用，修改阶段只执行第二条。用同一份修改后配置交付，避免退回旧计划。没有命中基线时，先以修改前的计划执行一次 preview 再 edit。每次修改都要传入想保留的全部 edits，删除条目等同撤销。不要把 solved.json 当新输入。若只想从已有结果看视频，先读 status.json 指定的产物，不必调用命令。

## 快速路径

- 新视频先调用 & $py $entry preview $captureJob --capture-only 。配置含 model、action、version、project 和 capture，省略 clip 时使用主文件夹名。此步独立于角色，不开 Blender 和 Unity。status 为 review 表示可以检查 status.capture 同级的诊断结果。相同视频内容、帧范围、ROI、阈值和工具版本共享缓存。多动作先选覆盖它们的连续区间，各段制作时沿用源帧号。已有 pose.json 直接复用，不重复采集。后续改用 source 时去掉 capture。
- 局部改动保持源动作和帧范围不变，用 edit，context 默认 6。新版本可以填 baseline 为上一版 status.solution 的绝对目录，首次 edit 自动核对原始轨迹和角色签名。后续优先用本版本最后结果。先看 status.preview、preview_frames 和 solved_frames，逐帧审核变化及两侧过渡。已命中相同结果时直接读取。仅预览不发布。正式交付仍进行全片验证，已验证且完整命中时直接复用。
- Dragon V11 的 layer 取 upper、lower 或默认 full。沿用原控制架和完整骨骼约束作为中间结果，仅对指定层生成独立 Generic .anim。读取 Layers.txt 骨路径，模型根和 Travel 归下半身。首次交付在同一次 Unity 启动内提取并回读，已有完整缓存仅补缺失层。逐帧核对目标层局部矩阵与源一致、另一层保持初始局部矩阵。查看 status.layer_check、animation 和同级 paths.txt。局部矩阵检查不覆盖武器、交互约束和实际控制器。comparison 仍展示完整 FBX，不能当分层合成实拍。
- 分层发布使用 {"animSha256":"取 status.animation_sha256","dependencies":[]}。全身使用下方 FBX 清单。角色已部署的共享材质、纹理等可统一存一份 {"dependencies":[...]} 清单，条目含 path、sha256、metaSha256。发布清单用 sharedManifest 和 sharedSha256 引用它，核对后沿用原资源和 GUID，不复制。仅在运行时依赖确实已接入的情况下使用。两种清单中的相对路径均相对各自文件。角色预设和 Unity Library 为磁盘缓存，编辑器无需常驻。

## 配置

JSON 文件相对路径按任务文件所在目录解析。使用上面 verify/Dragon.json 或上一次成功运行的 preset.json 作为角色预设，含绝对路径。同角色多动作共用一份，保留原角色校准参数。示例为手动创建的任务文件。

```json
{
  "preset": "<JOB_DIR>/Dragon.json",
  "source": "<SOURCE_BLEND>",
  "clip": "DownFall_Check",
  "model": "long",
  "action": "DownFall",
  "version": "v01",
  "range": [1,97],
  "plan": "plan.json",
  "loop": false,
  "context": 6,
  "publish": false
}
```

- 预设包含 project、rig，选填 armature、mapping、controls、ik。调用 Blender 时填写 blender，使用 Unity 验证时还需填写 unityExe 和 unityProject。也可在任务内直接声明。rig 始终指向原始模型，换动作只替换 source。ik 可保存 kneeMax、elbowMax、poles、flatHeight、toeHeight、lengths，优先级为计划高于任务高于预设。不要将动作接触区间写进角色配置。
- source、input、capture 三选一。source 是保留控制器的 Blender 动画副本，range 为原场景起止帧，含首尾。input 是已有的标准骨架 JSON 或审核后的 pose.json，适合非 Dragon 绑定的预览、修正。capture 是新视频采集参数，例如 `{"video":"clip.mp4","start":55,"end":152,"roi":"roi.json","reviewed":false}`。首次采集生成诊断后暂停，查看 status.capture。同一个片段审核后设 reviewed 为 true，补全计划的 roots 和 axes，复用已有捕捉。低置信点、错人、侧躺或遮挡先按主文档处理。已有原始捕捉时直接传入 input，不要再 capture。
- clip 为片段标识，使用字母、汉字、数字、下划线或短横线。同角色不同动作采用不同名称，同一动作修正期间固定。多机位先按原流程对齐并审核，再输入同一标准轨迹。
- plan 使用主文档 P0 数据约定，帧号从片段的 1 开始。新片段可先用空对象，然后把审核后的阶段和接触写入完整计划。例子中 28–36 帧左腕抬高 15 毫米，带两端淡入淡出。

```json
{"contacts":{"L":[[1,5,"flat"]],"R":[[1,9,"flat"]]},"edits":[{"joint":"LWrist","range":[28,36],"delta":[0,0.015,0],"fade":2}]}
```

## 结果和缓存

- 每次运行在 AI-work-pipeline/<model>_<action>_<version>/runs/<clip>/<时间戳与模式> 记录 status.json、任务快照、计划和角色预设。status.solution 指向完整关节轨迹、audit.csv、report.json、preview.mp4 和关键帧。编辑预览灰色为上一版。多段不连续修改按顺序拼接，原始片段帧号见 preview_frames。缓存命中时 solved_frames 为 0，报告中的 recomputed 是创建该缓存时的集合。
- 局部修正逐帧比较实际输入与脚锁定依赖，覆盖撤销、叠加和锁定区间变化。复用未变帧，整段保留校验和完整结果，仅渲染受影响区间与 context 前后文。不启动 Blender 或 Unity，不改 Assets。源动作、角色、求解器、骨长或全局 IK 参数变化时需要新预览。切换角色后不可继续使用原角色的编辑基线。
- MotionCache 按内容校验缓存角色、轨迹、捕捉、求解、交付和对比视频。完整结果检查通过后才复用。校验失败的目录保留排查。不要手改缓存。缓存丢失后可从保留的模型、动作和计划重建。临时目录 building-* 供排查失败记录使用。
- deliver 读取已绑定的 Dragon V11 动画 source，使用原控制器、脚尖方向、装备绑定姿势，保留手指等原曲线。新视频需要先制作审核过的原控制架动作，将确认的输入动作和同一计划带入 source 工作流，避免把编辑重复烘焙。不同骨架沿主文档做专用重定向，不把参考骨架当成品。交付检查包含参考骨架回读、IK、原架偏差、FBX 导入、蒙皮、九个关键关节、循环接缝及地面。默认最大误差 5 毫米。遇到超限检查日志和输入，不以放宽阈值代替修正。
- Unity 在 MotionCache/unity 中按项目、编辑器版本和验证脚本复用独立工程、Library 与验证代码。不同成品会重新启动批处理并采样，完全相同的已验收成品直接返回。不会改用户当前场景。记录的 seam_mm 只用于循环。status.delivery 内有 Source.blend、Reference.blend、Motion.fbx 与 .meta、Layers.txt、retarget.json、unity.csv、unity.log、unity.json。需要交付正式资源时显式设 publish 为 true，发布前填写 model、action、version、publishManifest，默认输出到外层 Assets/long/<模型名_动作名_版本数>。可用 publishRoot 指定其他模型目录。源文件和验证资料保留在 AI-work-pipeline。
- 对齐参考视频时添加 `"comparison":{"video":"clip.mp4","start":55,"roi":[[55,640,568,350],[151,710,459,360]]}`。start 为零基视频帧，roi 每项为源帧、中心 x/y、方形边长，缺省保留全画面。变速或断帧可传 sourceFrames 数组逐帧指定。status.comparison 是无声参考与回读 FBX 的正侧面视频，同目录 alignment.csv 为映射。它不等同于 Unity Game 窗口录制。改变镜头裁切只重做对比。发布、游戏控制器、武器、碰撞和实战场景验证按用户需求另行执行。

## 发布清单

publish 为 true 时提供 publishManifest 的绝对路径。清单在验收后生成，fbxSha256 必须与 status.delivery 中 Motion.fbx 一致。dependencies 列出运行时实际使用且已经验收的依赖，含原始文件、目标相对路径、文件和 .meta 的 SHA256。仅动画且无外部依赖时使用空数组。材质、纹理及预制体需在测试工程中检查引用完整性后列入。现有 Unity 资产 GUID 冲突会阻止发布，需先整理引用。发布器不自动制作或绑定材质。

```json
{"fbxSha256":"实际文件的 SHA256","floor_mm":0,"dependencies":[]}
```

依赖项格式为 `{"path":"素材/材质.mat","destination":"Materials/角色.mat","sha256":"文件哈希","metaSha256":"元数据哈希"}`。path 相对清单目录。发布器检查文件哈希及动画验证结果，目标版本已存在时停止。FPS-demo 同时存在内层 Unity 工程目录，外层 Assets/long 需要由项目资源导入流程接入内层工程。
