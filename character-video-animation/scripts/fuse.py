"""Phase-aligned, uncalibrated pose suggestions for review."""
import sys,json,csv,argparse
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'pose_env'))
import cv2 as cv,numpy as np
ap=argparse.ArgumentParser()
ap.add_argument('config',type=Path)
ap.add_argument('out',type=Path)
args=ap.parse_args()
cfg=json.loads(args.config.read_text(encoding='utf-8-sig'))
views=[dict(v) for v in cfg['views']]
assert 2<=len(views)<=4 and len(set(v['name'] for v in views))==len(views)
out=args.out
out.mkdir(parents=True,exist_ok=False)
(out/'frames').mkdir()
colors=[(150,226,68),(95,185,255),(255,182,78),(238,122,223)]
core=[11,12,23,24]
bones=[(11,13,.29),(12,14,.29),(13,15,.25),(14,16,.25),(23,25,.43),(24,26,.43),(25,27,.42),(26,28,.42),(27,29,.09),(28,30,.09),(27,31,.18),(28,32,.18)]
ids=core+[j for _,j,_ in bones]
for v in views:
 path=args.config.parent/v['path']
 data=json.loads((path/'pose.json').read_text(encoding='utf8'))
 rows=data['rows']
 a=v['anchors']
 if len(a)!=len(cfg['events']) or len(a)<2 or min(np.diff(a))<=0 or not rows[0]['frame']<=a[0]<a[-1]<=rows[-1]['frame']:raise ValueError(v['name'])
 v.update(rows={r['frame']:r for r in rows},video=cv.VideoCapture(str(path/'overlay.mp4')),idx=rows[0]['frame']-1,fps=data['report']['fps'])
def sample(v,f):
 while v['idx']<f:
  ok,m=v['video'].read()
  if not ok:raise ValueError('overlay/frame mismatch')
  v['img']=cv.resize(m,(256,256));v['idx']+=1
 r=v['rows'][f]
 if any(a<=f<=b for a,b in v.get('exclude',[])):return None,'excluded'
 if not r['candidates']:return None,'lost'
 p=np.array(r['points'],float)
 if not np.isfinite(p[core]).all() or min(p[core,5])<.55:return None,'weak torso'
 status='ok'
 for a,b,sign in v.get('facing',[]):
  if a<=f<=b and (p[11,0]-p[12,0])*sign<0:
   if abs(p[11,0]-p[12,0])<.065*r['roi'][2]:return None,'ambiguous'
   p[11:33]=p[11:33].reshape(11,2,6)[:,::-1].reshape(22,6).copy()
   p[:,4]*=-1
   status='swap?'
 for a,b,indices in v.get('mask',[]):
  if a<=f<=b:p[indices,5]=0
 if min(p[core,5])<.55:return None,'masked'
 x=p[:,2:5]-p[23:25,2:5].mean(0)
 lateral=x[11]-x[12]+x[23]-x[24];lateral[1]=0
 norm=np.linalg.norm(lateral)
 h=np.linalg.norm(x[11:13].mean(0))
 if norm<.28 or not .28<h<.8:return None,'geometry'
 u=lateral/norm
 xyz=x@np.stack([u,[0,1,0],np.cross(u,[0,1,0])],axis=1)*(.5/h)
 return (xyz,p[:,5]),status
