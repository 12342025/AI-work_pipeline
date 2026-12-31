"""Three local animation modes. See references/modes.md."""
import argparse, csv, hashlib, json, os, re, shutil, subprocess, sys, tempfile, time
from pathlib import Path

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'pose_env'))
def read(p):
    return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def write(p,data):
    p=Path(p)
    p.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.NamedTemporaryFile('w',dir=p.parent,delete=False,encoding='utf8') as f:
        json.dump(data,f,indent=1,ensure_ascii=False,allow_nan=False)
    os.replace(f.name,p)
def sha(p):
    with Path(p).open('rb') as stream:
        return hashlib.file_digest(stream,'sha256').hexdigest()
def key(*x):
    return hashlib.sha256(json.dumps(x,sort_keys=True,allow_nan=False).encode()).hexdigest()[:32]
def stamp(p):
    p=Path(p)
    return [str(p.resolve()),p.stat().st_size,p.stat().st_mtime_ns]
def command(args,log,timeout=900):
    with log.open('wb') as stream:
        code=subprocess.run(list(map(str,args)),stdout=stream,stderr=subprocess.STDOUT,timeout=timeout).returncode
    if code:raise RuntimeError(f'Process returned {code}, see {log}')
def blocks(cache,kind,token,build,files,hits,*,require=False):
    root=cache/kind/token
    def valid(p):
        try:
            hashes=read(p/'complete.json')
            return all(sha(p/f)==hashes[f] for f in files)
        except (OSError,ValueError,KeyError,TypeError):return False
    if valid(root):
        hits[kind]='hit'
        return root
    if require:raise ValueError(f'{kind} cache missing or changed. Refresh preview first, no full job was started.')
    print('build',kind,flush=True)
    root.parent.mkdir(parents=True,exist_ok=True)
    temp=Path(tempfile.mkdtemp(dir=root.parent,prefix='building-'))
    build(temp)
    write(temp/'complete.json',{f:sha(temp/f) for f in files})
    if root.exists() and not valid(root):
        root.rename(root.with_name(token+'-invalid-'+str(time.time_ns())))
    for wait in [0,.2,.5,1,2]:
        time.sleep(wait)
        try:
            temp.rename(root)
            break
        except OSError:
            if valid(root):break
            if root.exists():raise
    else:
        # Some Windows log/indexing handles block a directory rename after Unity exits.
        root.mkdir()
        for p in temp.iterdir():
            if p.name!='complete.json':
                if p.is_dir():shutil.copytree(p,root/p.name)
                else:shutil.copy2(p,root/p.name)
        write(root/'complete.json',read(temp/'complete.json'))
        if not valid(root):raise IOError('Cache integrity check failed')
    hits[kind]='built'
    return root

