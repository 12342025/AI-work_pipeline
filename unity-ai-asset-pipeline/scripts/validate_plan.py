import json,sys,re
from pathlib import Path
try:
 p=json.loads(Path(sys.argv[1]).read_text(encoding="utf-8-sig")); errors=[]
 if p.get("mode") not in ("dry-run","execute"): errors.append("invalid mode")
 if p.get("mode")=="execute" and p.get("approved_external_generation") is not True: errors.append("execution approval missing")
 assets=p.get("assets",[]); names=set()
 if not assets: errors.append("assets empty")
 for a in assets:
  n=a.get("name","")
  if not re.fullmatch(r"[A-Za-z0-9_-]+",n) or n.lower() in names: errors.append("invalid or duplicate name: "+n)
  names.add(n.lower())
  if a.get("method") not in ("whole","modular","procedural","reuse","manual"): errors.append(n+": invalid method")
  if type(a.get("triangle_budget")) is not int or a["triangle_budget"]<=0: errors.append(n+": invalid triangle budget")
  if a.get("texture_size") not in (256,512,1024,2048,4096,8192): errors.append(n+": invalid texture size")
 print(json.dumps({"valid":not errors,"errors":errors,"note":"Schema check only; does not verify references, approval or asset quality."},indent=2)); sys.exit(bool(errors))
except (OSError,ValueError,TypeError,KeyError,AttributeError,IndexError) as e:
 print(json.dumps({"valid":False,"error":str(e)})); sys.exit(1)
