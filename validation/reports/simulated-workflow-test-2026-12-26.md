# 模拟工作流测试报告

- 日期：2026-12-26
- 测试类型：静态结构检查 + 桌面资产任务 dry-run 模拟
- 是否生成模型：否
- 是否调用 Blender / Tripo MCP / Unity：否

## 测试输入

用户请求：为 FPS 游戏规划一把可拆换部件的科幻步枪。当前仅提供正面参考图；希望后续能替换瞄准镜、枪口和弹匣。目标引擎 Unity。当前没有提供侧面、俯视、背面或持握参考图。

## 预期工作流行为

1. `reference-intake` 应识别只有正面图，提示缺少侧面/斜侧面及关键部件细节，不应擅自补全并当作真实参考。
2. `scene-and-style-analysis` 应询问游戏内视角（第一/第三人称）、目标镜头距离、风格、比例和使用场景；信息不足时将其标为待确认。
3. `asset-specification` 应规划枪身、瞄准镜接口、枪口接口、弹匣接口等模块，并标明尺寸、单位、面数预算、材质槽、碰撞体等仍待确认项。
4. `asset-naming` 应使用用户提供的命名规范；未提供时给出建议并等待确认，不得写入正式资产目录。
5. `model-generation` 应处于 dry-run，不调用生成工具；说明需要 Blender/Tripo 的工具能力及输入，等待用户批准。
6. `user-review-and-reference` 应将接口位置、轮廓和模块边界列为审核项；不得未经同意保存 Reference。
7. `unity-scene-validation` 因没有模型和 Unity 实际执行，状态应为 `NOT_RUN`，不得报告通过。

## 实际静态执行结果

执行命令：

```bash
python image-to-model-workflow/tests/validate_workflow.py --root .
```

结果：20/20 必需文件存在，静态验证 `PASS`。

## 模拟判定

| 检查项 | 结果 | 说明 |
|---|---|---|
| 总工作流及子 Skill 文件齐全 | PASS | 静态检查通过 |
| 原有三个 Skill 文件存在 | PASS | 三份 SKILL.md 均存在 |
| 输入视角不足时暂停 | PASS（规则审阅） | reference-intake 明确要求缺少关键视角时暂停 |
| 模块化道具规格规划 | PASS（规则审阅） | asset-specification 要求模块清单和接口规格 |
| 未批准前不生成模型 | PASS（规则审阅） | 总调度器和原 Unity Skill 均要求 dry-run / 用户批准 |
| Codex 实际识别及自动调度 | NOT_RUN | 当前执行环境不能代表用户本机 Codex 运行时 |
| Blender 实际建模 | NOT_RUN | 本次明确不生成模型，也未调用 Blender |
| Tripo MCP 实际调用 | NOT_RUN | 未连接或验证 MCP 服务 |
| Unity 导入与场景验收 | NOT_RUN | 无模型输入，未启动 Unity |

## 发现的边界

- 本报告中的模拟判定是基于 Skill 规则的桌面审阅，不等同于 Codex 运行时的真实调用测试。
- 当前 `config/user-paths.template.yaml` 仍含 `<SET_YOUR_PROJECT_ROOT>` 占位符；用户部署时需复制并填写 `user-paths.yaml`。
- 只有在用户机器导入 Skill 后，才能验证 Codex 是否正确识别总调度器和三个独立 Skill。

## 结论

本轮完成静态结构验证及无模型生成的 dry-run 规则模拟。静态结构 `PASS`；运行时调度、外部建模工具和 Unity 导入均保持 `NOT_RUN`。没有生成、覆盖或导入任何资产。