main=views[0];fps=main['fps']
writer=cv.VideoWriter(str(out/'review.mp4'),cv.VideoWriter_fourcc(*'mp4v'),fps,(1280,300))
if not writer.isOpened():raise RuntimeError('encoder')
log=[];result=[];prev={};last={};overview=[]
for f in range(main['anchors'][0],main['anchors'][-1]+1):
 frames=[int(round(np.interp(f,main['anchors'],v['anchors']))) for v in views]
 pairs=[sample(v,t) for v,t in zip(views,frames)]
 points=[None]*33;src={};before=set();flags={}
 def put(j,i,x,q):
  points[j]=[None,None,*x.tolist(),float(q)]
  src[j]=i
  if i==0:before.add(j)
  if pairs[i][1]!='ok':flags.setdefault(j,[]).append(pairs[i][1])
 for i,(s,_) in enumerate(pairs):
  if s is not None:
   for j in core:put(j,i,s[0][j],s[1][j])
   break
 for parent,j,length in bones:
  if points[parent] is None:continue
  options=[]
  for i,(s,state) in enumerate(pairs):
   if s is None:continue
   xyz,q=s
   conf=min(q[parent],q[j])
   vec=xyz[j]-xyz[parent];d=np.linalg.norm(vec)
   if not conf>=(.55 if i==0 else .68) or not length*.43<d<length*1.65:continue
   vec=vec/d
   score=conf+.09*(last.get(j)==i)-.12*(state!='ok')
   options.append((score,i,vec,conf))
  if not options:continue
  _,i,vec,q=options[0] if options[0][1]==0 else max(options,key=lambda o:o[0])
  if any(vec@other<.35 for _,k,other,_ in options if k!=i):
   flags.setdefault(j,[]).append('conflict')
   if i and sum(vec@other>.7 for _,_,other,_ in options)<2:continue
  if j in prev and vec@prev[j]<.5:
   flags.setdefault(j,[]).append('jump')
   if i:continue
  put(j,i,np.array(points[parent][2:5])+length*vec,q)
  if i==0 and parent not in before:before.discard(j)
  last[j]=i
 prev={j:(np.array(points[j][2:5])-points[a][2:5])/l for a,j,l in bones if j in src}
 last={j:i for j,i in last.items() if j in src}
 result.append(dict(frame=f,ms=main['rows'][f]['ms'],points=points,views=frames,status=[s for _,s in pairs],source=src,flags=flags))
 for j in ids:
  i=src.get(j)
  log.append([f,j,int(j in before),views[i]['name'] if i!=None else '',frames[i] if i!=None else '',round(points[j][-1],3) if i!=None else '',','.join(flags.get(j,[]))])
 panel=np.full((300,1280,3),(31,24,20),np.uint8)
 def label(x,y,t,c=(240,240,240)):cv.putText(panel,t,(x,y),0,.53,c,1,cv.LINE_AA)
 for i,v in enumerate(views):
  panel[35:291,i*256:i*256+256]=v['img']
  label(i*256+6,23,v['name']+' '+str(frames[i])+' '+pairs[i][1],colors[i])
 label(1032,23,'Body / review rings')
 def xy(j):
  x,y=points[j][2:4]
  return int(1152+x*141),int(150+y*141)
 for a,j in [(11,12),(11,23),(12,24),(23,24)]+[(a,j) for a,j,_ in bones]:
  if j in src and a in src:cv.line(panel,xy(a),xy(j),colors[src[j]],2,cv.LINE_AA)
 for j,i in src.items():
  cv.circle(panel,xy(j),4,colors[i],-1)
  if j in flags:cv.circle(panel,xy(j),7,(45,65,255),1)
 writer.write(panel)
 cv.imwrite(str(out/'frames'/f'{f:06}.jpg'),panel)
 if f in main['anchors']:overview.append(panel)
writer.release()
for v in views:v['video'].release()
cv.imwrite(str(out/'overview.jpg'),np.vstack(overview))
with (out/'sources.csv').open('w',newline='',encoding='utf-8-sig') as h:
 w=csv.writer(h);w.writerow(['frame','joint','primary_chain','direction_view','source_frame','confidence','review']);w.writerows(log)
rep=dict(fps=fps,threshold=.55,space='hip centered, body left +X, down +Y, nominal lengths, hypotheses only',config=cfg,slots=len(log),primary=sum(r[2] for r in log),available=sum(bool(r[3]) for r in log),review=sum(bool(r[6]) for r in log))
rep['by_joint']={j:dict(primary=sum(r[2] for r in log if r[1]==j),available=sum(bool(r[3]) for r in log if r[1]==j)) for j in ids}
rep['direct_auxiliary']=sum(bool(r[3]) and r[3]!=main['name'] for r in log)
rep['missing']=rep['slots']-rep['available']
for name,obj in [('report',rep),('pose',dict(report=rep,rows=result))]:
 (out/(name+'.json')).write_text(json.dumps(obj,allow_nan=False),encoding='utf8')
print(rep['slots'],rep['primary'],rep['available'],rep['review'])
