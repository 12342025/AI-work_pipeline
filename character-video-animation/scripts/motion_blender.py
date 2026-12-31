"""Background rig probe / clip extraction / Dragon control-rig export."""
import bpy as B, sys, json
from pathlib import Path
from mathutils import Vector as V, Matrix as M
import numpy as np

op,config=sys.argv[sys.argv.index('--')+1:]
cfg=json.loads(Path(config).read_text(encoding='utf-8'))
S=B.context.scene
out=Path(config).parent
def save(name,d):
 (out/name).write_text(json.dumps(d,ensure_ascii=False,allow_nan=False),encoding='utf-8')
def p0(v):return [-v.x,v.z,-v.y]
def world(v):return V((-v[0],-v[2],v[1]))
names={'Root':'root.x','Chest':'spine_03.x','Head':'head.x'}
controls={'Root':'c_root_master.x'}
for s in 'LR':
 k='.'+s.lower()
 for j,b in zip(['Hip','Knee','Ankle','Toe','Shoulder','Elbow','Wrist'],['thigh','leg_stretch','foot','toes_01','arm','forearm_stretch','hand']):
  names[s+j]=b+k
 for key,b in zip(['Ankle','Knee','Wrist','Elbow'],['c_foot_ik','c_leg_pole','c_hand_ik','c_arms_pole']):
  controls[s+key]=b+k
names.update(cfg.get('mapping',{}))
controls.update(cfg.get('controls',{}))
a,=[o for o in S.objects if o.type=='ARMATURE' and all(v in o.pose.bones for v in names.values()) and (not cfg.get('armature') or o.name==cfg['armature'])]
P=a.pose.bones
meshes=[o for o in S.objects if o.type=='MESH' and not o.name.startswith('cs')]
def pose():return {j:p0(a.matrix_world@P[b].head) for j,b in names.items()}
def schema():
 return {b.name:[b.parent.name if b.parent else '',list(map(list,b.matrix_local)),b.use_deform] for b in a.data.bones}
if op=='probe':
 valid={k:v for k,v in controls.items() if v in P}
 info={n:{'rest':list(map(list,P[n].bone.matrix_local)),'constraints':[[c.type,c.mute] for c in P[n].constraints]} for n in valid.values()}
 save('profile.json',dict(armature=a.name,mapping=names,controls=valid,controlInfo=info,ik=cfg['ik'],bones=schema(),rest=pose(),
  meshes=[(o.name,len(o.vertex_groups),len(o.data.vertices)) for o in meshes],blender=B.app.version_string,unit=S.unit_settings.scale_length))
 sys.exit(0)
if schema()!=cfg['bones']:raise ValueError('Action source and cached character differ in hierarchy or rest pose')
first,last=cfg.get('range',[S.frame_start,S.frame_end])
if not S.frame_start<=first<=last<=S.frame_end:raise ValueError('source range outside timeline')
if op=='read':
 rows=[]
 for f in range(first,last+1):
  S.frame_set(f);rows.append(pose())
 save('input.json',dict(mapping=names,fps=S.render.fps/S.render.fps_base,frames=rows,first=first))
 sys.exit(0)
if op!='export':raise ValueError(op)
if set(controls)!=set(cfg['controls']) or 'c_traj' not in P or a.name!='we long':
 raise ValueError('The included mesh exporter supports the Dragon V11 control rig only')
if any(abs(a.matrix_world[i][j]-float(i==j))>1e-5 for i in range(4) for j in range(4)):
 raise ValueError('Unexpected armature transform')
sol=json.loads(Path(cfg['solved']).read_text(encoding='utf8'))
if len(sol['frames'])!=last-first+1 or abs(sol['fps']-S.render.fps/S.render.fps_base)>.001:
 raise ValueError('Mismatch between reviewed track and Blender action')
name=cfg['clip']
S.frame_start=first;S.frame_end=last
S.frame_set(first)
# Accessories need bind-space vertices even if a clip starts in a seated pose.
armatures=[(arm,arm.pose_position) for arm in B.data.armatures]
for arm,_ in armatures:arm.pose_position='REST'
B.context.view_layer.update()
dg=B.context.evaluated_depsgraph_get()
extras=[]
for o in meshes:
 if o.parent!=a:
  ev=o.evaluated_get(dg)
  me=B.data.meshes.new_from_object(ev,preserve_all_data_layers=True,depsgraph=dg)
  me.transform(ev.matrix_world)
  extras.append((o,me))
