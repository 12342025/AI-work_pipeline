# Run inside Blender, not ordinary Python.
import bpy,sys,json
from pathlib import Path
p=Path(sys.argv[sys.argv.index("--")+1]).resolve()
bpy.ops.wm.read_factory_settings(use_empty=True)
if p.suffix.lower()==".fbx": bpy.ops.import_scene.fbx(filepath=str(p))
elif p.suffix.lower() in (".glb",".gltf"): bpy.ops.import_scene.gltf(filepath=str(p))
else: raise ValueError("Only FBX and glTF supported")
meshes=[]
for o in bpy.context.scene.objects:
 if o.type=="MESH":
  m=o.data; m.calc_loop_triangles(); meshes.append({"name":o.name,"vertices":len(m.vertices),"triangles":len(m.loop_triangles),"uv_layers":len(m.uv_layers)})
print("ASSET_REPORT "+json.dumps({"meshes":meshes,"triangles":sum(m["triangles"] for m in meshes),"armatures":sum(o.type=="ARMATURE" for o in bpy.context.scene.objects)}))
