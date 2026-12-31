"""Local pose editor. python p0.py input.json plan.json new_directory"""
import json,sys,csv
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'pose_env'))
import numpy as np,cv2 as cv
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def norm(v):return np.linalg.norm(v,axis=-1)
def unit(v):
 if norm(v)<1e-8:raise ValueError('zero bone or undefined pole')
 return v/norm(v)
def ik(a,p,target,l,r,limit,pole):
 v=target-a
 u=unit(v)
 dist=np.clip(norm(v),np.sqrt(l*l+r*r+2*l*r*np.cos(np.deg2rad(limit))),l+r-1e-7)
 x=(dist**2+l*l-r*r)/(2*dist)
 h=p-a
 if pole is not None:h=np.array(pole,float)
 h=h-u*(h@u)
 if norm(h)<1e-6:
  h=np.eye(3)[np.argmin(abs(u))]
  h-=u*(h@u)
 return a+x*u+np.sqrt(max(0,l*l-x*x))*unit(h),a+dist*u
import argparse,hashlib
cli=argparse.ArgumentParser()
for arg in ('src','plan','out'):cli.add_argument(arg,type=Path)
cli.add_argument('--parent',type=Path)
cli.add_argument('--context',type=int,default=6)
args=cli.parse_args()
src,plan,out=args.src,args.plan,args.out
if args.context<0:raise ValueError('negative context')
raw=read(src);cfg=read(plan)
fps=raw['report']['fps'] if 'rows' in raw else raw['fps']
sides='LR'
chains=[(s+a,s+b,s+c) for s in sides for a,b,c in [('Hip','Knee','Ankle'),('Shoulder','Elbow','Wrist')]]
edges=[('Root','Chest'),('Chest','Head')]
for s in sides:
 edges.extend([('Root',s+'Hip'),('Chest',s+'Shoulder')])
for a,b,c in chains:edges.extend([(a,b),(b,c)])
edges.extend([(s+'Ankle',s+'Toe') for s in sides])
names=['Root']+[b for a,b in edges]
if 'rows' in raw:
 rows=raw['rows']
 # Capture lacks global translation. Convert only complete, reviewed tracks.
 ids=[0,11,12,13,14,15,16,23,24,25,26,27,28,31,32]
 bad=[r['frame'] for r in rows if any(not r['points'][i] or r['points'][i][-1]<raw.get('report',{}).get('threshold',.55) for i in ids)]
 if bad:raise ValueError('Review missing points or map Blender rig first: '+str(bad[:20]))
 roots=cfg['roots']
 if len(roots)!=len(rows):raise ValueError('one root translation per frame')
 raw['frames']=[]
 for row,root in zip(rows,roots):
  p={j:np.array(row['points'][i][2:5])*cfg['axes']+root for j,i in zip(['Head','LShoulder','RShoulder','LElbow','RElbow','LWrist','RWrist','LHip','RHip','LKnee','RKnee','LAnkle','RAnkle','LToe','RToe'],ids)}
  p['Root']=(p['LHip']+p['RHip'])/2;p['Chest']=(p['LShoulder']+p['RShoulder'])/2
  raw['frames'].append(p)
F=raw['frames'];N=len(F)
P={j:np.array([f[j] for f in F],float) for j in names}
if not N or fps<=0 or any(v.shape!=(N,3) or not np.isfinite(v).all() for v in P.values()):raise ValueError('invalid input')
length={b:float(np.median(norm(P[b]-P[a]))) for a,b in edges}
length.update(cfg.get('lengths',{}))
if min(length.values())<=0:raise ValueError('invalid lengths')
ground=cfg.get('ground',0)
locks={};suggest={}
for s in sides:
 ankle=P[s+'Ankle'];toe=P[s+'Toe']
 speed=norm(np.diff(ankle,axis=0,prepend=ankle[:1]))*fps
 near=(ankle[:,1]-ground<cfg.get('height',.15))&(speed<cfg.get('speed',.38))
 runs=np.flatnonzero(np.diff(np.r_[False,near,False])).reshape(-1,2)
 suggest[s]=[[int(i+1),int(k),'flat'] for i,k in runs if k-i>=3]
 for i,k,kind in cfg.get('contacts',{}).get(s,suggest[s]):
  if not 1<=i<=k<=N or kind not in ['flat','toe']:raise ValueError('contact')
  j=s+('Toe' if kind=='toe' else 'Ankle')
  pin=P[j][i-1].copy();pin[1]=ground+cfg.get(kind+'Height',.049 if kind=='toe' else .125)
  for t in range(i-1,k):
   if (s,t) in locks:raise ValueError('overlap')
   locks[s,t]=(kind,pin,i-1)