def unity_test(job,project,cache,folder,editor,log,layer_dir=None,only=False):
    import msvcrt,numpy as np
    version=project/'ProjectSettings/ProjectVersion.txt'
    validator=HERE/'MotionCheck.cs'
    v=read_version(version)
    host=cache/'unity'/key(str(project),v,stamp(editor),sha(validator))
    host.mkdir(parents=True,exist_ok=True)
    with (host/'busy.lock').open('a+b') as lock:
        lock.seek(0)
        try:msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
        except OSError:raise RuntimeError('Validation project busy, retry delivery later')
        if (host/'Temp/UnityLockfile').exists():raise RuntimeError('Validation editor still open')
        warm=(host/'passed.json').exists() and (host/'Library').is_dir()
        for sub in ('Assets/Editor','Packages','ProjectSettings'):(host/sub).mkdir(exist_ok=True,parents=True)
        for src,dst in [(version,host/'ProjectSettings/ProjectVersion.txt'),(validator,host/'Assets/Editor/MotionCheck.cs'),(folder/'Motion.fbx',host/'Assets/Motion.fbx')]:
            if not dst.exists() or sha(src)!=sha(dst):shutil.copyfile(src,dst)
        manifest=host/'Packages/manifest.json'
        if not manifest.exists():write(manifest,dict(dependencies={'com.unity.modules.animation':'1.0.0'}))
        method='MotionCheck.Run'
        logs=layer_dir if only else folder
        if layer_dir:
            method='MotionLayer.Run' if only else 'MotionLayer.Both'
            script=HERE/'MotionLayer.cs'
            target=host/'Assets/Editor/MotionLayer.cs'
            if not target.exists() or sha(target)!=sha(script):shutil.copyfile(script,target)
            job=dict(job,layerOutput=str(layer_dir))
            if only:shutil.copyfile(folder/'Motion.fbx.meta',host/'Assets/Motion.fbx.meta')
        write(host/'job.json',dict(job,output=str(folder)))
        command([editor,'-batchmode','-nographics','-projectPath',host,'-executeMethod',method,'-quit','-logFile',logs/'unity.log'],logs/'editor.log',600)
        if layer_dir:
            line=next((l for l in (logs/'unity.log').read_text(encoding='utf8',errors='replace').splitlines() if 'LAYER PASS ' in l),None)
            if not line:raise RuntimeError('Missing layer validation')
            write(layer_dir/'layer.json',dict(result=line,warm=warm,frames=job['frames'],layer=job['layer']))
            if only:
                log['environment']='warm' if warm else 'created'
                return
        if 'MOTION PASS ' not in (folder/'unity.log').read_text(encoding='utf8',errors='replace'):raise RuntimeError('Missing Unity success marker')
        data=np.fromfile(folder/'unity.bin',np.float32).reshape(job['frames'],32)
        if not np.isfinite(data).all():raise ValueError('Nonfinite Unity sample')
        err=np.linalg.norm(data[:,:27].reshape(-1,9,3)-np.load(folder/'targets.npy'),axis=2)*1000
        np.savetxt(folder/'unity.csv',np.c_[np.arange(1,len(err)+1),err,data[:,30:]*1000],delimiter=',',header='frame,head,root,handL,handR,kneeL,kneeR,footL,footR,chest,minY,seam (mm)')
        result=dict(environment=str(host),warm=warm,frames=len(err),max_mm=float(err.max()),ground_min_mm=float(data[:,30].min()*1000),seam_mm=float(data[-1,31]*1000))
        write(folder/'unity.json',result)
        if result['max_mm']>5 or (job['loop'] and result['seam_mm']>5):raise ValueError('FBX import or loop discrepancy over 5mm')
        if result['ground_min_mm'] < job['floor_mm']-5:
            raise ValueError(f'Mesh below floor, inspect {folder}/unity.json')
        write(host/'passed.json',dict(version=v))
        log['environment']='warm' if warm else 'created'
        shutil.copyfile(host/'Assets/Motion.fbx.meta',folder/'Motion.fbx.meta')

def read_version(p):return p.read_text().splitlines()[0].split()[-1]

