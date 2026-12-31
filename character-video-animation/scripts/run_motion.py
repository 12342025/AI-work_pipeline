"""Compact workflow front end. Keep verbose motion.py compatible with existing tools."""
import argparse, contextlib, csv, io, json, sys, time, traceback
from pathlib import Path
import motion as m

def capture_summary(path, limit):
    with (path/'diagnostics/frames.csv').open(encoding='utf-8-sig') as f:
        rows=list(csv.reader(f))[1:]
    if not rows: raise ValueError('Empty diagnostics')
    groups={'lost':[], 'jump':[], 'low':[], 'border':[], 'multiple':[]}
    for r in rows:
        for name,flag in zip(groups,[not int(r[6]),r[4],r[3],r[5]=='True',int(r[6])>1]):
            if flag: groups[name].append(int(r[0]))
    picks=[int(rows[i][0]) for i in (0,len(rows)//2,-1)]
    for frames in groups.values():
        if frames: picks.append(frames[len(frames)//2])
    for frames in groups.values():
        picks.extend(f for i,f in enumerate(frames) if not i or f!=frames[i-1]+1)
    ids=sorted(dict.fromkeys(picks)) if not limit else sorted(list(dict.fromkeys(picks))[:limit])
    return dict(frames=len(rows),counts={k:len(v) for k,v in groups.items()},inspect=ids)

def fusion(config,work):
    data=m.read(config)
    signatures=[]
    for v in data['views']:
        root=config.parent/v['path']
        signatures.append([m.sha(root/n) for n in ('pose.json','overlay.mp4')])
    script=m.HERE/'fuse.py'
    hits={}
    def build(d):
        m.command([sys.executable,script,config,d/'out'],d/'fusion.log')
    target=m.blocks(work/'MotionCache','fusion',m.key(data,signatures,m.sha(script)),build,
                    ['out/'+s for s in ('pose.json','report.json','sources.csv','review.mp4','overview.jpg')],hits)
    report=m.read(target/'out/report.json')
    return dict(directory=str(target/'out'),cache=hits['fusion'],
                **{k:report[k] for k in ('review','missing','direct_auxiliary')})

def audit(solution):
    # Keep frame-level IK residuals on disk, return only the peak and its location.
    peak=(-1,None,None)
    with (solution/'audit.csv').open(encoding='utf-8-sig') as f:
        for r in csv.DictReader(f):
            val=float(r['residual_mm'])
            if val>peak[0]:peak=(val,int(r['frame']),r['end'])
    return dict(peak_mm=round(peak[0],3),frame=peak[1],joint=peak[2])

def main():
    cli=argparse.ArgumentParser()
    cli.add_argument('job',type=Path)
    cli.add_argument('--mode',choices=['fast','standard','fine'],default='standard')
    cli.add_argument('--edit',action='store_true')
    cli.add_argument('--publish',action='store_true')
    args=cli.parse_args()
    job=args.job.resolve()
    cfg=m.read(job)
    mode=args.mode
    capture=bool(cfg.get('capture')) and not cfg['capture'].get('reviewed')
    edit=args.edit or (mode=='fast' and bool(cfg.get('baseline')))
    op='edit' if edit else ('preview' if mode=='fast' or not cfg.get('source') else 'deliver')
    if edit and capture:cli.error('Capture first, then edit the reviewed track')
    if args.publish and (op!='deliver' or not cfg.get('publish')):cli.error('Publication requires deliver and publish=true')
    if cfg.get('publish') and not args.publish and op=='deliver':cli.error('Use a validation job with publish=false or explicitly request --publish')
    if cfg.get('align') and mode!='fine':cli.error('Use --mode fine for multi-view alignment')
    start=time.perf_counter()
    summary=dict(mode=mode,stage=op)
    if mode=='fine' and cfg.get('align'):
        preset=m.read(job.parent/cfg['preset']) if cfg.get('preset') else {}
        work=(job.parent/{**preset,**cfg}['project']).resolve()/'AI-work-pipeline'
        with contextlib.redirect_stdout(io.StringIO()):
            info=fusion((job.parent/cfg['align']).resolve(),work)
        summary['fusion']=info
        if not cfg.get('fusionReviewed') or cfg['fusionReviewed']!=Path(info['directory']).parent.name:
            print(json.dumps(dict(summary,status='review',reviewKey=Path(info['directory']).parent.name),ensure_ascii=False))
            return
    stream=io.StringIO()
    sys.argv=['motion.py',op,str(job)]+(['--capture-only'] if capture else [])
    error=None
    try:
        with contextlib.redirect_stdout(stream):m.main()
    except Exception as exc:
        error=str(exc)
        traceback.print_exc(file=stream)
    lines=stream.getvalue().splitlines()
    if not lines or not lines[0].startswith('run '):raise RuntimeError(error or 'Missing run directory')
    run=Path(lines[0][4:])
    (run/'execution.log').write_text(stream.getvalue(),encoding='utf-8')
    status=m.read(run/'status.json')
    summary.update(status=status['status'],run=str(run),seconds=round(time.perf_counter()-start,3))
    summary['built']=[k for k,v in status['cache'].items() if v=='built']
    if error:summary['error']=error[:320]
    if status.get('capture'):
        summary['capture']=capture_summary(Path(status['capture']).parent,16 if mode=='fine' else 8)
    if status.get('solution'):
        summary['frames']=[status['solved_frames'],status['total']]
        summary['review']=status['review']
        if mode=='fine' or status['review']:summary['audit']=audit(Path(status['solution']))
    if 'validation' in status:
        summary['unity']='reused' if status['cache'].get('environment')=='validated output reused' else 'tested'
        summary['comparison']='ready' if status.get('comparison') else 'no alignment configured'
    for k in ('animation','published','comparison','delivery','preview'):
        if status.get(k):summary['result']=status[k];break
    m.write(run/'summary.json',summary)
    print(json.dumps(summary,ensure_ascii=False,separators=(',',':')))
    return int(bool(error))

if __name__=='__main__':
    try:sys.exit(main())
    except Exception as e:sys.exit(str(e)[:420])
