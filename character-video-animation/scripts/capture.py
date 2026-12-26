"""Local, single-subject MediaPipe capture. Frame indices are zero based."""
import argparse, json, os, sys
from pathlib import Path
base=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(base/'pose_env'))
p=argparse.ArgumentParser()
p.add_argument('video',type=Path)
p.add_argument('out',type=Path)
p.add_argument('--start',type=int,default=0)
p.add_argument('--end',type=int,help='exclusive')
p.add_argument('--roi',type=Path,help='JSON list of [source frame, center x, center y, square size] in pixels')
p.add_argument('--threshold',type=float,default=.55)
a=p.parse_args()
if a.start<0 or not 0<a.threshold<=1 or not a.video.is_file():p.error('check video, start and threshold')
a.out.mkdir(parents=True,exist_ok=False)
os.environ.setdefault('MPLCONFIGDIR',str(a.out/'.mpl'))
import cv2 as cv, numpy as np, mediapipe as mp
v=cv.VideoCapture(str(a.video))
fps=v.get(5)
end=a.end if a.end is not None else int(v.get(7))
if not v.isOpened() or fps<=0 or end<=a.start:p.error('invalid input or range')
roi=np.array(json.loads(a.roi.read_text(encoding='utf-8-sig')),float) if a.roi else None
if roi is not None and (roi.ndim!=2 or roi.shape[1]!=4 or not len(roi) or np.any(np.diff(roi[:,0])<=0) or min(roi[:,3])<16):p.error('bad roi')
vis=mp.tasks.vision
opts=vis.PoseLandmarkerOptions(base_options=mp.tasks.BaseOptions(model_asset_buffer=(base/'pose_landmarker_full.task').read_bytes()),running_mode=vis.RunningMode.VIDEO,num_poses=1,min_pose_detection_confidence=.20,min_pose_presence_confidence=.32)
writer=cv.VideoWriter(str(a.out/'overlay.mp4'),cv.VideoWriter_fourcc(*'mp4v'),fps,(512,512))
if not writer.isOpened():raise RuntimeError('MP4 encoder unavailable')
links=[(11,12),(11,23),(12,24),(23,24)]+[(i+s,j+s) for s in (0,1) for i,j in [(11,13),(13,15),(23,25),(25,27),(27,31)]]
rows=[];prev=None;last=-1
from dataclasses import replace
backup=replace(opts,running_mode=vis.RunningMode.IMAGE,num_poses=3,min_pose_detection_confidence=.25)
with vis.PoseLandmarker.create_from_options(opts) as detector, vis.PoseLandmarker.create_from_options(backup) as still:
 for i in range(end):
  if not v.grab():break
  if i<a.start:continue
  ok,m=v.retrieve()
  if not ok:raise RuntimeError(f'cannot decode {i}')
  pts=v.get(cv.CAP_PROP_POS_MSEC)
  stamp=max(last+1,round(pts if pts>0 else i*1000/fps));last=stamp
  h,w=m.shape[:2]
  x,y,d=(w/2,h/2,max(w,h)) if roi is None else [float(np.interp(i,roi[:,0],col)) for col in roi.T[1:]]
  if not 16<=d<=4*max(w,h):raise ValueError('invalid crop')
  l=x-d/2;t=y-d/2
  img=cv.warpAffine(m,np.float32([[512/d,0,-l*512/d],[0,512/d,-t*512/d]]),(512,512))
  choices=[]
  for attempt in range(3):
   scaled=img if attempt==0 else cv.convertScaleAbs(img,alpha=1.32,beta=10) if attempt==1 else cv.GaussianBlur(img,(7,7),1.7)
   frame=mp.Image(image_format=mp.ImageFormat.SRGB,data=cv.cvtColor(scaled,cv.COLOR_BGR2RGB))
   result=detector.detect_for_video(frame,stamp) if attempt==0 else still.detect(frame)
   for points,world in zip(result.pose_landmarks,result.pose_world_landmarks):
    center=np.mean([[points[j].x,points[j].y] for j in [11,12,23,24]],axis=0)
    torso=np.mean([[points[j].x,points[j].y] for j in [11,12]],axis=0)-np.mean([[points[j].x,points[j].y] for j in [23,24]],axis=0)
    if not .07<np.linalg.norm(torso)<.40 or (roi is not None and (torso[1]>-.035 or abs(torso[0])>.24 or np.linalg.norm(center-.5)>.32)):continue
    score=np.linalg.norm(center-.5)
    if prev is not None:score+=np.linalg.norm(center-prev)
    if score<(.8 if prev is not None else .47):choices.append((score,center,points,world))
   if choices:break
  pts3=[None]*33
  if choices:
   _,prev,points,world=min(choices,key=lambda item:item[0])
   for k,(b,c) in enumerate(zip(points,world)):
    conf=min(b.visibility,b.presence)
    px,py=l+b.x*d,t+b.y*d
    if not (0<=px<w and 0<=py<h and 0<=b.x<=1 and 0<=b.y<=1):conf=0.
    pts3[k]=[px,py,c.x,c.y,c.z,conf]
   for j,k in links:
    def xy(n):return (round(points[n].x*512),round(points[n].y*512))
    color=(60,230,80) if min(pts3[j][5],pts3[k][5])>=a.threshold else (0,140,255)
    cv.line(img,xy(j),xy(k),color,2,cv.LINE_AA)
  else:prev=None
  cv.putText(img,str(i) if choices else f'{i} LOST',(10,32),0,.8,(255,255,255),2)
  writer.write(img)
  rows.append(dict(frame=i,ms=stamp,roi=[x,y,d],attempt=attempt,candidates=len(choices),points=pts3))
  if len(rows)%30==0:print(len(rows),'/',end-a.start,flush=True)
writer.release();v.release()
def valid(row,k):
 b=row['points'][k]
 return b is not None and b[5]>=a.threshold
counts={str(k):sum(valid(row,k) for row in rows) for k in range(33)}
report=dict(source=str(a.video),fps=fps,threshold=a.threshold,frames=len(rows),detected=sum(bool(r['candidates']) for r in rows),valid=counts,missing=[r['frame'] for r in rows if not r['candidates']],review=[r['frame'] for r in rows if r['candidates']!=1 or not all(valid(r,k) for k in (15,16,23,24,25,26,27,28))],engine=mp.__version__)
for name,data in [('report',report),('pose',dict(report=report,rows=rows))]:
 (a.out/(name+'.json')).write_text(json.dumps(data,allow_nan=False),encoding='utf8')
print(report['detected'],len(rows),counts)
if not report['detected'] or len(rows)!=end-a.start:raise SystemExit('missing poses or incomplete decode')

