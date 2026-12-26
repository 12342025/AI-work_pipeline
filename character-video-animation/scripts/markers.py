"""Run in Blender with -- pose.json new.blend"""
import sys,json,bpy
from pathlib import Path
src,out=map(Path,sys.argv[sys.argv.index('--')+1:])
if out.exists():raise FileExistsError(out)
data=json.loads(src.read_text(encoding='utf8'))
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
fps=data['report']['fps']
scene.render.fps=round(fps)
scene.render.fps_base=round(fps)/fps
scene.frame_end=len(data['rows'])
for idx in [0,11,12,13,14,15,16,23,24,25,26,27,28,29,30,31,32]:
 obj=bpy.data.objects.new('Pose_%02d'%idx,None)
 scene.collection.objects.link(obj)
 obj.empty_display_type='SPHERE'
 obj.empty_display_size=.026
 for f,r in enumerate(data['rows'],1):
  p=r['points'][idx]
  ok=p is not None and p[-1]>=data['report']['threshold']
  obj.hide_viewport=not ok
  obj.keyframe_insert('hide_viewport',frame=f)
  if ok:
   obj.location=(p[2],p[4],-p[3])
   obj.keyframe_insert('location',frame=f)
scene.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=str(out.resolve()))