if not cfg.get('phases'):
 phases={};prev=None
 vy=np.gradient(P['Root'][:,1])*fps if N>1 else [0]
 for t in range(N):
  feet=''.join(s for s in sides if (s,t) in locks)
  state='Support'+feet if feet else ('Rise' if vy[t]>.12 else 'Fall' if vy[t]<-.12 else 'Apex')
  if state!=prev:
   key=state+'_'+str(t+1);phases[key]=[t+1,t+1]
  phases[key][1]=t+1;prev=state
 cfg['phases']=phases
phases=cfg['phases']
labels=['']*N
for name,(start,end) in phases.items():
 if not 1<=start<=end<=N or any(labels[start-1:end]):raise ValueError(name)
 labels[start-1:end]=[name]*(end-start+1)
if not all(labels):raise ValueError('phase gap')
def solve(points,indices,result,audit):
 for t in indices:
  q={j:p[t].copy() for j,p in points.items()}
  for a,b in edges[:6]:q[b]=q[a]+length[b]*unit(points[b][t]-points[a][t])
  rows=[]
  for a,b,c in chains:
   s=c[0];leg=c.endswith('Ankle')
   goal=q[c].copy();kind='free'
   if leg:
    toe=s+'Toe'
    vec=length[toe]*unit(q[toe]-goal)
    if (s,t) in locks:
     kind,pin,k=locks[s,t]
     if kind=='flat':
      goal=pin
      vec=length[toe]*unit(P[toe][k]-P[c][k])
     else:goal=pin-vec
   q[b],q[c]=ik(q[a],q[b],goal,length[b],length[c],cfg.get('kneeMax',155) if leg else cfg.get('elbowMax',160),cfg.get('poles',{}).get(b))
   if leg:q[toe]=q[c]+vec
   rows.append([t+1,labels[t],c,kind,float(norm(goal-q[c])*1000)])
  result[t]={j:q[j].tolist() for j in names}
  audit[t]=rows
Q={k:v.copy() for k,v in P.items()}
mask=np.zeros(N,bool)
for e in cfg.get('edits',[]):
 i,k=phases[e['phase']] if 'phase' in e else e['range']
 if not 1<=i<=k<=N:raise ValueError('range')
 j=e['joint']
 if j not in ['Root']+[x for chain in chains for x in chain[1:]]:raise ValueError(j)
 fade=e.get('fade',3)
 if fade<0 or np.shape(e['delta'])!=(3,) or not np.isfinite(e['delta']).all():raise ValueError('edit')
 for t in range(i-1,k):
  if j.endswith('Ankle') and (j[0],t) in locks:raise ValueError('locked '+j)
  w=min(1,(t-i+2)/(fade+1),(k-t)/(fade+1))
  delta=np.asarray(e['delta'])*w*w*(3-2*w)
  for key in names if j=='Root' else ([j,j[0]+'Toe'] if j.endswith('Ankle') else [j]):Q[key][t]+=delta
  mask[t]=True
# The current solver is frame-local. Include contact anchor and unedited inputs
# in dependency checks. Never interpolate or trim the original edit envelope.
def digest(value):
 return hashlib.sha256(json.dumps(value,sort_keys=True,allow_nan=False).encode()).hexdigest()
fixed=digest([raw, {k:v for k,v in cfg.items() if k not in ('edits','phases','contacts','stills','tolerance_mm')},length])
def signature(t):
 return digest([[locks[s,t][0],locks[s,t][2]] if (s,t) in locks else None for s in sides])
contact=[signature(t) for t in range(N)]
inputs=[hashlib.sha256(np.array([Q[j][t] for j in names]).tobytes()).hexdigest() for t in range(N)]
all_ids=list(range(N))
base=[None]*N
frames=[None]*N
rows=[None]*N
dirty=all_ids
base_dirty=all_ids
old=None
if args.parent:
 old=read(args.parent/'state.json')
 if fixed!=old['fixed']:raise ValueError('Input or IK changed. Start a new preview.')
 base=old['base']
 rows=old['rows']
 frames=read(args.parent/'solved.json')['frames']
 base_dirty=[t for t in all_ids if contact[t]!=old['contact'][t]]
 dirty=sorted(set(base_dirty)|{t for t in all_ids if inputs[t]!=old['inputs'][t]})
before=frames.copy() if old else base
solve(P,base_dirty,base,[None]*N if old or mask.any() else rows)
if old or mask.any():solve(Q,dirty,frames,rows)
else:
 # One solve for an unedited initial preview, including audit rows.
 frames=base.copy()
for t in all_ids:
 for row in rows[t]:row[1]=labels[t]
