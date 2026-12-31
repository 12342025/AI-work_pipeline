# 场景操作命令（桥接版本 0.18.1）

用以下方式发送表中的命令与 JSON 参数：

```powershell
node '<SKILL_DIR>/scripts/bridge.mjs' '<PROJECT>' TOOL 'JSON'
```

也可以使用原生 CLI：`unity-cli --project-path PROJECT --output json raw TOOL --json 'JSON'`。替换目录和命令占位符；命令名及 JSON 参数名保留英文，这是程序接口要求，与说明文档的语言无关。

| 命令 | 作用及参数示例 |
|---|---|
| `get_editor_state` | 获取编辑器状态：`{}` |
| `get_hierarchy` | 查询层级：`{"maxDepth":3,"maxObjects":100,"includeInactive":true,"includeComponents":true,"includeTransform":true}` |
| `find_gameobject` | 按名称精确查找：`{"name":"Cube","exactMatch":true}` |
| `create_gameobject` | 创建立方体：`{"name":"BridgeCube","primitiveType":"cube","position":{"x":0,"y":1,"z":0}}` |
| `modify_gameobject` | 修改位置：`{"path":"/BridgeCube","position":{"x":2,"y":1,"z":0}}` |
| `modify_gameobject` | 重命名并禁用：`{"path":"/BridgeCube","name":"RenamedCube","active":false}` |
| `modify_gameobject` | 移到场景根层级：`{"path":"/Parent/Cube","parentPath":""}` |
| `list_components` | 读取组件与属性：`{"gameObjectPath":"/BridgeCube","includeProperties":true}` |
| `get_component_types` | 查询可添加的组件类型：`{"search":"Rigidbody","onlyAddable":true}` |
| `add_component` | 添加刚体：`{"gameObjectPath":"/BridgeCube","componentType":"UnityEngine.Rigidbody"}` |
| `modify_component` | 修改刚体质量：`{"gameObjectPath":"/BridgeCube","componentType":"UnityEngine.Rigidbody","properties":{"mass":2}}` |
| `remove_component` | 删除指定组件：`{"gameObjectPath":"/BridgeCube","componentType":"UnityEngine.Rigidbody","componentIndex":0}` |
| `delete_gameobject` | 删除对象：`{"path":"/BridgeCube"}` |
| `save_scene` | 保存活动场景：`{}`；先确认活动场景路径 |
| `read_console` | 读取控制台；筛选参数先查询当前参数结构或处理器源码 |

## 参数中的关键区别

向量使用包含完整 `x`、`y`、`z` 的对象，不使用数组；缺失坐标轴会默认为零。`position` 和欧拉角 `rotation` 使用世界坐标，`scale` 使用局部缩放。更换父节点时保留世界位置。

`find_gameobject` 返回 `count` 和 `objects`，其中包含对象 ID、路径和 Transform。`get_hierarchy` 支持用 `rootPath` 限定查询子树。对象命令使用 `path`，组件命令使用 `gameObjectPath`，不要把实例 ID 当作路径参数。

## 修改任意组件字段

调用 `set_component_field` 前先查询参数结构。参数包括 `fieldPath`、`serializedPropertyPath`、`value`、`valueType`、`objectReference`、`componentIndex`、`scope`、`dryRun`、`createUndo`、`markSceneDirty`、`runtime` 及 Prefab 专用参数。

优先使用 `list_components` 读取真实组件类型和序列化属性。不要认为 Inspector 中显示的文字就是序列化字段路径。

## 验证和保存

每次修改后重新读取层级或组件。创建对象会使其被上游处理器选中。重命名或换父节点会改变路径；同名根节点、同名兄弟节点的路径不一定唯一，修改前应消除歧义。

Play Mode 下部分结构性操作被阻止。运行时修改需要显式的运行时参数，退出 Play Mode 后不一定保留。

保存使用 `scenePath`、`saveAs`；加载使用 `scenePath` 或 `sceneName` 及 `loadMode`。处理当前场景请求时，不要随意加载其他场景。连接脚本调用 `list_tools` 只能获取自定义工具；内置工具应查原生 CLI 参数结构或源码。
