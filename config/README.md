# Configuration

复制 `user-paths.template.yaml` 为 `user-paths.yaml`，填写本机路径。个人配置文件默认不提交 Git。环境变量 `BLENDER_EXE`、`BLENDER_PYTHON` 可覆盖 YAML 中的工具路径。路径解析由调用端完成；不要把 `${...}` 字符串直接传给不支持变量展开的程序。
