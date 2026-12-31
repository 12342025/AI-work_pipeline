---
name: unity-cli-bridge
description: 通过 akiojin/unity-cli 的 TCP 桥接连接已打开的 Unity 编辑器，查询当前场景、修改 GameObject 和组件并验证结果。用于该桥接包的接入、连接排查及场景对象编辑，不适用于 Unity 官方 Pipeline CLI。
---

# Unity CLI 场景桥接

## 这份 skill 做什么

桥接负责让 Codex 读取 Unity 编辑器的实时状态，并执行场景操作，包括尚未保存的对象变化。项目代码和普通文件可以直接读取；了解当前场景、Play Mode 状态和执行对象修改时，使用桥接。

skill 是给 Codex 的操作说明，不是 Unity 插件本身。实际链路是：用户描述需求 → Codex 按本说明选择操作 → CLI 或附带连接脚本发送请求 → Unity 桥接插件执行 → Codex 回读结果。

复用现有 akiojin 桥接，不另建 Unity 服务端。分析基线：0.18.1，提交 7f45d7aec2a866abda88ba3768bf4057c5f23053。包声明支持 Unity 2022.3 及以上；本次检查的项目版本为 Unity 6000.3.26f1。这不是官方 `unity` CLI 或 `com.unity.pipeline`。

## 连接项目

每次任务都明确目标 Unity 项目路径，读取 `Packages/manifest.json` 和 `ProjectSettings/ProjectVersion.txt`。安装或修复时，查阅[源码分析与接入说明](references/source-and-setup.md)。

如果已安装 `unity-cli`，优先使用，并显式传入 `--project-path PROJECT --output json`。先执行 `system ping` 验证连接，再用 `tool schema TOOL` 查询参数结构、用 `raw TOOL --json JSON` 执行操作。不要把这些参数传给另一个名为 `unity` 的官方程序；避免修改持久化的活动实例选择。

如果未安装 CLI 可执行文件，使用附带的 Node.js 连接脚本，无须安装 npm 依赖：

```powershell
node '<SKILL_DIR>/scripts/bridge.mjs' '<PROJECT>' discover
node '<SKILL_DIR>/scripts/bridge.mjs' '<PROJECT>' ping
node '<SKILL_DIR>/scripts/bridge.mjs' '<PROJECT>' get_editor_state '{}'
```

将 `<SKILL_DIR>` 替换为本 skill 目录的绝对路径，`<PROJECT>` 替换为项目绝对路径。`discover` 只输出不含凭据的连接信息。脚本按规范化项目路径选中唯一的存活编辑器，内部读取认证令牌，通过 ping 核对目标项目后发送操作。

参数支持 `@绝对路径/payload.json`，可避免 PowerShell 中的 JSON 引号问题。如果 PATH 中没有 `node`，使用 Codex 附带的 Node 运行时。每次调用都会重新读取发现文件，以适应脚本重载后的端口或令牌变化。该脚本只实现桥接调用，不包含原 CLI 的安装、代码搜索、LSP 或 MCP 配置功能。

## 编辑当前场景

1. 确认项目身份、编辑器状态、编译是否完成，以及当前是普通场景还是 Prefab 编辑模式。常规编辑在 Edit Mode 下执行；不要擅自停止正在运行的游戏。
2. 先读取有范围限制的层级，再使用完整路径定位对象。结果截断时继续展开。同名兄弟对象、多个已加载场景中的同名根对象需要先消除歧义；上游路径查找可能返回第一个匹配项，不能猜测目标。
3. 常用参数见[场景操作命令](references/scene-commands.md)。其他操作应查询已安装 CLI 的参数结构，或读取当前包的处理器和命令目录源码。桥接端 `list_tools` 仅描述自定义工具，不是全部内置命令。
4. 只执行用户要求的修改，随后重新读取对象验证结果。重命名或更换父节点后，使用返回的新路径。除通信状态外，还检查嵌套的业务错误。连接脚本输出 `success`、`data`、`errors`、`warnings`、`editorState`；同时检查进程退出码和 `success`。
5. 告知用户对象的最终属性及场景是否已保存。用户要求保存，或交付持久化修改需要保存时，只保存相关场景；不要顺带保存无关场景或将 Prefab 实例覆盖应用到源资源。

编辑正在使用的 `.unity`、`.prefab`、`.asset` 时通过桥接操作，不要绕过正在运行的编辑器手改 YAML。组件字段操作可能包含 `dryRun`、`createUndo`、`markSceneDirty` 及 Prefab 作用域参数：先查询参数结构，场景修改选择场景作用域。

不要承诺所有上游操作都能可靠撤销：0.18.1 的 `ModifyGameObject` 在赋值之后才调用 Undo 记录。修改前读取受影响属性，修改后验证结果与持久化情况，不要仅依赖 Ctrl+Z。

超时或断线可能发生在修改已经执行之后。重试前先检查场景或任务状态，不自动重复创建、删除、保存、构建等操作。不要通过关闭认证解决连接问题，不要输出发现文件全文，也不要把令牌写入 skill 或配置。找不到实例通常与包导入错误、编译失败或桥接未运行有关。脚本域重载会更新令牌，待编译稳定后重新连接。
