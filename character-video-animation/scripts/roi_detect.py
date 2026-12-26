import sys,json,argparse
from pathlib import Path
base=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(base/'pose_env'))
import cv2 as cv,numpy as np
p=argparse.ArgumentParser()
p.add_argument('pose',type=Path)
p.add_argument('out',type=Path)
args=p.parse_args()
data=json.loads(args.pose.read_text(encoding='utf8'))
rep=data['report'];rows=data['rows']
cap=cv.VideoCapture(rep['source'])
net=cv.dnn.readNet(str(base/'pose_roi.onnx'))
args.out.mkdir(parents=True,exist_ok=False)
writer=cv.VideoWriter(str(args.out/'overlay.mp4'),cv.VideoWriter_fourcc(*'mp4v'),rep['fps'],(512,512))
if not writer.isOpened():raise RuntimeError('encoder unavailable')
n=-1
for row in rows:
 while n<row['frame']:
  if not cap.grab():raise RuntimeError('decode')
  n+=1
 ok,m=cap.retrieve()
 x,y,d=row['roi']
 l=x-d/2;t=y-d/2
 img=cv.warpAffine(m,np.float32([[512/d,0,-l*512/d],[0,512/d,-t*512/d]]),(512,512))
 best=0;pts=[None]*33
 for scale in (1.,1.18,.86):
  im=cv.warpAffine(img,np.float32([[.5/scale,0,128*(1-1/scale)],[0,.5/scale,128*(1-1/scale)]]),(256,256))
  net.setInput(cv.cvtColor(im,cv.COLOR_BGR2RGB)[None].astype(np.float32)/255)
  pred,score,world=net.forward(['Identity','Identity_1','Identity_4'])
  score=float(score.item())
  if score<.48:continue
  raw=pred.reshape(39,5)[:33]
  uv=(raw[:,:2]/256-.5)*scale+.5
  center=uv[[11,12,23,24]].mean(0)
  if np.linalg.norm(center-.5)>.235:continue
  torso=uv[23:25].mean(0)-uv[11:13].mean(0)
  if torso[1]<.05 or not .09<np.linalg.norm(torso)<.40:continue
  prob=1/(1+np.exp(-np.clip(raw[:,3:].min(1),-50,50)))
  orig=uv*d+[l,t]
  prob[((uv<0)|(uv>1)).any(1)|((orig<0)|(orig>=[m.shape[1],m.shape[0]])).any(1)]=0
  quality=score*.45+prob[11:17].mean()*.25+prob[23:29].mean()*.30
  if quality>best:
   best=quality;pts=np.column_stack([orig,world.reshape(39,3)[:33],prob]).tolist()
   row.update(person_score=score,scale=scale)
  if best>.94:break
 row.pop('attempt',None)
 row.update(points=pts,candidates=int(best>0))
 if best:
  for a,b in [(11,12),(23,24)]+[(i+s,j+s) for s in (0,1) for i,j in [(11,13),(13,15),(11,23),(23,25),(25,27)]]:
   def xy(k):return tuple(np.rint((np.array(pts[k][:2])-[l,t])*512/d).astype(int))
   cv.line(img,xy(a),xy(b),(0,240,80) if min(pts[a][-1],pts[b][-1])>=rep['threshold'] else (0,120,255),3)
 cv.putText(img,str(n),(8,28),0,.8,(255,255,255),2)
 writer.write(img)
writer.release();cap.release()
rep.update(engine='OpenCV Zoo MediaPipe ROI',detected=sum(r['candidates'] for r in rows),missing=[r['frame'] for r in rows if not r['candidates']],review=[r['frame'] for r in rows if not r['candidates'] or min(r['points'][k][5] for k in [15,16,23,24,25,26,27,28])<rep['threshold']],valid={str(k):sum(int(r['candidates'] and r['points'][k][5]>=rep['threshold']) for r in rows) for k in range(33)})
for name,obj in [('pose',data),('report',rep)]:(args.out/(name+'.json')).write_text(json.dumps(obj,allow_nan=False),encoding='utf8')
print(args.out,rep['detected'],len(rows))
