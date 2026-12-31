"""Render diagnostic stills from a local capture without repeating inference."""
import argparse, csv, json, sys, math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'pose_env'))
from PIL import Image,ImageDraw,ImageFont
import cv2 as cv
p=argparse.ArgumentParser()
p.add_argument('pose',type=Path)
p.add_argument('--video',type=Path)
p.add_argument('--out',type=Path)
p.add_argument('--font', type=Path, required=True, help='Font with Chinese glyphs')
args=p.parse_args()
data=json.loads(args.pose.read_text(encoding='utf8'))
rows=data['rows'];report=data['report'];threshold=report['threshold']
src=args.video or Path(report['source'])
v=cv.VideoCapture(str(src))
if not rows or not v.isOpened():raise SystemExit('No rows or missing local video. Use --video to relocate.')
out=args.out or args.pose.parent/'diagnostics'
out.mkdir(parents=True,exist_ok=False)
fonts={s:ImageFont.truetype(str(args.font),s) for s in (15,18,21,26)}
bg='#101923';white='#f3f6fa';gray='#a9bed0';green='#49e4b6';orange='#ffb54e';red='#ff6475'
names=dict(zip([11,12,13,14,15,16,23,24,25,26,27,28,31,32],'左肩 右肩 左肘 右肘 左腕 右腕 左髋 右髋 左膝 右膝 左踝 右踝 左脚尖 右脚尖'.split()))
edges=[(11,12),(23,24)]+[(i+s,j+s) for s in (0,1) for i,j in [(11,13),(13,15),(11,23),(23,25),(25,27),(27,31)]]
def label(im,x,y,txt,size=18,c=white):
 ImageDraw.Draw(im).text((x,y),txt,font=fonts[size],fill=c)
prev={};n=-1;counts={}
with (out/'frames.csv').open('w',encoding='utf-8-sig',newline='') as file:
 log=csv.writer(file)
 log.writerow(['源帧','秒','状态','低置信','疑似跳变','裁剪框超边','可用候选','图片',*names.values()])
 for i,row in enumerate(rows):
  f=row['frame']
  if f<=n:raise ValueError('Unordered frame indices')
  while n<f:
   if not v.grab():raise RuntimeError(f'Video ends before {f}')
   n+=1
  ok,m=v.retrieve()
  if not ok:raise RuntimeError(f'Cannot decode {f}')
  x,y,d=row['roi'];l=x-d/2;t=y-d/2
  h,w=m.shape[:2];border=l<0 or t<0 or l+d>w or t+d>h
  raw=Image.fromarray(cv.cvtColor(m,cv.COLOR_BGR2RGB)).transform((512,512),Image.Transform.AFFINE,(d/512,0,l,0,d/512,t),Image.Resampling.BILINEAR)
  sk=raw.copy();draw=ImageDraw.Draw(sk)
  pts=row['points'];seen=row['candidates']
  conf={k:pts[k][5] if pts[k] else 0 for k in names}
  xy={k:((pts[k][0]-l)*512/d,(pts[k][1]-t)*512/d) for k in names if pts[k]}
  low=[names[k] for k in names if seen and conf[k]<threshold]
  good={k:q for k,q in xy.items() if conf[k]>=threshold}
  jumps=[names[k] for k in good if k in prev and math.dist(prev[k],good[k])>512*.16]
  prev=good
  state,color=('失跟',red) if not seen else ('复核',orange) if low or jumps or seen>1 or border else ('通过阈值',green)
  counts[state]=counts.get(state,0)+1
  for a,b in edges:
   if a in xy and b in xy:
    draw.line([xy[a],xy[b]],fill='#101923',width=7)
    draw.line([xy[a],xy[b]],fill=green if a in good and b in good else orange,width=4)
  for k,(u,z) in xy.items():
   draw.ellipse((u-5,z-5,u+5,z+5),fill=red if names[k] in jumps else green if k in good else orange,outline=bg)
  im=Image.new('RGB',(1480,704),bg)
  label(im,24,16,f'动作捕捉    /    源帧 {f:06}     ·     {row["ms"]/1000:.3f} s',26)
  label(im,24,67,'01    原始裁剪',18,gray);label(im,552,67,'02    关节追踪',18,gray)
  im.paste(raw,(24,102));im.paste(sk,(552,102))
  label(im,1090,18,state,26,color)
  label(im,1090,70,f'可信度阈值 {threshold:.2f}    ·    合格候选 {seen}',18,gray)
  for j,k in enumerate(names):
   label(im,1090+180*(j%2),110+36*(j//2),names[k]+'     '+(f'{conf[k]:.3f}' if seen else '—'),18,green if k in good else orange)
  advice=[]
  if not seen:advice+=['没有合格姿态，当前帧留空','检查人物是否出框、过小或被挡']
  if seen>1:advice+=['多个候选，核对是否跟错人物']
  if border:advice+=['裁剪框越界，黑边为补齐区域']
  if jumps:advice+=['关节位移超过框宽 16%','核对镜头移动、快速动作和错检']
  if low:advice+=['橙色关节低于阈值，检查遮挡与模糊']
  if not advice:advice=['关键点通过阈值，仍需核对左右侧']
  label(im,1090,382,'排查提示',21)
  for j,line in enumerate(advice):label(im,1090,425+j*30,line,18,gray)
  label(im,24,631,'绿色  通过阈值      橙色  低可信      红点  疑似跳变      左右按角色自身区分',18,gray)
  label(im,24,665,'疑似跳变    '+('、'.join(jumps) or '无')+f'       /       裁剪中心 ({x:.0f}, {y:.0f})     边长 {d:.0f} px',15,gray)
  name=f'frame_{f:06}.png';im.save(out/name,compress_level=2)
  log.writerow([f,row['ms']/1000,state,' '.join(low),' '.join(jumps),border,seen,name,*[round(v,4) if seen else '' for v in conf.values()]])
  if i%20==0:sheet=Image.new('RGB',(1120,1050),bg)
  xx=i%5*224;yy=i%20//5*262
  sheet.paste(sk.resize((216,216)),(xx+4,yy+4))
  label(sheet,xx+8,yy+224,f'{f:06}   {state}',18,color)
  if i%20==19 or i==len(rows)-1:sheet.save(out/f'overview_{i//20+1:03}.jpg',quality=93)
v.release()
print(counts)