audit=[r for group in rows for r in group]
changed=[i+1 for i in range(N) if frames[i]!=base[i]]
if any(not mask[i-1] for i in changed):raise RuntimeError('outside edit')
err=max(abs(norm(np.subtract(f[a],f[b]))-length[b]) for f in frames for a,b in edges)
report=dict(changed=changed,locked_error_mm=max([r[-1] for r in audit if r[3]!='free'] or [0]),max_reach_error_mm=max(r[-1] for r in audit),bone_error_mm=err*1000,suggested=suggest,lengths=length)
report['review']=[r[:4] for r in audit if r[-1]>cfg.get('tolerance_mm',5)]
focus=dirty if old else all_ids
if old:
 focus=sorted(set(focus)|{t for t in all_ids if labels[t]!=old['labels'][t] or bool(mask[t])!=old['mask'][t]}|{i-1 for i in cfg.get('stills',[]) if 1<=i<=N})
render=sorted({v for t in focus for v in range(max(0,t-args.context),min(N,t+args.context+1))}) if old else all_ids
if not render:render=[0]
report.update(recomputed=[t+1 for t in dirty],reused=N-len(dirty),preview_frames=[t+1 for t in render],
              previous_changed=[t+1 for t in dirty if before[t]!=frames[t]])
out.mkdir(parents=True,exist_ok=False)
(out/'state.json').write_text(json.dumps(dict(fixed=fixed,base=base,rows=rows,inputs=inputs,
 contact=contact,labels=labels,mask=mask.tolist()),allow_nan=False),encoding='utf8')
for key,val in [('solved',dict(fps=fps,frames=frames,edges=edges)),('plan',cfg),('report',report)]:
 (out/(key+'.json')).write_text(json.dumps(val,indent=1,allow_nan=False),encoding='utf8')
with (out/'audit.csv').open('w',encoding='utf-8-sig',newline='') as h:
 w=csv.writer(h);w.writerow(['frame','phase','end','contact','residual_mm']);w.writerows(audit)
video=cv.VideoWriter(str(out/'preview.mp4'),cv.VideoWriter_fourcc(*'mp4v'),fps,(1200,600))
if not video.isOpened():raise RuntimeError('video encoder')
scale=440/max(2,max(f['Head'][1]-ground for f in frames))
for t in render:
 f=frames[t]
 img=np.full((600,1200,3),(33,25,19),np.uint8)
 def text(x,y,s,c=(235,230,223)):cv.putText(img,s,(x,y),0,.55,c,1,cv.LINE_AA)
 text(18,28,f'{t+1:03d} / {N}   {labels[t]}   {t/fps:.3f}s')
 text(680,28,'L cyan    R orange    gray = before edit')
 for col,(axis,sign,title) in enumerate([(0,-1,'FRONT'),(2,1,'SIDE  >'),(0,1,'BACK')]):
  x=200+400*col
  def xy(p):return int(x+sign*(p[axis]-f['Root'][axis])*scale),int(525-(p[1]-ground)*scale)
  text(x-40,62,title)
  cv.line(img,(x-195,525),(x+195,525),(90,90,90),1)
  for s,color in [('L',(212,207,36)),('R',(65,153,251))]:
   for u in range(max(1,t-10),t+1):cv.line(img,xy(frames[u-1][s+'Ankle']),xy(frames[u][s+'Ankle']),tuple(v//2 for v in color),2,cv.LINE_AA)
  for ghost,row in [(True,before[t]),(False,f)]:
   for a,b in edges:
    color=(99,89,80) if ghost else (212,207,36) if b.startswith('L') else (65,153,251) if b.startswith('R') else (220,220,220)
    cv.line(img,xy(row[a]),xy(row[b]),color,2 if ghost else 5,cv.LINE_AA)
    if not ghost:cv.circle(img,xy(row[b]),6,color,-1,cv.LINE_AA)
  cv.circle(img,xy(f['Head']),18,(220,220,220),2)
 for s,x in [('L',18),('R',240)]:text(x,570,s+'  '+locks.get((s,t),('free',))[0])
 text(520,570,'EDIT' if mask[t] else 'BASE')
 text(740,570,'IK residual %.1f mm'%max(r[-1] for r in audit[t*4:t*4+4]))
 video.write(img)
 if t==render[0] or (old and t in focus and t-1 not in focus) or labels[t]!=labels[t-1] or t+1 in cfg.get('stills',[]):cv.imwrite(str(out/f'{t+1:04}.jpg'),img)
video.release()
print('frames',N,'solved',len(dirty),'lock mm',report['locked_error_mm'],'review',len(report['review']))
