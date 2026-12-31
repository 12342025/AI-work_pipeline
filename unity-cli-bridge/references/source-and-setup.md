# 源码分析与接入说明

本次分析的本地源码位于 `Library/PackageCache/unity-cli-workspace@7f45d7aec2a8`，版本 0.18.1。它是采用 MIT 许可证的第三方 akiojin/unity-cli 仓库，不是 Unity Technologies 的 Pipeline 产品。附带连接脚本依据协议独立实现，没有复制上游源码。

## 修正包导入

仓库根目录的包名为 `unity-cli-workspace`，它是开发工作区。直接导入整个 Git 仓库，会将嵌套示例工程带入 Unity 编译范围，而且根包未声明真正桥接包需要的依赖。应改为导入桥接子目录：

```json
"com.akiojin.unity-cli-bridge": "https://github.com/akiojin/unity-cli.git?path=UnityCliBridge/Packages/unity-cli-bridge#7f45d7aec2a866abda88ba3768bf4057c5f23053"
```

替换时删除错误的 `unity-cli-workspace` 依赖，保留无关条目。正确的桥接包声明 Newtonsoft JSON 3.2.1、Test Framework 1.1.33、Input System 1.14.2、uGUI 1.0.0 依赖版本。让 Unity 结合项目已有版本解析，遇到实际导入或编译错误再处理，不要直接降级项目依赖。

等待包导入及编译完成。实时命令需要已运行的 Unity 编辑器；批处理、资源导入工作进程会跳过监听器启动。不要为已打开的项目启动第二个编辑器实例。

初次检查时，项目使用 Unity 6000.3.26f1、Input System 1.20.0、uGUI 2.0.0；当时没有找到 `unity-cli` 可执行文件或编辑器发现记录。这是初次检查结果，不代表之后的实时状态。原生 CLI 的安装是可选独立步骤，附带连接脚本不依赖它。

## 源码结构

下列路径相对于上游仓库根目录，`...` 表示 `UnityCliBridge/Packages/unity-cli-bridge`：

| 源码位置 | 作用 |
|---|---|
| `src/unity/transport.rs` | Rust 客户端连接、消息帧编码、响应格式归一化 |
| `src/core/editor_discovery.rs` | 按项目发现编辑器实例 |
| `src/cli.rs`、`src/tooling/` | CLI 参数和内置工具参数目录 |
| `.../Editor/Core/UnityCliBridgeHost.cs` | TCP 监听、接收缓冲、认证、主线程调度 |
| `.../Editor/Core/EditorLockfile.cs` | 每个进程的私有发现文件，每 5 秒更新心跳 |
| `.../Editor/Core/BridgeAuthentication.cs` | 随机令牌与认证检查 |
| `.../Editor/Core/BridgeCommandRouter.cs` | 将工具名路由到对应处理器 |
| `.../Editor/Handlers/GameObjectHandler.cs` | 层级查询和对象查找、创建、修改、删除 |
| `.../Editor/Handlers/ComponentHandler.cs` | 组件查询及序列化字段修改 |
| `.../Editor/Handlers/SceneHandler.cs` | 场景信息、加载与保存 |
| `.../Editor/Helpers/Response.cs` | 成功、错误响应及编辑器状态 |

## 通信协议

发现文件在 `$UNITY_CLI_EDITORS_DIR/<pid>.json`，未设置时使用 `~/.unity-cli/editors/<pid>.json`。版本 1 的记录包含 `pid`、`projectPath`、`host`、`port`、`state`、版本、心跳，以及私密的 `authToken`。配置端口被占用时服务端可能更换端口，因此以发现文件中的实际端口为准。不要将这些文件全文输出。

TCP 消息以 4 字节、大端、有符号正整数表示 UTF-8 数据长度，随后是 JSON `{id,type,params,authToken}`。响应使用相同的消息帧格式。

- 成功响应：`{id,status:"success",result,editorState,warnings?}`。
- 错误响应：`{id,status:"error",error,code,details?}`。
- 部分处理器把 `{error,code?}` 放在成功响应的 `result` 中，因此两层都必须检查。

附带脚本限制消息帧为 16 MiB，并校验请求与响应 ID。只连接从指定项目发现的本机回环地址。

使用本 skill 不需要再建 HTTP 服务或注册 MCP。如果用户明确需要 MCP，使用原生 CLI 的 `mcp` 入口并检查配置预览；附带 Node 脚本不是 MCP 服务端。
