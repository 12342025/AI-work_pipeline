"""Publish only reviewed runtime files into a new version folder."""
import hashlib
import json
import re
import shutil
import uuid
from pathlib import Path


def asset_name(cfg):
    parts = [cfg['model'], cfg['action'], cfg['version']]
    if not all(isinstance(x, str) and re.fullmatch(r'[\w-]{1,72}', x) for x in parts):
        raise ValueError('model, action and version must be safe names')
    return '_'.join(parts)


def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def publish(asset, project, cfg, bundle, validation):
    # Inventory is reviewed against the actual imported asset and dependencies.
    manifest = Path(cfg['publishManifest']).resolve()
    spec = json.loads(manifest.read_text(encoding='utf-8-sig'))
    split = cfg.get('layer','full') != 'full'
    ext = '.anim' if split else '.fbx'
    fbx = asset / ('Layer.anim' if split else 'Motion.fbx')
    if spec['animSha256' if split else 'fbxSha256'] != digest(fbx):
        raise ValueError('Publication inventory does not match validated motion')
    if validation['max_mm'] > 5 or validation['ground_min_mm'] < spec.get('floor_mm', 0)-5:
        raise ValueError('Animation validation failed')
    root = Path(cfg.get('publishRoot', str(project/'Assets'/cfg['model']))).resolve()
    dest = root / bundle
    if dest.exists():
        raise FileExistsError(dest)
    # Previously shipped assets stay at their canonical paths. Recheck the reviewed
    # inventory before publishing a new clip, without duplicating their Unity GUIDs.
    if 'sharedManifest' in spec:
        shared = (manifest.parent / spec['sharedManifest']).resolve()
        if digest(shared) != spec['sharedSha256']:
            raise ValueError('Shared inventory changed')
        for entry in json.loads(shared.read_text(encoding='utf-8-sig'))['dependencies']:
            src = (shared.parent / entry['path']).resolve()
            if digest(src) != entry['sha256'] or digest(Path(str(src)+'.meta')) != entry['metaSha256']:
                raise ValueError('Shared asset changed: '+str(src))
    files = []
    for entry in spec['dependencies']:
        src = (manifest.parent / entry['path']).resolve()
        rel = Path(entry['destination'])
        if rel.anchor or '..' in rel.parts or rel.suffix.lower() not in {'.mat','.png','.jpg','.jpeg','.tga','.psd','.exr','.asset','.controller','.prefab','.anim'}:
            raise ValueError('Invalid runtime dependency destination')
        if digest(src) != entry['sha256']:
            raise ValueError('Dependency changed since review: ' + str(src))
        meta = Path(str(src)+'.meta')
        if digest(meta) != entry['metaSha256']:
            raise ValueError('Dependency metadata changed: ' + str(meta))
        files.append((src,rel,meta))
    names = [str(rel).lower() for _,rel,_ in files]
    if len(set(names)) != len(names) or (bundle+ext).lower() in names:
        raise ValueError('Duplicate dependency destination')
    # Keep dependency GUIDs so references remain valid. Refuse duplicates.
    unity = Path(cfg.get('unityProject', str(project/project.name))).resolve()
    for _, _, meta in files:
        match = re.search(r'(?m)^guid: ([0-9a-f]{32})$',meta.read_text(encoding='utf8'))
        if not match:
            raise ValueError('Missing dependency GUID')
        if (unity/'Assets').is_dir():
            needle = 'guid: '+match.group(1)
            for existing in (unity/'Assets').rglob('*.meta'):
                if needle in existing.read_text(encoding='utf8',errors='ignore'):
                    raise ValueError('Dependency GUID already in Unity: '+str(existing))
    root.mkdir(parents=True,exist_ok=True)
    dest.mkdir()
    shutil.copy2(fbx,dest/(bundle+ext))
    meta = (Path(str(fbx)+'.meta')).read_text(encoding='utf8')
    meta = re.sub(r'(?m)^guid: [0-9a-f]{32}$','guid: '+uuid.uuid4().hex,meta)
    (dest/(bundle+ext+'.meta')).write_text(meta,encoding='utf8')
    for src,rel,meta in files:
        target=dest/rel
        target.parent.mkdir(parents=True,exist_ok=True)
        shutil.copy2(src,target)
        shutil.copy2(meta,Path(str(target)+'.meta'))
    return dest