for arm,state in armatures:arm.pose_position=state
B.context.view_layer.update()
# Sample before keying so new keys cannot contaminate unedited neighbours.
def ctrl(j):return P[controls[j]]
def vec(row,j):return world(row[j])
def setpos(j,pos,f):
 b=ctrl(j);mat=b.matrix.copy();mat.translation=pos
 b.matrix=mat
 b.keyframe_insert('location',frame=f)
rows=[]
for f in range(first,last+1):
 S.frame_set(f);rows.append(pose())
diffs=[{j:(vec(solrow,j)-vec(row,j)).length for j in names} for row,solrow in zip(rows,sol['frames'])]
affected=[i for i,d in enumerate(diffs) if any(d[j]>.0002 for j in controls) or max(d['LToe'],d['RToe'])>.0002]
# Pin the control positions on the one-frame halo. Rotations and finger curves stay authored.
halo=sorted({j for i in affected for j in (i-1,i,i+1) if 0<=j<len(rows)})
for i in halo:
 S.frame_set(first+i)
 for b in controls.values():P[b].keyframe_insert('location',frame=first+i)
 for s in 'LR':
  foot=ctrl(s+'Ankle')
  foot.keyframe_insert('rotation_quaternion' if foot.rotation_mode=='QUATERNION' else 'rotation_euler',frame=first+i)
for i in affected:
 f=first+i;S.frame_set(f);row=sol['frames'][i]
 if diffs[i]['Root']>.0002:
  b=ctrl('Root');setpos('Root',b.head+vec(row,'Root')-vec(rows[i],'Root'),f)
  B.context.view_layer.update()
 for s in 'LR':
  for start,mid,end in [('Hip','Knee','Ankle'),('Shoulder','Elbow','Wrist')]:
   j,k,l=s+start,s+mid,s+end
   if max(diffs[i][x] for x in ('Root',k,l))<=.0002:continue
   target=vec(row,l)
   setpos(l,target,f)
   B.context.view_layer.update()
   bend=vec(row,k)
   setpos(k,bend+(bend-(vec(row,j)+target)*.5)*2,f)
  if diffs[i][s+'Toe']>.0002:
   B.context.view_layer.update()
   ankle=s+'Ankle';toe=s+'Toe';foot=ctrl(ankle)
   current=P[names[toe]].head-P[names[ankle]].head
   corr=current.rotation_difference(vec(row,toe)-vec(row,ankle)).to_matrix()
   mat=foot.matrix.copy()
   rot=(corr@mat.to_3x3()).to_4x4()
   rot.translation=mat.translation
   prior=foot.rotation_quaternion.copy()
   foot.matrix=rot
   if foot.rotation_quaternion.dot(prior)<0:foot.rotation_quaternion.negate()
   foot.keyframe_insert('rotation_quaternion' if foot.rotation_mode=='QUATERNION' else 'rotation_euler',frame=f)
 B.context.view_layer.update()
residual={}
for i,row in enumerate(sol['frames']):
 S.frame_set(first+i);actual=pose()
 for j in names:
  residual[j]=max(residual.get(j,0),1000*(vec(actual,j)-vec(row,j)).length)
save('retarget.json',dict(edited=[i+1 for i in affected],max_mm=residual))
S.frame_set(first)
B.context.preferences.filepaths.save_version=0
B.ops.file.make_paths_absolute()
B.ops.wm.save_as_mainfile(filepath=str(out/'Source.blend'),relative_remap=False)
out=str(out)
# sample evaluated matrices
bones=[b.name for b in a.data.bones if b.use_deform]
parents={}
for j in bones:
 k=j[-2:];n=j[:-2]
 parent={'root':'Travel','spine_01':'root.x','spine_02':'spine_01.x','spine_03':'spine_02.x','neck':'spine_03.x','head':'neck.x','shoulder':'spine_03.x','thigh_twist':'root.x'}.get(n)
 if not parent:
  parent={'thigh_stretch':'thigh_twist','leg_stretch':'thigh_stretch','leg_twist':'leg_stretch','foot':'leg_stretch','toes_01':'foot','c_arm_twist_offset':'shoulder','arm_stretch':'c_arm_twist_offset','forearm_stretch':'arm_stretch','forearm_twist':'forearm_stretch','hand':'forearm_stretch'}.get(n,'hand')+k
 parents[j]=parent
