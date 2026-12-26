"""Blender background bridge: -- read raw.json [mapping.json] | -- rig solved.json new.blend"""
import bpy,sys,json
from pathlib import Path
from mathutils import Vector
op,path,*args=sys.argv[sys.argv.index('--')+1:]
path=Path(path)
scene=bpy.context.scene
if op=='read':
 if path.exists():raise FileExistsError(path)
 names={'Root':'root.x','Chest':'spine_03.x','Head':'head.x'}
 for s in 'LR':
  for j,b in zip(['Hip','Knee','Ankle','Toe','Shoulder','Elbow','Wrist'],['thigh','leg_stretch','foot','toes_01','arm','forearm_stretch','hand']):
   names[s+j]=b+'.'+s.lower()
 if args:names=json.loads(Path(args[0]).read_text(encoding='utf-8-sig'))
 rig,=[a for a in scene.objects if a.type=='ARMATURE' and all(n in a.pose.bones for n in names.values())]
 frames=[]
 for f in range(scene.frame_start,scene.frame_end+1):
  scene.frame_set(f)
  row={}
  for j,b in names.items():
   x,y,z=rig.matrix_world@rig.pose.bones[b].head
   row[j]=[-x,z,-y]
  frames.append(row)
 path.write_text(json.dumps(dict(fps=scene.render.fps/scene.render.fps_base,frames=frames,mapping=names,first=scene.frame_start)),encoding='utf8')
elif op=='rig':
 out=Path(args[0])
 if out.exists():raise FileExistsError(out)
 data=json.loads(path.read_text())
 bpy.ops.wm.read_factory_settings(use_empty=True)
 scene=bpy.context.scene
 scene.frame_end=len(data['frames'])
 scene.render.fps=round(data['fps']);scene.render.fps_base=scene.render.fps/data['fps']
 bpy.ops.object.armature_add(enter_editmode=True)
 obj=bpy.context.object;obj.name='P0_Reference'
 bones=obj.data.edit_bones
 bones.remove(bones[0])
 def point(v):return Vector((-v[0],-v[2],v[1]))
 root=bones.new('Root')
 root.head=point(data['frames'][0]['Root'])
 root.tail=root.head+Vector((0,.09,0))
 for a,b in data['edges']:
  bone=bones.new(b)
  bone.head=point(data['frames'][0][a]);bone.tail=point(data['frames'][0][b])
  if a in bones:bone.parent=bones[a];bone.use_inherit_rotation=False
 bpy.ops.object.mode_set(mode='POSE')
 prev={}
 for i,row in enumerate(data['frames'],1):
  root=obj.pose.bones['Root']
  m=root.bone.matrix_local.copy()
  m.translation=point(row['Root'])
  root.matrix=m
  root.keyframe_insert('location',frame=i)
  bpy.context.view_layer.update()
  for a,b in data['edges']:
   bone=obj.pose.bones[b]
   m=bone.bone.matrix_local.copy()
   v=point(row[b])-point(row[a])
   mat=(m.to_3x3().col[1].rotation_difference(v)).to_matrix().to_4x4()@m
   mat.translation=point(row[a])
   bone.matrix=mat
   if b in prev and bone.rotation_quaternion.dot(prev[b])<0:bone.rotation_quaternion.negate()
   prev[b]=bone.rotation_quaternion.copy()
   for key in ('location','rotation_quaternion'):bone.keyframe_insert(key,frame=i)
   bpy.context.view_layer.update()
 bpy.ops.object.mode_set(mode='OBJECT')
 scene.frame_set(1)
 bpy.ops.wm.save_as_mainfile(filepath=str(out.resolve()))
else:raise ValueError(op)
