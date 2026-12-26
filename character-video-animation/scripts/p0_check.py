import bpy,json,sys
from mathutils import Vector
d=json.load(open(sys.argv[-1]))
bones=bpy.data.objects['P0_Reference'].pose.bones
err=0
for i,row in enumerate(d['frames'],1):
 bpy.context.scene.frame_set(i)
 for a,b in d['edges']:
  for name,p in [(a,bones[b].head),(b,bones[b].tail)]:
   x,y,z=row[name]
   err=max(err,(Vector((-x,-z,y))-p).length)
print('max error',err)
assert err<.0001
