"""Optional, cached, silent video from a fresh FBX readback and original reference."""
import sys,json,csv
from pathlib import Path

def sample(fbx,root,count,fps):
 import bpy as B
 import numpy as np
 B.ops.wm.read_factory_settings(use_empty=True)
 scene=B.context.scene
 scene.render.fps=round(fps)
 scene.render.fps_base=round(fps)/fps
 B.ops.import_scene.fbx(filepath=str(fbx),anim_offset=0)
 rig,=[o for o in scene.objects if o.type=='ARMATURE']
 meshes=[o for o in scene.objects if o.type=='MESH']
 first,last=rig.animation_data.action.frame_range
 if round(last-first)+1!=count:raise ValueError('FBX length')
 total=sum(len(o.data.vertices) for o in meshes)
 pts=np.memmap(root/'mesh.tmp',np.float32,'w+',shape=(count,total,3))
 faces=[]
 for i in range(count):
  scene.frame_set(round(first)+i)
  dg=B.context.evaluated_depsgraph_get()
  offset=0
  for o in meshes:
   ev=o.evaluated_get(dg);me=ev.data
   n=len(me.vertices)
   v=np.empty(3*n,np.float32);me.vertices.foreach_get('co',v)
   M=np.array(ev.matrix_world)
   pts[i,offset:offset+n]=v.reshape(-1,3)@M[:3,:3].T+M[:3,3]
   if i==0:
    me.calc_loop_triangles()
    tri=np.empty(len(me.loop_triangles)*3,np.int32)
    me.loop_triangles.foreach_get('vertices',tri)
    faces.append(tri.reshape(-1,3)+offset)
   offset+=n
  if offset!=total:raise ValueError('Changing topology')
 pts.flush()
 np.save(root/'faces.tmp.npy',np.vstack(faces))
if '--' in sys.argv:
 fbx,out,n,fps=sys.argv[sys.argv.index('--')+1:]
 sample(Path(fbx),Path(out),int(n),float(fps))
 sys.exit(0)
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'pose_env'))
import cv2 as cv,numpy as np
def draw(p,faces,az,el,base,span,side=400):
 a,b=np.deg2rad([az,el])
 co=np.array([np.sin(a)*np.cos(b),-np.cos(a)*np.cos(b),np.sin(b)])
 ri=np.array([np.cos(a),np.sin(a),0])
 mat=np.array([ri,np.cross(ri,co),co]).T
 size=side*2
 scale=size/span
 def proj(z):
  v=(z-base)@mat
  v[:,:2]=v[:,:2]*scale+size*.5
  return v
 img=np.full((size,size,3),(49,39,32),dtype=np.uint8)
 for k in np.arange(-3,3.1,.25):
  for pts in [[(k,-3,0),(k,3,0)],[(-3,k,0),(3,k,0)]]:
   u=proj(np.array(pts)).astype(int)
   cv.line(img,u[0,:2],u[1,:2],(72,60,51),2 if k==0 else 1,cv.LINE_AA)
 shadow=img.copy()
 for x,y in proj(p[p[:,2]<.13][::12])[:,:2].astype(int):cv.circle(shadow,(x,y),int(.032*size), (18,13,11),-1)
 img=cv.addWeighted(img,.50,cv.GaussianBlur(shadow,(21,21),5),.50,0)
 v=proj(p)
 T=v[faces];A,B,C=T.transpose(1,0,2)
 use=((B[:,0]-A[:,0])*(C[:,1]-A[:,1])-(B[:,1]-A[:,1])*(C[:,0]-A[:,0]))<-.01
 idx=faces[use]
 A,B,C=p[idx].transpose(1,0,2);n=np.cross(B-A,C-A)
 n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9
 lum=np.clip(.48+.37*(n@np.array([-.41,-.37,.83]))+.21*(n@co),.21,1)
 colors=(lum[:,None]*np.array([246,228,207])).astype(np.uint8)
 order=np.argsort(T[use,:,2].mean(axis=1))
 tri=np.rint(T[use,:,:2]).astype(np.int32)[order]
 for t,c in zip(tri,colors[order].tolist()):cv.fillConvexPoly(img,t,c)
 return cv.resize(img,(side,side),interpolation=cv.INTER_AREA)

def main():
 folder=Path(sys.argv[1])
 cfg=json.loads((folder/'comparison.json').read_text(encoding='utf8'))
 count=cfg['frames'];fps=cfg['fps']
 data=np.memmap(folder/'mesh.tmp',np.float32,'r').reshape(count,-1,3)
 faces=np.load(folder/'faces.tmp.npy')
 cap=cv.VideoCapture(cfg['video'])
 hz=cap.get(cv.CAP_PROP_FPS)
 if not cap.isOpened() or hz<=0:raise ValueError('Cannot open reference movie')
 ids=cfg.get('sourceFrames',[cfg['start']+round(i*hz/fps) for i in range(count)])
 if len(ids)!=count or min(ids)<0:raise ValueError('Provide one source frame per output frame')
 roi=np.asarray(cfg.get('roi',[]))
 if roi.size and (roi.ndim!=2 or roi.shape[1]!=4 or not (np.diff(roi[:,0])>0).all() or roi[:,3].min()<=0):raise ValueError('ROI format')
 video=cv.VideoWriter(str(folder/'comparison.mp4'),cv.VideoWriter_fourcc(*'mp4v'),fps,(1200,460))
 if not video.isOpened():raise ValueError('Video encoder')
 frame=-1
 with (folder/'alignment.csv').open('w',newline='') as h:
  log=csv.writer(h);log.writerow(['clipFrame','videoFrame','videoSeconds','meshMinY_mm'])
  for i,p in enumerate(data):
   t=ids[i]
   if t<frame or t>frame+30:cap.set(cv.CAP_PROP_POS_FRAMES,t);frame=t-1
   while frame<t:
    ok,img=cap.read();frame+=1
    if not ok:raise ValueError('Reference ends before clip')
   x,y,d=[np.interp(t,roi[:,0],c) for c in roi[:,1:].T] if roi.size else [img.shape[1]/2,img.shape[0]/2,max(img.shape[:2])]
   ref=cv.warpAffine(img,np.array([[d/400,0,x-d/2],[0,d/400,y-d/2]]),(400,400),flags=cv.INTER_LINEAR|cv.WARP_INVERSE_MAP)
   block=np.full((460,1200,3),(30,23,17),np.uint8)
   parts=[ref]
   for az,el in [(5,21),(80,10)]:
    mid=(p.min(0)+p.max(0))/2
    span=max(1.65,2.18*np.linalg.norm(p-mid,axis=1).max())
    parts.append(draw(p,faces,az,el,mid,span))
   block[45:445]=np.hstack(parts)
   for x,title in enumerate([f'REF  {t}',f'FBX   FRONT    {i+1} / {count}','FBX   SIDE']):
    cv.putText(block,title,(x*400+14,30),0,.65,(227,222,212),1,cv.LINE_AA)
   video.write(block)
   log.writerow([i+1,t,t/hz,float(p[:,2].min())*1000])
 video.release()
 cap.release()
 check=cv.VideoCapture(str(folder/'comparison.mp4'))
 if int(check.get(7))!=count:raise ValueError('Comparison incomplete')
 check.release()
if __name__=='__main__':main()