def main():
    start=time.perf_counter()
    parser=argparse.ArgumentParser()
    parser.add_argument('mode',choices=['preview','edit','deliver'])
    parser.add_argument('job',type=Path)
    parser.add_argument('--capture-only',action='store_true')
    args=parser.parse_args()
    mode=args.mode
    cfg=read(args.job)
    def path(x):
        return (args.job.resolve().parent/Path(x)).resolve()
    if 'preset' in cfg:
        preset=read(path(cfg['preset']))
        if set(preset)-{'rig','armature','mapping','controls','ik','project','unityProject','blender','unityExe'}:raise ValueError('Invalid character preset')
        cfg={**preset,**cfg,'ik':{**preset.get('ik',{}),**cfg.get('ik',{})}}
    if sum(bool(cfg.get(k)) for k in ('source','input','capture'))!=1:
        raise ValueError('Choose exactly one of source, input or capture')
    from motion_publish import asset_name, publish
    bundle=asset_name(cfg)
    layer=cfg.get('layer','full')
    if layer not in ('full','upper','lower'):raise ValueError('Invalid layer')
    clip=cfg.get('clip',bundle)
    if not re.fullmatch(r'[\w-]{1,72}',clip):raise ValueError('Invalid clip')
    project=path(cfg['project'])
    work=project/'AI-work-pipeline'
    if not project.is_dir():raise ValueError('Project missing')
    cache=work/'MotionCache'
    jobRoot=work/bundle/'runs'/clip
    jobRoot.mkdir(parents=True,exist_ok=True)
    run=Path(tempfile.mkdtemp(dir=jobRoot,prefix=time.strftime('%Y%m%d-%H%M%S-')+mode+'-'))
    print('run',run,flush=True)
    status=dict(mode=mode,clip=clip,cache={},steps=[],status='running')
    write(run/'job.json',cfg)
    hits=status['cache']
    def mark(s):
        status['steps'].append([s,round(time.perf_counter()-start,3)])
        write(run/'status.json',status)
        print(s,flush=True)
    try:
        mark('inputs')
        def get_capture():
            cap=cfg['capture']
            video=path(cap['video'])
            roi=path(cap['roi']) if cap.get('roi') else None
            sid=key(sha(video),sha(roi) if roi else '',[cap.get('start',0),cap.get('end'),cap.get('threshold',.55)],sha(HERE/'capture.py'),sha(HERE/'diagnostics.py'),sha(HERE.parent/'pose_landmarker_full.task'))
            def capture(d):
                params=[sys.executable,HERE/'capture.py',video,d/'data','--start',cap.get('start',0),'--threshold',cap.get('threshold',.55)]
                if cap.get('end') is not None:params+=['--end',cap['end']]
                if roi:params+=['--roi',roi]
                command(params,d/'capture.log')
                command([sys.executable,HERE/'diagnostics.py',d/'data/pose.json'],d/'diagnostics.log')
            data=blocks(cache,'capture',sid,capture,['data/pose.json','data/report.json','data/overlay.mp4','data/diagnostics/frames.csv'],hits,require=mode=='edit')
            raw=data/'data/pose.json'
            status['capture']=str(raw)
            mark('capture '+hits['capture'])
            return sid,raw
        if args.capture_only:
            if mode!='preview' or not cfg.get('capture'):raise ValueError('Use preview with capture')
            get_capture()
            status['status']='review'
            mark('review')
            return
        bl=path(cfg['blender'])
        adapter=HERE/'motion_blender.py'
        def blender(file,script,params,log):
            command([bl,'-b',file,'--disable-autoexec','--python-exit-code','1','-P',HERE/script,'--',*params],log)
        def call(op,model,params,folder):
            write(folder/'request.json',params)
            blender(model,adapter,[op,folder/'request.json'],folder/(op+'.log'))
        rig=path(cfg['rig'])
        source=path(cfg['source']) if cfg.get('source') else None
        options={k:cfg[k] for k in ['mapping','controls','armature'] if k in cfg}
        options['ik']=dict(kneeMax=155,elbowMax=160,poles={},flatHeight=.125,toeHeight=.049)
        options['ik'].update(cfg.get('ik',{}))
        write(run/'preset.json',dict(options,rig=str(rig),project=str(project),blender=str(bl),**{k:str(path(cfg[k])) for k in ['unityProject','unityExe'] if k in cfg}))
        if set(options['ik'])-{'kneeMax','elbowMax','poles','flatHeight','toeHeight','lengths'}:raise ValueError('Only shared IK settings belong in ik')
        rid=key(sha(rig),stamp(bl),sha(adapter),options)
        profile=blocks(cache,'character',rid,lambda d:call('probe',rig,options,d),['profile.json'],hits,require=mode=='edit')
        info=read(profile/'profile.json')
        status.update(profile=str(profile),rig_id=rid)
        mark('rig '+hits['character'])
        segment={'range':cfg['range']} if 'range' in cfg else {}
        if source:
            sid=key(rid,sha(source),segment)
            poses=blocks(cache,'tracks',sid,lambda d:call('read',source,dict(info,**segment),d),['input.json'],hits,require=mode=='edit')
            raw=poses/'input.json'
        elif cfg.get('input'):
            raw=path(cfg['input'])
            sid=key(rid,sha(raw))
        elif cfg.get('capture'):
            sid,raw=get_capture()
            if not cfg['capture'].get('reviewed'):raise ValueError('Review diagnostics and supply roots/axes or use a corrected input track')
        else:raise ValueError('Provide source, input or capture')
        plan=read(path(cfg['plan'])) if cfg.get('plan') else {}
        spec=dict(info['ik'],**plan)
        if 'mapping' in read(raw) and read(raw)['mapping']!=info['mapping']:raise ValueError('Track mapping differs from cached rig')
        write(run/'plan.json',spec)
        solver=HERE/'p0.py'
        group=key(rid,sid,sha(raw),sha(solver))
        latest=jobRoot/(group+'.json')
        parent=None
        legacy=work/'MotionRuns'/clip/latest.name
        if latest.exists() or legacy.exists():parent=Path(read(latest if latest.exists() else legacy)['solution'])
        if mode=='edit' and not parent and cfg.get('baseline'):
            parent=path(cfg['baseline'])
            if read(parent.parent/'manifest.json')['group']!=group:raise ValueError('Incompatible edit baseline')
        signature=key(group,spec)
        context=cfg.get('context',6)
        def solve(d):
            params=[sys.executable,solver,raw,run/'plan.json',d/'out']
            if mode=='edit':params+=['--parent',parent,'--context',context]
            command(params,d/'solve.log')
            write(d/'manifest.json',dict(signature=signature,raw=str(raw),group=group))
        files=['manifest.json','out/state.json','out/report.json','out/solved.json','out/plan.json','out/audit.csv','out/preview.mp4']
        def intact(d):
            try:
                hashes=read(d.parent/'complete.json')
                return all(sha(d.parent/k)==hashes[k] for k in files)
            except (OSError,KeyError,TypeError,ValueError):return False
        if parent and not intact(parent):parent=None
        if mode=='edit' and not parent:raise ValueError('No compatible baseline. Run preview first. No full solve was performed.')
        if parent and read(parent.parent/'manifest.json')['signature']==signature and mode!='preview':
            solution=parent
            hits['poses']='hit'
        else:
            token=key(signature,context,str(parent) if mode=='edit' else '')
            solution=blocks(cache,'poses',token,solve,files,hits)/'out'
        report=read(solution/'report.json')
        status.update(layer=layer,preview=str(solution/'preview.mp4'),preview_frames=report['preview_frames'])
        status.update(solution=str(solution),baseline=str(parent) if parent else None,
                      solved_frames=len(report['recomputed']) if hits['poses']=='built' else 0,
                      total=len(read(solution/'solved.json')['frames']),review=len(report['review']))
        write(latest,dict(solution=str(solution)))
        mark('poses '+hits['poses'])
        if mode=='deliver':
            if report['review']:raise ValueError('Resolve IK reach errors before export')
            if not source:raise ValueError('Export requires an authored Dragon action source. Supply source and range, not an unbound point track.')
            solved=solution/'solved.json'
            fps=read(solved)['fps']
            job=dict(clip=clip,frames=status['total'],fps=fps,loop=bool(cfg.get('loop',False)),floor_mm=spec.get('ground',0)*1000)
            unity=path(cfg['unityProject'])
            version=unity/'ProjectSettings/ProjectVersion.txt'
            editor=path(cfg['unityExe'])
            token=key(sid,job,sha(solved),sha(HERE/'MotionCheck.cs'),sha(HERE/'p0_blender.py'),sha(HERE/'p0_check.py'),sha(version),str(unity),stamp(editor))
            def build(d):
                mark('reference')
                ref=d/'Reference.blend'
                blender('--factory-startup','p0_blender.py',['rig',solved,ref],d/'reference.log')
                blender(ref,'p0_check.py',[solved],d/'check.log')
                mark('export')
                call('export',source,dict(info,**segment,solved=str(solved),clip=clip),d)
                if max(read(d/'retarget.json')['max_mm'].values())>5:raise ValueError(f'Controller mismatch over 5 mm, check {d}/retarget.json')
                mark('unity')
                if layer_dir:
                    unity_test(dict(job,layer=layer),unity,cache,d,editor,hits,layer_dir)
                else:unity_test(job,unity,cache,d,editor,hits)
            layer_dir=None
            def delivery():
                asset=blocks(cache,'delivery',token,build,['Motion.fbx','Motion.fbx.meta','Source.blend','Reference.blend','unity.csv','unity.json','retarget.json','unity.log','Layers.txt'],hits)
                return asset
            if layer!='full':
                def extract(d):
                    nonlocal layer_dir
                    layer_dir=d
                    cached=delivery()
                    if hits['delivery']=='hit':
                        mark('unity layer')
                        unity_test(dict(job,layer=layer),unity,cache,cached,editor,hits,d,True)
                part=blocks(cache,'layers',key(token,layer,sha(HERE/'MotionLayer.cs')),extract,
                            ['Layer.anim','Layer.anim.meta','paths.txt','layer.json'],hits)
                status.update(animation=str(part/'Layer.anim'),layer_check=read(part/'layer.json'))
                layer_dir=None
            asset=delivery() if 'delivery' not in hits else cache/'delivery'/token
            status.update(delivery=str(asset),validation=read(asset/'unity.json'))
            if hits['delivery']=='hit' and 'environment' not in hits:hits['environment']='validated output reused'
            if layer!='full':
                status['animation_sha256']=sha(part/'Layer.anim')
            if cfg.get('comparison'):
                mark('comparison')
                opts=cfg['comparison']
                movie=path(opts['video'])
                renderer=HERE/'motion_compare.py'
                settings=dict(opts,video=str(movie),start=int(opts.get('start',0)),frames=job['frames'],fps=fps)
                def compare(d):
                    write(d/'comparison.json',settings)
                    blender('--factory-startup',renderer,[asset/'Motion.fbx',d,job['frames'],fps],d/'readback.log')
                    command([sys.executable,renderer,d],d/'render.log')
                    # These scratch buffers were created in this private build directory.
                    for n in ['mesh.tmp','faces.tmp.npy']:(d/n).unlink()
                video=blocks(cache,'comparison',key(token,sha(renderer),sha(movie),settings),compare,['comparison.mp4','alignment.csv'],hits)
                status['comparison']=str(video/'comparison.mp4')
            if cfg.get('publish',False):
                inventory=dict(cfg,publishManifest=str(path(cfg['publishManifest'])))
                dest=publish(asset if layer=='full' else part,project,inventory,bundle,status['validation'])
                status.update(published=str(dest))
        status['status']='complete'
        mark('complete')
        print(json.dumps(status,ensure_ascii=True))
    except Exception as ex:
        status.update(status='blocked',error=str(ex))
        mark('blocked')
        raise

if __name__=='__main__':main()
