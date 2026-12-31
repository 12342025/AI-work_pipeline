"""Read-only Blender scene audit. Optional JSON list of explicit object or hierarchy pairs."""
import bpy, sys, json
from pathlib import Path
from mathutils.bvhtree import BVHTree
args=sys.argv[sys.argv.index("--")+1:]
scene=bpy.context.scene
deps=bpy.context.evaluated_depsgraph_get()
def meshes(root):
    return [o for o in [root,*root.children_recursive] if o.type=="MESH" and o.visible_get()]
def inspect(o):
    m=o.evaluated_get(deps).data
    m.calc_loop_triangles()
    uv=m.uv_layers.active
    return dict(name=o.name,triangles=len(m.loop_triangles),materials=[x.name if x else None for x in m.materials],
                uv=uv.name if uv else None,negative_transform=o.matrix_world.determinant()<0)
def tree(o):
    ob=o.evaluated_get(deps)
    m=ob.data
    return BVHTree.FromPolygons([ob.matrix_world@v.co for v in m.vertices],[p.vertices[:] for p in m.polygons])
sockets=[]
for o in scene.objects:
    if o.type=="EMPTY" and o.name.lower().startswith("socket_"):
        items=[inspect(c) for c in meshes(o)]
        sockets.append(dict(name=o.name,position=list(o.matrix_world.translation),scale=list(o.matrix_world.to_scale()),
                            triangles=sum(m["triangles"] for m in items),meshes=items))
pairs=[]
if len(args)>1:
    for a,b in json.loads(Path(args[1]).read_text("utf-8-sig")):
        x,y=[meshes(scene.objects[n]) for n in (a,b)]
        if not x or not y or set(x)&set(y):raise ValueError("Need separate visible mesh groups")
        tx,ty=[[(o.name,tree(o)) for o in group] for group in (x,y)]
        hits=[]
        for i,u in tx:
            for j,v in ty:
                count=len(u.overlap(v))
                if count:hits.append([i,j,count])
        pairs.append(dict(groups=[a,b],surface_candidates=hits))
report=dict(blend=bpy.data.filepath,frame=scene.frame_current,sockets=sockets,pairs=pairs)
Path(args[0]).write_text(json.dumps(report,ensure_ascii=False,indent=2),"utf8")
print("Audited sockets",len(sockets),"pairs",len(pairs))
