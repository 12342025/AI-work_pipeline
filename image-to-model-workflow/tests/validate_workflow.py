#!/usr/bin/env python3
from pathlib import Path
import argparse, re, sys

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--root', required=True); a=ap.parse_args()
    root=Path(a.root).resolve(); wf=root/'image-to-model-workflow'
    required=[root/'README.md',root/'config/user-paths.template.yaml',root/'unity-ai-asset-pipeline/SKILL.md',root/'blender-modular-props/SKILL.md',root/'character-video-animation/SKILL.md',wf/'SKILL.md',wf/'README.md',wf/'workflows/end-to-end.md',wf/'schemas/naming-profile.template.yaml',wf/'schemas/reference-metadata.template.yaml',wf/'templates/reference-request.md',wf/'templates/user-feedback.md',wf/'templates/unity-validation-report.md']
    required += [wf/f'skills/{n}/SKILL.md' for n in ['reference-intake','scene-and-style-analysis','asset-specification','asset-naming','model-generation','user-review-and-reference','unity-scene-validation']]
    failures=[]
    for p in required:
        ok=p.is_file(); print(('PASS' if ok else 'FAIL')+' '+str(p.relative_to(root) if p.is_relative_to(root) else p));
        if not ok: failures.append(str(p))
    # Only scan executable instructions and config, excluding binary/vendor dependencies.
    scan_dirs=[root/'character-video-animation',root/'unity-ai-asset-pipeline',root/'blender-modular-props',wf,root/'config']
    bad=re.compile(r"(?i)(?:[A-Z]:[/\\]Users[/\\][^\s\"']+|D:[/\\]blender[/\\])")
    for d in scan_dirs:
        for p in d.rglob('*'):
            if 'pose_env' in p.parts: continue
            if not p.is_file() or p.suffix.lower() not in {'.md','.py','.yaml','.yml','.json','.ps1'}: continue
            try: txt=p.read_text(encoding='utf-8')
            except UnicodeDecodeError: continue
            if bad.search(txt): failures.append(f'Hard-coded personal/tool path: {p}'); print('FAIL '+failures[-1])
    print(f'\nSummary: {len(required)-len([x for x in failures if x in [str(p) for p in required]])}/{len(required)} required files present')
    print('Static validation: '+('FAIL' if failures else 'PASS'))
    return 1 if failures else 0
if __name__=='__main__': sys.exit(main())