lower={'Travel','root.x'}|{n for n in bones if n.startswith(('leg_','thigh_','foot.','toes_'))}
track=[]

for f in range(first,last+1):
 S.frame_set(f)
 m={n:P[n].matrix.copy() for n in bones}
 m['Travel']=M.Translation(P['c_traj'].matrix.translation-P['c_traj'].bone.head_local)
 track.append(m)
np.save(out+'/targets.npy',np.array([[tuple(m[n].translation) for n in ['head.x','root.x','hand.l','hand.r','leg_stretch.l','leg_stretch.r','foot.l','foot.r','spine_03.x']] for m in track]))
S.frame_start=1;S.frame_end=len(track);S.frame_set(1)
for o,me in extras:
 o.parent=None;o.constraints.clear();o.modifiers.clear();o.data=me;o.matrix_world=M.Identity(4);o.vertex_groups.clear()
 j='head.x' if o.name.startswith('ye') or o.name.endswith('.004') else 'root.x' if o.name.endswith('.125') else 'spine_01.x' if o.name=='qian 4' else 'spine_02.x'
 o.vertex_groups.new(name=j).add(list(range(len(me.vertices))),1,'REPLACE')
 o.parent=a;o.matrix_parent_inverse=M.Identity(4);o.modifiers.new('Skin','ARMATURE').object=a
a.animation_data_clear();a.data.animation_data_clear()
a.parent=None;a.matrix_world=M.Identity(4)
for b in P:
 [b.constraints.remove(c) for c in list(b.constraints)];b.matrix_basis=M.Identity(4)
B.context.view_layer.objects.active=a
a.select_set(True)
B.ops.object.mode_set(mode='EDIT')
E=a.data.edit_bones
for b in list(E):
 b.use_connect=False;b.parent=None
 if b.name not in bones:E.remove(b)
root=E.new('Travel');root.head=(0,0,0);root.tail=(0,0,.14)
for j,p in parents.items():
 E[j].parent=E[p];E[j].inherit_scale='FULL';E[j].use_inherit_rotation=True;E[j].use_local_location=True
B.ops.object.mode_set(mode='OBJECT')
P=a.pose.bones
B.ops.object.select_all(action='DESELECT')
for o in [a]+meshes:o.select_set(True)
a.animation_data_clear()
for b in P:b.matrix_basis=M.Identity(4)
prev={}
for f,m in enumerate(track,1):
 for b in P:
  j=b.name
  mat=m[j]
  if b.parent:
   p=b.parent;mat=p.bone.matrix_local@m[p.name].inverted()@mat
  b.rotation_mode='QUATERNION'
  b.matrix_basis=b.bone.matrix_local.inverted()@mat
  q=b.rotation_quaternion.copy()
  if j in prev and prev[j].dot(q)<0:q.negate()
  prev[j]=q;b.rotation_quaternion=q
  for prop in ['location','rotation_quaternion','scale']:b.keyframe_insert(prop,frame=f)
act=a.animation_data.action;act.name=name;act.use_fake_user=True
S.frame_set(1)
B.ops.export_scene.fbx(filepath=out+'/Motion.fbx',use_selection=True,add_leaf_bones=False,bake_anim_use_all_actions=False,bake_anim_use_nla_strips=False,bake_anim_simplify_factor=0,apply_scale_options='FBX_SCALE_UNITS',path_mode='RELATIVE',bake_anim_use_all_bones=False,bake_anim_force_startend_keying=False)
with open(out+'/Layers.txt','w') as fp:
 for b in P:print('Lower' if b.name in lower else 'Upper','/'.join([p.name for p in reversed(b.parent_recursive)]+[b.name]),file=fp)
print(len(P))
