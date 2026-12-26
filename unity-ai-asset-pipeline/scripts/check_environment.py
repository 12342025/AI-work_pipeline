import json, shutil, sys
print(json.dumps({"python":sys.version.split()[0],"executables":{n:shutil.which(n) for n in ("blender","Unity","Unity.exe","git","codex")},"note":"PATH only; MCP availability must be checked in Codex."},indent=2))
